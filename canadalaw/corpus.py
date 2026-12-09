"""Import official Justice XML without treating text extraction as legal interpretation.

The database preserves every structural provision, including quoted, repealed,
related and not-yet-in-force material. These contexts are distinguished before
any reference is resolved. Parsing uses no network access or entity expansion.
"""
from __future__ import annotations

import collections
import datetime as dt
import hashlib
import json
import re
import sqlite3
import subprocess
import time
from pathlib import Path
from urllib.parse import quote, unquote

from lxml import etree as ET

LIMS = "{http://justice.gc.ca/lims}"
XML_LANG = "{http://www.w3.org/XML/1998/namespace}lang"
STRUCTURAL = {
    "Section", "Subsection", "Paragraph", "Subparagraph", "Clause", "Subclause",
    "Subsubclause", "Definition", "FormulaDefinition", "Provision", "Item",
    "Schedule", "Part", "Division", "SubDivision", "Subsubparagraph", "Subitem",
}
NUMBERED = {"Section", "Subsection", "Paragraph", "Subparagraph", "Clause", "Subclause", "Subsubclause"}
EDITORIAL = {"HistoricalNote", "HistoricalNoteSubItem", "MarginalNote", "Footnote", "Note", "RecentAmendments"}
QUOTED = {"AmendedText", "ReadAsText", "AlternateText"}
REF_TAGS = {"XRefInternal", "XRefExternal", "XRefSection"}
LABEL_RE = re.compile(r"(?:[A-Z]\.)?\d+[A-Z]?(?:\.\d+[A-Z]?)*(?:\([\w.]+\))*\Z")
RANGE_RE = re.compile(r"^(\d+)\s+(?:to|à)\s+(\d+)$", re.I)
SUFFIX_RE = re.compile(r"^((?:\([\w.]+\)|[a-zA-Z]+\))*)")
LEXICAL_RE = re.compile(
    r"\b(?P<kind>subsections?|sections?|subparagraphs?|paragraphs?|articles?|paragraphes?|alinéas?|sous-alinéas?)\s+"
    r"(?P<label>(?:[A-Z]\.)?\d+[A-Z]?(?:\.\d+[A-Z]?)*(?:\([\w.]+\)|[a-zA-Z]+\))*)", re.I)
MODALS = {
    "duty": re.compile(r"\b(?:shall|must|is required to|are required to|doit|doivent|tenu[es]* de|est tenu[es]*|sont tenu[es]*)\b", re.I),
    "prohibition": re.compile(r"\b(?:shall not|must not|may not|no person shall|no person may|interdit|ne peut|ne peuvent|ne doit|ne doivent)\b", re.I),
    "permission_or_power": re.compile(r"\b(?:may|peut|peuvent)\b", re.I),
    "exception_or_scope": re.compile(r"\b(?:unless|except|despite|subject to|notwithstanding|sauf|malgré|sous réserve|à moins)\b", re.I),
    "penalty": re.compile(r"\b(?:guilty|liable|imprisonment|fine of|coupable|emprisonnement|amende)\b", re.I),
    "numeric_text": re.compile(r"(?:\b\d+(?:\.\d+)?\s*(?:days?|years?|months?|per cent|%|jours?|ans?|mois)\b|\$\s*\d)", re.I),
}


def norm(value: str | None) -> str:
    return " ".join((value or "").split())


def text_of(element) -> str:
    return norm("".join(element.itertext())) if element is not None else ""


def tag_of(element) -> str:
    return element.tag.rsplit("}", 1)[-1] if isinstance(element.tag, str) else ""


def canonical_code(code: str) -> str:
    code = unquote(code).strip().replace("/", "-").replace(" ", "_")
    code = re.sub(r"^DORS-", "SOR-", code, flags=re.I)
    code = re.sub(r"^TR-", "SI-", code, flags=re.I)
    code = code.replace("C.R.C.,_ch._", "C.R.C.,_c._")
    return re.sub(r"\.xml$", "", code, flags=re.I)


