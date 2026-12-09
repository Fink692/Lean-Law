"""Parse the Justice Canada constitutional consolidation without importing endnotes.

The publisher's full HTML document concatenates three Acts and reuses section
anchors (``s-1`` etc.).  Identity therefore includes the Act and language.  The
parser records the original anchor and a page-specific official URL; it does not
mistake the Charter preamble, schedules or quoted law in endnotes for sections.

This is a structural transcription, not a legal interpretation.  In particular,
``present_in_consolidation`` does not mean every printed historical provision is
currently operative.  French text of the Constitution Act, 1867 has the special
authority status described in the Justice Canada foreword.
"""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

from lxml import etree, html


_TITLES = {
    "eng": {
        "constitution-1867": "CONSTITUTION ACT, 1867",
        "canada-act-1982": "CANADA ACT 1982",
        "constitution-1982": "CONSTITUTION ACT, 1982",
    },
    "fra": {
        "constitution-1867": "LOI CONSTITUTIONNELLE DE 1867",
        "canada-act-1982": "LOI DE 1982 SUR LE CANADA",
        "constitution-1982": "LOI CONSTITUTIONNELLE DE 1982",
    },
}
_DOC_START_PAGE = {"constitution-1867": 1, "canada-act-1982": 11, "constitution-1982": 12}
_NOTE_CLASS = {"MarginalNote", "MarginalNoteDefinedTerm", "wb-invisible", "wb-inv"}
_LABEL_CLASS = {"lawlabel", "sectionLabel"}
_BLOCK_TAGS = {"p", "div", "li", "ul", "ol", "section", "table", "tr", "td", "th", "br"}


def _classes(element: etree._Element) -> set[str]:
    return set(element.get("class", "").split())


def _is_note(element: etree._Element) -> bool:
    if _classes(element) & _NOTE_CLASS:
        return True
    href = element.get("href", "")
    return element.tag == "a" and bool(re.search(r"(?:#endf?\d|endNotes\.html)", href))


def _raw_text(
    element: etree._Element,
    *,
    labels: bool = False,
    skip_lists: bool = False,
    skip_header: bool = False,
) -> str:
    """Keep literal text runs, excluding publisher notes and selected children.

    Block separators are inserted so adjacent table cells/list paragraphs cannot
    silently concatenate words.  ``text`` in the public output normalizes this
    whitespace; ``raw_text`` retains these runs and ``source_xpath`` identifies
    the original element in the source whose SHA-256 is recorded.
    """
    result: list[str] = []

    def visit(node: etree._Element, initial: bool = False) -> None:
        if not isinstance(node.tag, str) or _is_note(node):
            return
        if not labels and _classes(node) & _LABEL_CLASS:
            return
        if not initial and skip_lists and node.tag in {"ul", "ol", "table"}:
            return
        if skip_header and node.tag == "header":
            return
        if node.tag in _BLOCK_TAGS and not initial:
            result.append("\n")
        if node.text:
            result.append(node.text)
        for child in node:
            visit(child)
            if child.tail:
                result.append(child.tail)
        if node.tag in _BLOCK_TAGS:
            result.append("\n")

    visit(element, initial=True)
    return "".join(result).strip()


def _clean(element: etree._Element, **kwargs: Any) -> str:
    return " ".join(_raw_text(element, **kwargs).split())


def _label(element: etree._Element, class_name: str = "lawlabel") -> str:
    matches = element.xpath(
        './/*[contains(concat(" ", normalize-space(@class), " "), $name)]',
        name=f" {class_name} ",
    )
    return _clean(matches[0], labels=True) if matches else ""


def _label_key(label: str) -> str:
    return re.sub(r"\s+", "_", label.strip().strip("(). ")) or "unlabelled"


def _heading_page(anchor: str, default: int) -> int:
    """Page map published by /Const/index.html, checked 2026-12-08 in both languages."""
    match = re.fullmatch(r"h-(\d+)", anchor)
    if not match:
        return default
    number = int(match[1])
    for lower, upper, page in (
        (1, 6, 1), (7, 18, 2), (19, 28, 3), (29, 33, 4),
        (34, 34, 5), (35, 35, 6), (36, 36, 7), (37, 37, 8),
        (38, 38, 9), (39, 39, 10), (40, 40, 11), (41, 55, 12),
        (56, 61, 13), (62, 62, 14),
    ):
        if lower <= number <= upper:
            return page
    return default


