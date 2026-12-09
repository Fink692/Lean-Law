#!/usr/bin/env python3
"""Render the refreshed, source-linked report as a paginated PDF.

Only ReportLab is an optional dependency. Rebuild from the project root with
``python scripts/render_report_pdf.py``. The Markdown report is refreshed first,
so receipt checks determine whether corpus verification is passed or pending.
"""

from __future__ import annotations

import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys

from reportlab import Version as REPORTLAB_VERSION
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    CondPageBreak, HRFlowable, KeepTogether, PageBreak, Paragraph,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor("#17293B")
MUTED = colors.HexColor("#526475")
ACCENT = colors.HexColor("#126D79")
PALE = colors.HexColor("#EFF5F6")
LINE = colors.HexColor("#CFDCDF")
AMBER = colors.HexColor("#835510")


def register_fonts() -> None:
    """Use an embedded Unicode family; allow installed/system fallback paths."""
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/local/share/fonts"),
        ROOT / "fonts",
    ]
    root = next((p for p in candidates if (p / "DejaVuSans.ttf").is_file()), None)
    if root is None:
        raise RuntimeError("Install DejaVu Sans and DejaVu Sans Mono, or put their TTF files in project/fonts.")
    for name, file in [
        ("LawSans", "DejaVuSans.ttf"), ("LawSans-Bold", "DejaVuSans-Bold.ttf"),
        ("LawSans-Oblique", "DejaVuSans-Oblique.ttf"),
        ("LawSans-BoldOblique", "DejaVuSans-BoldOblique.ttf"),
        ("LawMono", "DejaVuSansMono.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(root / file)))
    pdfmetrics.registerFontFamily("LawSans", normal="LawSans", bold="LawSans-Bold", italic="LawSans-Oblique", boldItalic="LawSans-BoldOblique")


def normalized(value: str) -> str:
    return value.translate(str.maketrans({"\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u00a0": " "}))


INLINE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|`([^`]+)`|(https?://[^\s<>]+)")


def inline(value: str) -> str:
    value = normalized(value)
    out = []
    last = 0
    for match in INLINE.finditer(value):
        out.append(escape(value[last:match.start()]))
        label, target, bold, code, bare_url = match.groups()
        if label is not None:
            if target.startswith(("https://", "http://")):
                out.append(f'<link href="{escape(target, quote=True)}" color="#126D79">{escape(label)}</link>')
            else:
                out.append(escape(label))
        elif bold is not None:
            out.append("<b>" + escape(bold) + "</b>")
        elif code is not None:
            out.append('<font name="LawMono" size="8">' + escape(code) + "</font>")
        else:
            url = bare_url.rstrip(".,;")
            out.append(f'<link href="{escape(url, quote=True)}" color="#126D79">{escape(url)}</link>' + escape(bare_url[len(url):]))
        last = match.end()
    out.append(escape(value[last:]))
    return "".join(out)


def styles() -> dict:
    base = dict(fontName="LawSans", textColor=INK, alignment=TA_LEFT, allowWidows=0, allowOrphans=0)
    return {
        "title": ParagraphStyle("title", fontName="LawSans-Bold", fontSize=27, leading=31, textColor=INK, spaceAfter=8),
        "subtitle": ParagraphStyle("subtitle", **{**base, "textColor": ACCENT}, fontSize=12, leading=17, spaceAfter=16),
        "eyebrow": ParagraphStyle("eyebrow", **base, fontSize=8, leading=11, spaceAfter=10),
        "body": ParagraphStyle("body", **base, fontSize=9.2, leading=13.3, spaceAfter=8),
        "small": ParagraphStyle("small", **{**base, "textColor": MUTED}, fontSize=8, leading=11.4, spaceAfter=7),
        "source": ParagraphStyle("source", **{**base, "textColor": MUTED}, fontSize=7.1, leading=10.2, spaceAfter=2, splitLongWords=1),
        "h2": ParagraphStyle("h2", fontName="LawSans-Bold", fontSize=15.5, leading=20, textColor=INK, spaceBefore=15, spaceAfter=10, keepWithNext=True),
        "h3": ParagraphStyle("h3", fontName="LawSans-Bold", fontSize=11.2, leading=15.5, textColor=ACCENT, spaceBefore=12, spaceAfter=8, keepWithNext=True),
        "cell": ParagraphStyle("cell", **base, fontSize=8.2, leading=11.3),
        "cellbold": ParagraphStyle("cellbold", fontName="LawSans-Bold", fontSize=8.2, leading=11.3, textColor=INK),
        "cellhead": ParagraphStyle("cellhead", fontName="LawSans-Bold", fontSize=8, leading=11, textColor=colors.white),
        "code": ParagraphStyle("code", fontName="LawMono", fontSize=7.2, leading=10.8, textColor=INK, splitLongWords=1),
    }


def source_lines(value: str, st: dict, project: Path) -> list:
    """Expose URLs in print instead of hiding them behind generic source labels."""
    flows = []
    for label, target in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", value):
        if target.startswith(("https://", "http://")):
            text = f'<b>{escape(label)}:</b> <link href="{escape(target, quote=True)}" color="#126D79">{escape(target)}</link>'
        else:
            path = (project / "results" / target).resolve()
            try:
                relative = path.relative_to(project)
            except ValueError:
                relative = Path(target)
            text = f'<b>{escape(label)}:</b> {escape(str(relative))}'
        flows.append(Paragraph(text, st["source"]))
    if flows:
        flows.append(Spacer(1, 7))
    return flows


def count_table(lines: list[str], st: dict, width: float):
    rows = []
    for i, line in enumerate(lines):
        cells = [item.strip() for item in line.strip().strip("|").split("|")]
        if i == 1 and all(re.fullmatch(r"[:\- ]+", item) for item in cells):
            continue
        rows.append([Paragraph(inline(item), st["cellhead"] if i == 0 else st["cellbold"] if j == 1 else st["cell"]) for j, item in enumerate(cells)])
    table = Table(rows, colWidths=[width * .28, width * .14, width * .58], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), INK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LINEBELOW", (0, -1), (-1, -1), .5, LINE),
    ]))
    return table


def verification_panel(ver: dict, st: dict, width: float):
    values = [
        ("FINITE MODEL", "28 declarations checked" if ver["core_passed"] else "Not verified"),
        ("REVIEWED ARITHMETIC", "4 declarations checked" if ver["reviewed_arithmetic_passed"] else "Not verified"),
        ("GENERATED CORPUS", "Passed, complete" if ver["corpus_passed"] else "Pending / unconfirmed"),
        ("DUPLICATE RECORDS", "5 witnesses / 4 reviewed cases" if ver["reviewed_designations_passed"] else "Pending / unconfirmed"),
    ]
    cells = [Paragraph(f'<font size="6.8" color="#526475">{label}</font><br/><b>{escape(value)}</b>', st["cell"]) for label, value in values]
    table = Table([cells[:2], cells[2:]], colWidths=[width/2] * 2, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE), ("BOX", (0, 0), (-1, -1), .5, LINE),
        ("INNERGRID", (0, 0), (-1, -1), .5, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return table


def story_from_markdown(markdown: str, st: dict, width: float, project: Path, ver: dict) -> list:
    story = [Paragraph("REPRODUCIBLE RESEARCH REPORT", st["eyebrow"]),
             Paragraph("Canadian federal law", st["title"]),
             Paragraph("Corpus, formal checks and source-reviewed findings", st["subtitle"]),
             HRFlowable(width="100%", thickness=1.2, color=ACCENT), Spacer(1, 13)]
    lines = markdown.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith("# "):
            i += 1; continue
        if line.startswith("## "):
            heading = line[3:]
            if heading == "Five source-reviewed cases":
                story.append(PageBreak())
            elif heading == "What Lean verifies":
                story.append(PageBreak())
            story.append(Paragraph(inline(heading), st["h2"]))
            if heading == "What Lean verifies":
                story += [verification_panel(ver, st, width), Spacer(1, 11)]
            i += 1; continue
        if line.startswith("### "):
            heading = line[4:]
            if heading.startswith("3. "):
                story.append(PageBreak())
            else:
                story.append(CondPageBreak(160))
            story.append(Paragraph(inline(heading), st["h3"]))
            i += 1; continue
        if line.startswith("|"):
            table_lines=[]
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i]); i += 1
            story += [count_table(table_lines, st, width), Spacer(1, 10)]
            continue
        if line.startswith("```"):
            i += 1; code=[]
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(normalized(lines[i])); i += 1
            i += 1
            content = Paragraph("<br/>".join(escape(item) for item in code), st["code"])
            table=Table([[content]],colWidths=[width],hAlign="LEFT")
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PALE),("BOX",(0,0),(-1,-1),.5,LINE),("TOPPADDING",(0,0),(-1,-1),9),("BOTTOMPADDING",(0,0),(-1,-1),9),("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10)]))
            story += [table, Spacer(1, 9)]
            continue
        chunk=[line]; i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "```")):
            chunk.append(lines[i].strip()); i += 1
        text=" ".join(chunk)
        if text.startswith("[Source ") or text.startswith("[Interactive explorer]"):
            story.extend(source_lines(text, st, project))
        else:
            style=st["small"] if text.startswith("Snapshot retrieved") else st["body"]
            story.append(Paragraph(inline(text), style))
    return story