def canonical_citation(value: str) -> str:
    """Normalize citation punctuation, retaining original printed labels elsewhere.

    French legislative labels use a) / i), whereas complete citations use
    12(1)a). These identify the same hierarchy as 12(1)(a). Definition names
    inside braces are opaque, so their punctuation is never rewritten.
    """
    pieces=re.split(r"(\{[^}]*\})", value)
    for i in range(0,len(pieces),2):
        item=pieces[i]
        item=re.sub(r"/([A-Za-z]+)\)",r"(\1)",item)
        item=re.sub(r"(?<=[\d)])([A-Za-z]+)\)",r"(\1)",item)
        pieces[i]=item
    return re.sub(r"^\*(?=\d)","","".join(pieces))


def own_text(element) -> str:
    """Text belonging to this node; nested provisions and editorial notes excluded."""
    parts = []
    def walk(el, top=False):
        tag = tag_of(el)
        if not top and (tag in STRUCTURAL or tag in EDITORIAL or tag in {"Label", "ScheduleFormHeading", "Heading"}):
            return
        if el.text:
            parts.append(el.text)
        for child in el:
            walk(child)
            if child.tail:
                parts.append(child.tail)
    walk(element, True)
    return norm(" ".join(parts))


def label_of(element, language: str) -> str:
    label = element.find("Label")
    if label is not None:
        return text_of(label)
    if tag_of(element) == "Schedule":
        return text_of(element.find("ScheduleFormHeading/Label")) or element.get("id", "")
    if tag_of(element) == "Definition":
        term = element.find(".//DefinedTermEn" if language == "eng" else ".//DefinedTermFr")
        return text_of(term)
    if tag_of(element) == "FormulaDefinition":
        return text_of(element.find("FormulaTerm"))
    return ""


def effective_status(element, inherited: str) -> str:
    if inherited in {"repealed", "not_in_force"}:
        return inherited
    flag = element.get("in-force", "").strip().lower()
    if flag in {"no", "9999-01-01", "false"}:
        return "not_in_force"
    if flag and flag not in {"yes", "true"}:
        # A date is retained in attrs. Date-specific commencement needs interpretation.
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", flag) and flag > "2026-12-08":
            return "not_in_force"
    if element.find("Repealed") is not None:
        return "repealed"
    direct_texts = element.findall("Text")
    if direct_texts and all(t.find("Repealed") is not None for t in direct_texts):
        # A partially repealed child does not repeal its parent.
        if not any(tag_of(ch) in NUMBERED for ch in element):
            return "repealed"
    return inherited