class _Builder:
    def __init__(self, language: str, source_hash: str, tree: etree._ElementTree):
        self.language = language
        self.source_hash = source_hash
        self.tree = tree
        self.base_url = f"https://laws.justice.gc.ca/{language}/Const/"
        self.full_url = self.base_url + ("FullText.html" if language == "eng" else "TexteComplet.html")
        self.documents: list[dict[str, Any]] = []
        self.document: dict[str, Any] = {}
        self.node_index: dict[str, dict[str, Any]] = {}
        self.id_counts: Counter[str] = Counter()
        self.page = 1
        self.headings: dict[int, dict[str, Any]] = {}
        self.current_section: dict[str, Any] | None = None

    def start_document(self, doc_id: str) -> None:
        if any(doc["id"] == doc_id for doc in self.documents):
            raise ValueError(f"Repeated constitutional Act heading: {doc_id}")
        authority = (
            "translation_not_enacted"
            if self.language == "fra" and doc_id == "constitution-1867"
            else "enacted_language_version"
        )
        self.page = _DOC_START_PAGE[doc_id]
        self.document = {
            "id": doc_id,
            "language": self.language,
            "title": _TITLES[self.language][doc_id],
            "source_url": self.full_url,
            "document_url": f"{self.base_url}page-{self.page}.html",
            "source_sha256": self.source_hash,
            "legal_authority": authority,
            "legal_authority_source": "https://laws.justice.gc.ca/eng/Const/Const_index.html",
            "representation": "structural_transcription_of_consolidated_html",
            "coverage_note": (
                "This is the text printed in the constitutional consolidation, not all "
                "constitutional law or a determination that every printed provision is operative. "
                "Publisher endnotes are excluded from provision nodes; references to them are retained."
            ),
            "nodes": [],
        }
        if doc_id == "canada-act-1982":
            self.document["schedule_note"] = (
                "The publisher represents Schedule B as the separate Constitution Act, 1982; "
                "Schedule A is the French counterpart of the Canada Act. They are not duplicated here."
            )
        self.documents.append(self.document)
        self.headings = {}
        self.current_section = None

    def node(
        self,
        kind: str,
        element: etree._Element,
        parent: dict[str, Any] | None,
        *,
        label: str = "",
        section_label: str = "",
        region: str = "body",
        anchor: str | None = None,
        raw_text: str | None = None,
        identity: str | None = None,
        **extra: Any,
    ) -> dict[str, Any]:
        if raw_text is None:
            raw_text = _raw_text(element, skip_lists=True, skip_header=True)
        if anchor is None:
            anchor = element.get("id") or (parent["source_anchor"] if parent else "")
        scope = parent["id"] if parent else f"{self.document['id']}:{self.language}:{region}"
        stem = f"{scope}/{kind.lower()}:{identity or _label_key(label)}"
        self.id_counts[stem] += 1
        serial = self.id_counts[stem]
        identifier = stem if serial == 1 else f"{stem}~{serial}"
        text = " ".join(raw_text.split())
        status = "present_in_consolidation"
        if re.fullmatch(r"\[?(?:Repealed|Abrog[ée]s?|Abrog[ée]es?)\.?\]?", text, re.I):
            status = "repealed"
        note_links = [
            urljoin(self.full_url, note.get("href", ""))
            for note in element.iter("a")
            if _is_note(note)
        ]
        item: dict[str, Any] = {
            "id": identifier,
            "parent_id": parent["id"] if parent else None,
            "kind": kind,
            "label": label,
            "section_label": section_label or (parent["section_label"] if parent else ""),
            "text": text,
            "raw_text": raw_text,
            "status": status,
            "source_anchor": anchor,
            "source_url": f"{self.base_url}page-{self.page}.html" + (f"#{anchor}" if anchor else ""),
            "source_xpath": self.tree.getpath(element),
            "source_sha256": self.source_hash,
            "note_references": list(dict.fromkeys(note_links)),
            "region": region,
            **extra,
        }
        self.document["nodes"].append(item)
        self.node_index[identifier] = item
        return item

    def heading(self, element: etree._Element) -> None:
        level = int(element.tag[1])
        anchor = element.get("id", "")
        self.page = _heading_page(anchor, self.page)
        parent = next((self.headings[k] for k in sorted(self.headings, reverse=True) if k < level), None)
        for old_level in list(self.headings):
            if old_level >= level:
                del self.headings[old_level]
        heading = self.node(
            "Heading", element, parent, label=_clean(element, labels=True),
            identity=anchor or str(len(self.document["nodes"])), anchor=anchor,
            raw_text=_raw_text(element, labels=True), heading_level=level,
        )
        self.headings[level] = heading
        self.current_section = None

    def section(self, element: etree._Element) -> None:
        label = _label(element, "sectionLabel")
        anchors = element.xpath('.//a[contains(concat(" ", normalize-space(@class), " "), " sectionLabel ")]')
        anchor = anchors[0].get("id", "") if anchors else element.get("id", "")
        parent = self.headings[max(self.headings)] if self.headings else None
        is_container = element.tag in {"ul", "ol"}
        kind = "Section" if label else "Preamble"
        item = self.node(
            kind, element, parent, label=label, section_label=label, anchor=anchor,
            raw_text="" if is_container else _raw_text(element),
            full_text=_clean(element, labels=True),
            source_fragments=[self.tree.getpath(element)],
        )
        self.current_section = item
        if is_container:
            self.list_items(element, item, "body")

    def list_items(self, element: etree._Element, parent: dict[str, Any], region: str) -> None:
        for child in element:
            if child.tag != "li":
                continue
            heads = [
                e for e in child
                if isinstance(e.tag, str) and e.tag not in {"ul", "ol", "table"} and not _is_note(e)
            ]
            if not heads:
                continue
            head = heads[0]
            label = _label(head) or _label(head, "sectionLabel")
            kind = next(
                (name for name in ("Subsection", "Paragraph", "Subparagraph", "Clause") if name in _classes(head)),
                "ListItem",
            )
            raw = _raw_text(child, skip_lists=True)
            node = self.node(
                kind, child, parent, label=label, region=region, raw_text=raw,
                full_text=_clean(child, labels=True),
            )
            for nested in child:
                if nested.tag in {"ul", "ol"}:
                    self.list_items(nested, node, region)
                elif nested.tag == "table":
                    self.table(nested, node, region)

    def table(self, element: etree._Element, parent: dict[str, Any], region: str) -> None:
        header_rows = [
            [_clean(cell, labels=True) for cell in row if cell.tag in {"td", "th"}]
            for row in element.xpath("./thead/tr")
        ]
        table_node = self.node(
            "Table", element, parent, region=region, raw_text="",
            column_headers=header_rows,
        )
        for index, row in enumerate(element.xpath("./tbody/tr|./tr"), 1):
            cells = [_clean(cell, labels=True) for cell in row if cell.tag in {"td", "th"}]
            # The first column may be an item label; never promote quoted sections
            # inside an amending table cell into sections of this Act.
            label = cells[0] if cells and re.fullmatch(r"\d+[.]?", cells[0]) else ""
            self.node(
                "TableRow", row, table_node, label=label, region=region,
                raw_text=" | ".join(cells), identity=str(index), cells=cells,
            )

    def schedule(self, element: etree._Element) -> None:
        headings = element.xpath("./header/h2")
        if not headings:
            raise ValueError("Schedule without its expected header")
        heading = headings[0]
        title = _clean(heading, labels=True)
        if title.upper() in {"ENDNOTES", "NOTES"} or heading.get("id") == "h-64":
            return
        anchor = heading.get("id", "")
        self.page = _heading_page(anchor, self.page)
        schedule_node = self.node(
            "Schedule", element, None, label=title, region="schedule", anchor=anchor,
            identity=anchor, raw_text="", title=title,
        )
        for child in element:
            if child.tag == "header":
                continue
            if child.tag in {"ul", "ol"}:
                self.list_items(child, schedule_node, "schedule")
            elif child.tag == "table":
                self.table(child, schedule_node, "schedule")
            elif child.tag == "figure":
                caption = child.find("figcaption")
                if caption is not None:
                    self.node("Heading", caption, schedule_node, region="schedule", raw_text=_raw_text(caption, labels=True))
                for table in child.xpath("./table"):
                    self.table(table, schedule_node, "schedule")
            elif isinstance(child.tag, str) and not _is_note(child):
                kind = "Heading" if "centered" in _classes(child) else "Provision"
                self.node(kind, child, schedule_node, region="schedule", raw_text=_raw_text(child, labels=True))
        self.current_section = None

    def consume(self, element: etree._Element) -> None:
        if not isinstance(element.tag, str) or _is_note(element):
            return
        classes = _classes(element)
        if element.tag == "h2":
            title = _clean(element, labels=True)
            for doc_id, expected in _TITLES[self.language].items():
                if title == expected:
                    self.start_document(doc_id)
                    return
        if element.tag in {"h2", "h3", "h4"}:
            self.heading(element)
        elif "Schedule" in classes:
            self.schedule(element)
        elif "Section" in classes:
            self.section(element)
        elif element.tag in {"ul", "ol"} and "ProvisionList" in classes:
            if self.current_section is None:
                raise ValueError("Provision list without a preceding section")
            self.list_items(element, self.current_section, "body")
            self.add_fragment(element)
        elif element.tag == "section" and "order" in classes:
            self.node("Preamble", element, None, raw_text=_raw_text(element, labels=True))
        elif element.tag in {"section", "div"}:
            for child in element:
                self.consume(child)
        elif element.tag == "p" and self.current_section is not None:
            # Unnumbered continuation paragraphs can follow a list (e.g. 1867
            # s.22 and 1982 s.43). They belong to the section, not the final item.
            kind = "Heading" if "centered" in classes else "Continuation"
            self.node(kind, element, self.current_section, raw_text=_raw_text(element, labels=True))
            self.add_fragment(element)

    def add_fragment(self, element: etree._Element) -> None:
        assert self.current_section is not None
        self.current_section["full_text"] += " " + _clean(element, labels=True)
        self.current_section["source_fragments"].append(self.tree.getpath(element))


