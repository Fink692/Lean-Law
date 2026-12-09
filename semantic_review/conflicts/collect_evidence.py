#!/usr/bin/env python3
"""Preserve a narrow independent legal review; never mutate the v1 corpus.

Run from the project root.  Network failures are recorded, not silently replaced
by other versions.  frozen-excerpts.json preserves original XML text order.
"""
from __future__ import annotations

import concurrent.futures
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import urllib.request

from lxml import etree, html

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCES = OUT / "sources"
URLS = {
    "tobacco-ontario-current": "https://www.ontario.ca/laws/regulation/090208",
    "tobacco-ontario-plan": "https://www.ontario.ca/laws/regulation/090306",
    "tobacco-ontario-2021-amendment": "https://www.ontario.ca/laws/regulation/r21302",
    "tobacco-commission-2021-2022": "https://www.ontario.ca/document/ontario-farm-products-marketing-commission-annual-reports/annual-report-fiscal-2021-2022",
    "tobacco-raw-leaf-producers": "https://www.ontario.ca/document/raw-leaf-tobacco-regulation/raw-leaf-tobacco-program-information-producers",
    "tobacco-board-forms": "https://www.ontariotobacco.ca/copy-of-resources",
    "tobacco-board-licences": "https://www.ontariotobacco.ca/copy-of-curing-tobacco-pdf",
    "tobacco-exchange-history": "https://www.elgincounty.ca/ElginCounty/CulturalServices/Archives/tobacco/auction.html",
    "tobacco-oag-2011": "https://publications.gc.ca/collections/collection_2012/bvg-oag/FA1-2011-2-3-eng.pdf",
    "grisnich-scc-bulletin": "https://decisions.scc-csc.ca/scc-csc/bulletins/en/45/1/document.do",
    "daoust-judgment": "https://decisions.scc-csc.ca/scc-csc/scc-csc/en/2117/1/document.do",
    "whaling-judgment": "https://decisions.scc-csc.ca/scc-csc/scc-csc/en/13543/1/document.do",
    "thibodeau-judgment": "https://decisions.scc-csc.ca/scc-csc/scc-csc/en/14418/1/document.do",
    "pension-current-survivor-guidance": "https://www.canada.ca/en/treasury-board-secretariat/services/pension-plan/plan-information/survivor-benefits-pension.html",
    "pension-dnd-2023-gap-admission": "https://www.canada.ca/en/department-national-defence/corporate/reports-publications/proactive-disclosure/regs-27-nov-2023/cfsr-amendments.html",
    "rcmp-information-commissioner-guidance": "https://www.oic-ci.gc.ca/en/information-commissioners-guidance/exemption-disclosure-personal-information-section-19",
}

SECTIONS = {
    "eng:act:A-6": ["2", "4"],
    "eng:regulation:C.R.C.,_c._183": ["2", "3", "4"],
    "eng:regulation:C.R.C.,_c._185": ["2", "3", "4", "5"],
    "eng:regulation:C.R.C.,_c._186": ["2", "3", "4", "5", "6", "7"],
    "eng:regulation:SOR-86-239": ["2", "3", "4"],
    "fra:regulation:SOR-86-239": ["2", "3", "4"],
    "eng:act:S-20": ["30", "31"],
    "eng:act:P-36": ["3", "13.1", "25", "26", "42.1"],
    "eng:regulation:C.R.C.,_c._1358": [str(n) for n in range(59, 80)],
    "eng:regulation:SOR-2001-283": ["2", "4", "6", "13"],
    "eng:act:C-46": ["462.31"],
    "fra:act:C-46": ["462.31"],
    "eng:act:A-1": ["4", "19"],
    "eng:act:P-21": ["3", "8"],
    "eng:act:O-3.01": ["77", "82"],
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def collect_url(item: tuple[str, str]) -> dict:
    ident, url = item
    record = {"id": ident, "url": url,
              "retrieved_at_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (legal source preservation)"})
        with urllib.request.urlopen(req, timeout=35) as response:
            data = response.read()
            record.update(status=response.status, final_url=response.url,
                          content_type=response.headers.get("Content-Type"))
        is_pdf = data.startswith(b"%PDF")
        path = SOURCES / (ident + (".pdf" if is_pdf else ".html"))
        path.write_bytes(data)
        record.update(file=str(path.relative_to(ROOT)), sha256=sha(data), bytes=len(data))
        if is_pdf:
            result = subprocess.run(["pdftotext", "-layout", str(path), str(path.with_suffix(".txt"))], capture_output=True)
            record["pdf_to_text_exit_code"] = result.returncode
        else:
            tree = html.fromstring(data)
            for element in tree.xpath("//script|//style|//noscript"):
                element.drop_tree()
            text = "\n".join(line.strip() for line in tree.text_content().splitlines() if line.strip())
            path.with_suffix(".txt").write_text(text, encoding="utf-8")
            record["text_chars"] = len(text)
            record["title"] = " ".join(tree.xpath("//title/text()"))
            if url.lower().endswith(".pdf") or "/document.do" in url:
                record["status"] = "unexpected_non_pdf_response"
    except Exception as error:
        record.update(status="failed", error=f"{type(error).__name__}: {error}")
    return record


def frozen_excerpts() -> None:
    dbpath = ROOT / "data/canada-final.sqlite"
    conn = sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    excerpts = []
    for doc_id, labels in SECTIONS.items():
        doc = conn.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone()
        if doc is None:
            excerpts.append({"doc_id": doc_id, "error": "document not in frozen registry under this ID"})
            continue
        doc = dict(doc)
        path = ROOT / "data/source/justice" / doc["source_path"]
        data = path.read_bytes()
        if sha(data) != doc["source_sha256"]:
            raise ValueError(f"Frozen source hash mismatch: {doc_id}")
        tree = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True)).getroottree()
        for label in labels:
            rows = conn.execute("SELECT * FROM nodes WHERE doc_id=? AND kind='Section' AND region='body' AND label=?", (doc_id, label)).fetchall()
            for row in rows:
                row = dict(row)
                elements = tree.xpath(row["source_xpath"])
                if len(elements) != 1:
                    raise ValueError(f"XPath is not unique: {doc_id} {label}")
                raw = etree.tostring(elements[0], encoding="utf-8")
                excerpts.append({"document": doc, "node": row,
                                 "xml_subtree_sha256": sha(raw),
                                 "text_original_xml_order": " ".join("".join(elements[0].itertext()).split())})
    conn.close()
    (OUT / "frozen-excerpts.json").write_text(json.dumps({
        "database": "data/canada-final.sqlite", "database_access": "SQLite mode=ro",
        "notice": "Source text is copied in original XML order, not concatenated from node own_text fields. It includes source headings/history; this is evidence, not an automatic semantic translation.",
        "excerpts": excerpts}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen-only", action="store_true", help="Extract frozen evidence without network requests")
    args = parser.parse_args()
    SOURCES.mkdir(parents=True, exist_ok=True)
    frozen_excerpts()
    if args.frozen_only:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        records = list(pool.map(collect_url, URLS.items()))
    (SOURCES / "independent-manifest.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for record in records:
        print(record["id"], record["status"], record.get("bytes", record.get("error", "")))


if __name__ == "__main__":
    main()