SCHEMA = """
PRAGMA journal_mode=OFF;
PRAGMA synchronous=OFF;
PRAGMA temp_store=MEMORY;
CREATE TABLE metadata(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE documents(
 doc_id TEXT PRIMARY KEY, instrument_id TEXT NOT NULL, language TEXT NOT NULL,
 kind TEXT NOT NULL, title TEXT, source_path TEXT, source_url TEXT, source_sha256 TEXT,
 root_node INTEGER, status TEXT, current_date TEXT, pit_date TEXT, last_amended TEXT,
 lookup_current_date TEXT, attributes_json TEXT, enabling_json TEXT);
CREATE TABLE nodes(
 node_id INTEGER PRIMARY KEY, doc_id TEXT NOT NULL, parent_id INTEGER,
 kind TEXT, label TEXT, citation TEXT, section_label TEXT, region TEXT, status TEXT,
 lims_id TEXT, lims_fid TEXT, inforce_start TEXT, enacted_date TEXT, last_amended TEXT,
 source_xpath TEXT, source_line INTEGER, own_text TEXT, text_sha256 TEXT, attributes_json TEXT,
 FOREIGN KEY(doc_id) REFERENCES documents(doc_id));
CREATE TABLE history(
 history_id INTEGER PRIMARY KEY, node_id INTEGER, doc_id TEXT, citation_text TEXT,
 enact_id TEXT, item_type TEXT, attributes_json TEXT);
CREATE TABLE refs(
 ref_id INTEGER PRIMARY KEY, source_node INTEGER, source_document TEXT, source_section TEXT,
 tag TEXT, extraction TEXT, reference_text TEXT, context_text TEXT,
 target_kind TEXT, target_code TEXT, target_label TEXT, scope TEXT,
 source_xpath TEXT, source_line INTEGER, attributes_json TEXT,
 resolution TEXT, target_document TEXT, target_node INTEGER, note TEXT);
CREATE TABLE candidates(
 candidate_id INTEGER PRIMARY KEY, node_id INTEGER, doc_id TEXT, categories_json TEXT,
 review_status TEXT DEFAULT 'unreviewed', semantics_verified INTEGER DEFAULT 0);
CREATE TABLE findings(
 finding_id TEXT PRIMARY KEY, kind TEXT, severity TEXT, evidence_level TEXT,
 doc_id TEXT, node_id INTEGER, ref_id INTEGER, description TEXT, details_json TEXT,
 legal_error_confirmed INTEGER DEFAULT 0);
CREATE TABLE source_files(
 path TEXT PRIMARY KEY, category TEXT, language TEXT, size_bytes INTEGER, sha256 TEXT,
 parse_status TEXT, root_tag TEXT, metadata_json TEXT);
CREATE TABLE annual_provisions(
 annual_id TEXT, language TEXT, section TEXT, subsection TEXT, text TEXT,
 source_path TEXT, source_sha256 TEXT, target_hint TEXT, source_xpath TEXT);
"""


def read_lookup(source: Path) -> dict:
    result = {}
    file = source / "lookup" / "lookupfull.xml"
    if not file.exists():
        return result
    tree = ET.parse(str(file), ET.XMLParser(resolve_entities=False, no_network=True))
    for item in tree.getroot().iter():
        kind = tag_of(item)
        if kind not in {"Statute", "Regulation"}:
            continue
        code = text_of(item.find("ChapterNumber")) if kind == "Statute" else text_of(item.find("AlphaNumber"))
        lang = {"en": "eng", "fr": "fra"}.get(text_of(item.find("Language")))
        if not code or not lang:
            continue
        key = f"{lang}:{'act' if kind == 'Statute' else 'regulation'}:{canonical_code(code)}"
        result[key] = {tag_of(c): text_of(c) for c in item if tag_of(c) != "Relationships"}
        result[key]["lookup_id"] = item.get("id")
        result[key]["other_language_id"] = item.get("olid")
    return result


def text_and_spans(element):
    """Raw element text with offsets for inline XRef markup, excluding footnotes."""
    pieces, spans = [], []
    length = 0
    def add(s):
        nonlocal length
        if s:
            pieces.append(s)
            length += len(s)
    def visit(el):
        if tag_of(el) in EDITORIAL:
            return
        start = length
        add(el.text)
        for ch in el:
            visit(ch)
            add(ch.tail)
        if tag_of(el) in REF_TAGS:
            spans.append((start, length, el))
    visit(element)
    return "".join(pieces), spans