def parse_constitution(path: str | Path, language: str) -> list[dict[str, Any]]:
    """Return three separately identified constitutional document dictionaries.

    ``language`` is ``eng`` or ``fra`` (``en`` and ``fr`` are accepted aliases).
    This function is deterministic and does not access the network.  ``source_url``
    points at the fetched full text; node URLs use the publisher's part pages to
    disambiguate section anchors repeated across Acts.  All nodes carry source
    hashes and XPath locators.  No endnote content becomes an operative node.
    """
    language = {"en": "eng", "fr": "fra"}.get(language, language)
    if language not in _TITLES:
        raise ValueError("language must be 'eng' or 'fra'")
    data = Path(path).read_bytes()
    root = html.fromstring(data, parser=html.HTMLParser(encoding="utf-8"))
    # The first substantive section spans all three Acts. Endnotes are a later
    # sibling section, and must not be traversed as part of the consolidation.
    main_heading = root.xpath('//*[@id="docCont"]//*[@id="h-1"]')
    if len(main_heading) != 1:
        raise ValueError("Expected one constitutional content heading h-1")
    body = main_heading[0].getparent()
    if body.tag != "section":
        raise ValueError("Unexpected constitutional HTML layout: body is not a section")
    builder = _Builder(language, hashlib.sha256(data).hexdigest(), root.getroottree())
    builder.start_document("constitution-1867")
    for element in body:
        builder.consume(element)
    expected = ["constitution-1867", "canada-act-1982", "constitution-1982"]
    if [document["id"] for document in builder.documents] != expected:
        raise ValueError("Constitutional source must contain all three expected Acts in order")
    all_nodes = [node for document in builder.documents for node in document["nodes"]]
    identifiers = {node["id"] for node in all_nodes}
    if len(identifiers) != len(all_nodes):
        raise ValueError("Constitution parser produced duplicate node identities")
    for node in all_nodes:
        if node["parent_id"] is not None and node["parent_id"] not in identifiers:
            raise ValueError(f"Orphan constitutional node: {node['id']}")
    return builder.documents