def render(project: Path, output: Path | None = None) -> dict:
    sys.path.insert(0, str(project))
    from canadalaw.report import build_report, _verification

    build_report(project)
    source = project / "results/CANADA_LAW_REPORT.md"
    markdown = source.read_text(encoding="utf-8")
    stats = json.loads((project / "results/statistics.json").read_text())
    ver = _verification(project, stats)
    output = output or project / "output/pdf/CANADA_FEDERAL_LAW_REPORT.pdf"
    output.parent.mkdir(parents=True, exist_ok=True)
    register_fonts()
    st = styles()
    doc = SimpleDocTemplate(str(output), pagesize=(612,792), rightMargin=48, leftMargin=48, topMargin=46, bottomMargin=44,
                            title="Canadian federal law: corpus, checks and reviewed findings", author="Canada Law formalization project",
                            subject="Pinned bilingual corpus, source-reviewed anomalies, bill lint and explicit proof boundaries")
    snapshot = stats.get("metadata", {}).get("retrieved_date", "date not recorded")
    page_count = 0

    def furniture(canvas, document):
        nonlocal page_count
        page_count=max(page_count,document.page)
        canvas.saveState()
        if document.page > 1:
            canvas.setFont("LawSans",7)
            canvas.setFillColor(MUTED)
            canvas.drawString(48,768,"CANADIAN FEDERAL LAW  /  CORPUS AND FORMAL CHECKS")
            canvas.setStrokeColor(LINE)
            canvas.line(48,760,564,760)
        canvas.setStrokeColor(LINE)
        canvas.line(48,34,564,34)
        canvas.setFillColor(MUTED)
        canvas.setFont("LawSans",6.8)
        canvas.drawString(48,22,f"Snapshot retrieved {snapshot}  |  Proof scope and source-date limits apply")
        canvas.drawRightString(564,22,str(document.page))
        canvas.restoreState()

    story=story_from_markdown(markdown,st,doc.width,project,ver)
    doc.build(story,onFirstPage=furniture,onLaterPages=furniture)
    output_label = str(output.relative_to(project)) if output.is_relative_to(project) else str(output)
    receipt={"reportlab_version":REPORTLAB_VERSION,"pages":page_count,"pdf":output_label,
             "pdf_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
             "markdown":"results/CANADA_LAW_REPORT.md","markdown_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
             "core_verified":ver["core_passed"],"reviewed_arithmetic_verified":ver["reviewed_arithmetic_passed"],
             "corpus_verified":ver["corpus_passed"],"reviewed_designations_verified":ver["reviewed_designations_passed"]}
    output.with_suffix(".render.json").write_text(json.dumps(receipt,indent=2)+"\n")
    return receipt


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    print(json.dumps(render(args.project.resolve(), args.output.resolve() if args.output else None),indent=2))


if __name__=="__main__":
    main()