class Importer:
    def __init__(self, conn, source: Path, lookup: dict):
        self.db = conn
        self.source = source
        self.lookup = lookup
        self.next_node = 0
        self.next_ref = 0
        self.errors = []

    def import_xml(self, path: Path, language: str, kind: str):
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        rel = path.relative_to(self.source).as_posix()
        try:
            tree = ET.fromstring(raw, ET.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))
        except ET.XMLSyntaxError as exc:
            self.db.execute("INSERT INTO source_files VALUES(?,?,?,?,?,?,?,?)",
                (rel, "consolidated", language, len(raw), digest, "error", "", json.dumps({"error": str(exc)})))
            self.errors.append({"path": rel, "error": str(exc)})
            return
        code = canonical_code(path.stem)
        doc_id = f"{language}:{kind}:{code}"
        title = text_of(tree.find("Identification/ShortTitle")) or text_of(tree.find("Identification/LongTitle"))
        status = effective_status(tree, "present")
        urlpart = ("acts" if kind == "act" else "regulations") if language == "eng" else ("lois" if kind == "act" else "reglements")
        source_url = f"https://laws-lois.justice.gc.ca/{language}/{urlpart}/{quote(path.stem, safe=',._-')}/FullText.html"
        enabling = [canonical_code(e.get("link", "")) for e in tree.findall("Identification/EnablingAuthority/XRefExternal") if e.get("link")]
        lookup = self.lookup.get(doc_id, {})
        self.db.execute("INSERT INTO documents VALUES("+",".join("?"*16)+")", (
            doc_id, f"{kind}:{code}", language, kind, title, rel, source_url, digest,
            self.next_node, status, tree.get(LIMS+"current-date", ""), tree.get(LIMS+"pit-date", ""),
            tree.get(LIMS+"lastAmendedDate", ""), lookup.get("LastConsolidationDate", ""),
            json.dumps({**dict(tree.attrib), "lookup": lookup}, ensure_ascii=False), json.dumps(enabling)))
        self.db.execute("INSERT INTO source_files VALUES(?,?,?,?,?,?,?,?)", (rel, "consolidated", language, len(raw), digest, "ok", tag_of(tree), "{}"))
        node_rows, ref_rows, history_rows, candidate_rows = [], [], [], []

        def walk(el, parent_id, parent_citation, section_label, region, inherited_status, xpath, has_definition=False):
            tag = tag_of(el)
            if not tag:
                return
            status_here = effective_status(el, inherited_status)
            if tag in EDITORIAL:
                region_here = "editorial"
            elif tag in QUOTED:
                region_here = "quoted_amendment" if region not in {"not_in_force_material", "related_provision"} else region
            elif tag == "Schedule" and region in {"related_provision", "not_in_force_material", "quoted_amendment", "editorial"}:
                region_here = region
            elif tag == "Schedule":
                region_here = {"RelatedProvs": "related_provision", "NifProvs": "not_in_force_material"}.get(el.get("id"), "schedule")
            elif tag == "Body" and region == "document":
                region_here = "body"
            elif tag in {"Identification", "RecentAmendments"}:
                region_here = "metadata"
            elif tag == "Order":
                region_here = "enacting_order"
            else:
                region_here = region
            if region_here == "not_in_force_material":
                status_here = "not_in_force"
            current_id, citation = parent_id, parent_citation
            definition_here = has_definition or tag in {"Definition", "FormulaDefinition"}
            if tag in STRUCTURAL or el is tree:
                current_id = self.next_node
                self.next_node += 1
                label = label_of(el, language)
                if el is tree:
                    label = code
                    citation = ""
                elif tag == "Section":
                    section_label = label
                    citation = label if region_here == "body" else (parent_citation+"/"+label).strip("/")
                elif tag in {"Definition", "FormulaDefinition"}:
                    citation = f"{parent_citation}{{{tag}:{label}}}"
                elif tag == "Schedule":
                    citation = f"schedule:{label or el.get('id', str(current_id))}"
                elif label.startswith("("):
                    citation = parent_citation+label
                elif re.fullmatch(r"[A-Za-z]+\)", label):
                    citation = parent_citation+"("+label
                elif label:
                    citation = (parent_citation+"/"+label).strip("/")
                else:
                    citation = parent_citation+f"/{tag}@{current_id}"
                citation=canonical_citation(citation)
                content = "" if el is tree else own_text(el)
                attrs = dict(el.attrib)
                if definition_here:
                    attrs["_in_definition"] = True
                node_rows.append((current_id, doc_id, parent_id, "Document" if el is tree else tag, label,
                    citation, section_label, region_here, status_here, el.get(LIMS+"id", ""), el.get(LIMS+"fid", ""),
                    el.get(LIMS+"inforce-start-date", ""), el.get(LIMS+"enacted-date", ""), el.get(LIMS+"lastAmendedDate", ""),
                    xpath, el.sourceline, content, hashlib.sha256(content.encode()).hexdigest(), json.dumps(attrs, ensure_ascii=False)))
                if content and region_here in {"body", "schedule"} and status_here == "present":
                    cats = [name for name, rx in MODALS.items() if rx.search(content)]
                    if tag in {"Definition", "FormulaDefinition"}:
                        cats.append("definition")
                    if cats:
                        candidate_rows.append((current_id, doc_id, json.dumps(cats)))
            if tag == "HistoricalNoteSubItem":
                history_rows.append((parent_id, doc_id, text_of(el), el.get(LIMS+"enactId", ""), el.get("type", ""), json.dumps(dict(el.attrib))))
            elif tag == "HistoricalNote" and el.find("HistoricalNoteSubItem") is None:
                history_rows.append((parent_id, doc_id, text_of(el), el.get(LIMS+"enactId", ""), "unstructured_history", json.dumps(dict(el.attrib))))
            if tag in REF_TAGS:
                reftext = text_of(el)
                target_kind, target_code, target_label = el.get("reference-type", ""), el.get("link", ""), ""
                scope = "markup_external" if tag == "XRefExternal" else "markup_internal"
                if tag == "XRefInternal":
                    base = reftext.strip().rstrip(".,;")
                    suffix = SUFFIX_RE.match(el.tail or "").group(1)
                    target_label = canonical_citation(base + suffix)
                    target_kind, target_code = kind, code
                elif tag == "XRefSection":
                    scope = "unsupported_section_markup"
                    target_label = reftext
                if region_here not in {"body", "schedule", "enacting_order"}:
                    scope = "nonoperative_context:"+region_here
                elif tag == "XRefInternal" and region_here != "body":
                    scope = "nonbody_internal:"+region_here
                context_el = el.getparent()
                while context_el is not None and tag_of(context_el) not in {"Text", "TitleText", "MarginalNote", "Identification", "entry"}:
                    context_el = context_el.getparent()
                context = text_of(context_el) if context_el is not None else reftext
                ref_rows.append((self.next_ref, current_id, doc_id, section_label, tag, "xml_markup", reftext, context[:6000],
                    target_kind, target_code, target_label, scope, xpath, el.sourceline, json.dumps(dict(el.attrib)), "pending", None, None, ""))
                self.next_ref += 1
            if tag == "Text" and region_here in {"body", "schedule"}:
                content, spans = text_and_spans(el)
                for match in LEXICAL_RE.finditer(content):
                    start, end = match.span("label")
                    if any(s < end and e > start for s,e,x in spans):
                        continue
                    target_label = canonical_citation(match.group("label"))
                    target_kind, target_code = kind, code
                    scope = "lexical_unqualified"
                    tail = content[end:]
                    if re.match(r"\s+of\s+this\s+(?:Act|section)\b", tail, re.I) or re.match(r"\s+de\s+la\s+présente\s+loi\b", tail, re.I):
                        scope = "lexical_explicit_local" if kind == "act" and region_here == "body" else "lexical_unresolved_scope"
                    elif re.match(r"\s+of\s+these\s+Regulations\b", tail, re.I) or re.match(r"\s+du\s+présent\s+règlement\b", tail, re.I):
                        scope = "lexical_explicit_local" if kind == "regulation" and region_here == "body" else "lexical_unresolved_scope"
                    elif re.match(r"\s+(?:of\b|de\b|du\b|des\b)", tail, re.I):
                        scope = "lexical_unresolved_scope"
                    for s,e,x in spans:
                        if tag_of(x) != "XRefExternal" or s < end:
                            continue
                        between = content[end:s]
                        if re.fullmatch(r"\s*(?:of (?:the )?|de la |de l[’']|du |de |d[’'])\s*", between, re.I):
                            target_kind, target_code = x.get("reference-type", ""), x.get("link", "")
                            scope = "lexical_explicit_external" if target_code else "lexical_unresolved_scope"
                        break
                    if region_here != "body":
                        scope = "nonbody_lexical:"+region_here
                    attrs = {"citation_kind": match.group("kind"), "offset": start, "end": end, "only_first_numeric_target": True}
                    ref_rows.append((self.next_ref, current_id, doc_id, section_label, "LexicalCitation", "lexical_candidate", match.group(0), norm(content)[:6000],
                        target_kind, target_code, target_label, scope, xpath, el.sourceline, json.dumps(attrs), "pending", None, None, ""))
                    self.next_ref += 1
            counters = collections.Counter()
            for child in el:
                childtag = tag_of(child)
                if not childtag:
                    continue
                counters[childtag] += 1
                walk(child, current_id, citation, section_label, region_here, status_here,
                    f"{xpath}/{childtag}[{counters[childtag]}]", definition_here)

        walk(tree, None, "", "", "document", status, "/"+tag_of(tree)+"[1]")
        self.db.executemany("INSERT INTO nodes VALUES("+",".join("?"*19)+")", node_rows)
        self.db.executemany("INSERT INTO refs VALUES("+",".join("?"*19)+")", ref_rows)
        self.db.executemany("INSERT INTO history(node_id,doc_id,citation_text,enact_id,item_type,attributes_json) VALUES(?,?,?,?,?,?)", history_rows)
        self.db.executemany("INSERT INTO candidates(node_id,doc_id,categories_json) VALUES(?,?,?)", candidate_rows)


def index_supporting_sources(conn, source: Path):
    """Index all annual statutes as history, without mixing them into current law."""
    files = sorted(p for p in source.rglob("*") if p.is_file() and ".git" not in p.parts
        and p.parts[len(source.parts)] not in {"eng", "fra"})
    for path in files:
        rel = path.relative_to(source).as_posix()
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        category = "annual_statute" if rel.startswith("annual-statutes-lois-annuelles/") else "supporting_metadata"
        language = "eng" if "/en/" in rel else "fra" if "/fr/" in rel else ""
        status, root_tag, meta = "not_xml", "", {}
        if path.suffix.lower() == ".xml":
            try:
                root = ET.fromstring(raw, ET.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))
                status, root_tag = "ok", tag_of(root)
                meta = {"title": text_of(root.find("Identification/LongTitle")), "attributes": dict(root.attrib)}
                if category == "annual_statute":
                    annual_id = path.stem.replace("_E", "").replace("_F", "")
                    rows = []
                    for section in root.findall("Body/Section"):
                        sec = text_of(section.find("Label"))
                        targets = section.findall("Subsection") or [section]
                        for target in targets:
                            sub = text_of(target.find("Label")) if target is not section else ""
                            rows.append((annual_id, language, sec, sub, own_text(target), rel, digest,
                                section.get("target", ""), target.getroottree().getpath(target)))
                    conn.executemany("INSERT INTO annual_provisions VALUES(?,?,?,?,?,?,?,?,?)", rows)
            except ET.XMLSyntaxError as exc:
                status = "error"
                meta["error"] = str(exc)
        conn.execute("INSERT OR IGNORE INTO source_files VALUES(?,?,?,?,?,?,?,?)", (rel, category, language, len(raw), digest, status, root_tag, json.dumps(meta, ensure_ascii=False)))


def import_constitution(conn, folder: Path, importer: Importer):
    if not folder.exists():
        return
    from .constitution import parse_constitution
    for language in ("eng", "fra"):
        path = folder / f"{language}.html"
        if not path.exists():
            continue
        documents = parse_constitution(path, language)
        for doc in documents:
            doc_id = f"{language}:constitution:{doc['id']}"
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            root_id = importer.next_node
            importer.next_node += 1
            conn.execute("INSERT INTO documents VALUES("+",".join("?"*16)+")", (
                doc_id, "constitution:"+doc["id"], language, "constitution", doc["title"], f"constitution/{language}.html",
                doc["source_url"], digest, root_id, "constitutional_consolidation", "", "", "", "",
                json.dumps({k:v for k,v in doc.items() if k != "nodes"},ensure_ascii=False), "[]"))
            conn.execute("INSERT INTO nodes VALUES("+",".join("?"*19)+")", (
                root_id,doc_id,None,"Document",doc["id"],"","","document","constitutional_consolidation","","","","","",
                "",None,"",hashlib.sha256(b"").hexdigest(),"{}"))
            ids = {n["id"]: importer.next_node+i for i,n in enumerate(doc["nodes"])}
            importer.next_node += len(ids)
            for node in doc["nodes"]:
                content = node.get("text", "")
                attrs = {k:v for k,v in node.items() if k not in {"text", "full_text"}}
                conn.execute("INSERT INTO nodes VALUES("+",".join("?"*19)+")", (
                    ids[node["id"]],doc_id,ids.get(node.get("parent_id"),root_id),node["kind"],node.get("label",""),
                    node.get("citation",node.get("label","")),node.get("section_label",""),node.get("region","body"),
                    node.get("status","present"),"","","","","",node.get("source_anchor",""),None,
                    content,hashlib.sha256(content.encode()).hexdigest(),json.dumps(attrs,ensure_ascii=False)))
            conn.execute("INSERT OR IGNORE INTO source_files VALUES(?,?,?,?,?,?,?,?)", (
                f"constitution/{language}.html","constitution",language,path.stat().st_size,digest,"ok","html","{}"))


def add_indices(conn):
    conn.executescript("""
    CREATE INDEX nodes_doc ON nodes(doc_id);
    CREATE INDEX nodes_citation ON nodes(doc_id,region,citation);
    CREATE INDEX nodes_parent ON nodes(parent_id);
    CREATE INDEX nodes_kind ON nodes(kind,region);
    CREATE INDEX refs_source ON refs(source_document);
    CREATE INDEX refs_resolution ON refs(resolution);
    CREATE INDEX refs_target ON refs(target_document,target_label);
    CREATE INDEX history_node ON history(node_id);
    CREATE INDEX findings_kind ON findings(kind);
    CREATE INDEX candidate_doc ON candidates(doc_id);
    """)


def ingest(source: Path, output: Path, constitution: Path | None = None):
    source, output = Path(source).resolve(), Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(f"Database already exists; select a new output path: {output}")
    started = time.time()
    conn = sqlite3.connect(output)
    conn.executescript(SCHEMA)
    lookup = read_lookup(source)
    importer = Importer(conn, source, lookup)
    from .snapshot import source_revision
    revision = source_revision(source)
    for key,value in {"schema_version":"1", "corpus_revision":revision,
        "source_repository":"https://github.com/justicecanada/laws-lois-xml",
        "retrieved_date":"2026-12-08", "ingested_at_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "claim_boundary":"Structural data and rule candidates; not a complete semantic formalization."}.items():
        conn.execute("INSERT INTO metadata VALUES(?,?)",(key,value))
    todo = []
    for language, a, r in [("eng","acts","regulations"),("fra","lois","reglements")]:
        for folder,kind in [(a,"act"),(r,"regulation")]:
            todo += [(p,language,kind) for p in sorted((source/language/folder).iterdir()) if p.suffix.lower()==".xml"]
    for i,(path,language,kind) in enumerate(todo):
        importer.import_xml(path,language,kind)
        if (i+1)%250 == 0:
            conn.commit()
            print(f"Imported {i+1}/{len(todo)} XML documents; {importer.next_node:,} nodes; {importer.next_ref:,} references",flush=True)
    index_supporting_sources(conn,source)
    if constitution:
        import_constitution(conn,Path(constitution),importer)
    add_indices(conn)
    conn.execute("INSERT INTO metadata VALUES(?,?)",("parse_errors",json.dumps(importer.errors)))
    conn.execute("INSERT INTO metadata VALUES(?,?)",("ingest_seconds",str(round(time.time()-started,3))))
    conn.commit()
    conn.close()
    return output
