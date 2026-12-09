"""Correct explicit citation scope using the pinned original XML context.

Justice XML's ``XRefInternal`` is a rendering element, not a guarantee that the
reference legally points to the same instrument. This pass handles a deliberately
small grammar: a numeric citation/list immediately followed by ``of`` / ``de``
and a linked external instrument. Explicit scope that cannot be uniquely assigned
is marked unsupported. Implicit legal interpretation remains outside this pass.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import re
from pathlib import Path

from lxml import etree as ET

from .corpus import canonical_code, canonical_citation, norm, tag_of, text_and_spans


_NUM = r"(?:[A-Z]\.)?\d+[A-Z]?(?:\.\d+[A-Z]?)*(?:\([\w.]+\)|[a-zA-Z]+\))*"
_RELATIVE = r"(?:\([\w.]+\))+"
_LABEL = rf"(?:{_NUM}|{_RELATIVE})"
_SUFFIX = r"(?:\s*(?:\([\w.]+\)|[a-zA-Z]+\)))*"
_KIND = r"(?:subsections?|sections?|subparagraphs?|paragraphs?|articles?|paragraphes?|alinéas?|sous-alinéas?)"
_JOIN = r"(?:\s*,\s*(?:(?:and|or|et|ou)\s*)?|\s+(?:and|or|et|ou|to|through|à)\s*)"
_LIST = rf"{_SUFFIX}(?:{_JOIN}(?:{_KIND}\s+)?{_LABEL})*"
_PREP = r"(?:of\s+(?:the\s+)?|de\s+la\s+|de\s+l[’']\s*|du\s+|de\s+|d[’']\s*)"
_EXTERNAL_BRIDGE = re.compile(rf"^{_LIST}\s+{_PREP}$", re.I)
_EXPLICIT_TAIL = re.compile(rf"^{_LIST}\s+(?P<scope>(?:of|de|du|des|d[’'])\b[\s\S]*)", re.I)
_ADDITIONAL_DOCUMENT = re.compile(r"^\s*(?:,\s*)?(?:and|or|et|ou)\s+(?:(?:the|la|le|les)\s+|l[’']\s*)?$", re.I)
_CONTEXT = {"Text", "TitleText", "MarginalNote", "Identification", "entry", "Reserved"}


def _context(element):
    current = element.getparent()
    while current is not None:
        if tag_of(current) in _CONTEXT:
            return current
        current = current.getparent()
    return element.getparent()


def _document_target(element):
    kind, code = element.get("reference-type", ""), element.get("link", "")
    return (kind, code) if kind in {"act", "regulation", "constitution"} and code else None


def _local_tail(scope_text: str, document_kind: str) -> bool:
    if document_kind == "act":
        return bool(re.match(r"^(?:of\s+this\s+Act\b|de\s+la\s+présente\s+loi\b)", scope_text, re.I))
    if document_kind == "regulation":
        return bool(re.match(r"^(?:of\s+these\s+Regulations\b|of\s+this\s+Regulation\b|du\s+présent\s+règlement\b|des\s+présents\s+règlements\b)", scope_text, re.I))
    return False


def classify_explicit_scope(element, document_kind: str) -> dict:
    """Classify one source XML XRefInternal without guessing omitted legal scope.

    ``unchanged`` means this limited grammar found no conflicting explicit scope.
    It does not establish that the original internal interpretation is correct.
    """
    context = _context(element)
    if context is None:
        return {"action": "unsupported", "reason": "No enclosing XML text context is available."}
    raw, spans = text_and_spans(context)
    current = next(((s, e) for s, e, node in spans if node is element), None)
    if current is None:
        return {"action": "unsupported", "reason": "The reference is outside the supported text context."}
    start, end = current
    suffix = re.match(_SUFFIX, raw[end:]).group(0)
    target_label = canonical_citation(norm("".join(element.itertext())).rstrip(".,;") + re.sub(r"\s+", "", suffix))
    external_spans = [(s, e, node) for s, e, node in spans if tag_of(node) == "XRefExternal"]

    # Preserve explicit external ancestry if a source nests the rendering tags.
    enclosing = [(s, e, node) for s, e, node in external_spans if s <= start and end <= e]
    if enclosing:
        targets = {_document_target(node) for _, _, node in enclosing}
        if None in targets or len(targets) != 1:
            return {"action": "unsupported", "reason": "External reference ancestry does not identify one supported linked instrument."}
        target_kind, target_code = next(iter(targets))
        return {"action": "external", "target_kind": target_kind, "target_code": target_code, "target_label": target_label,
                "reason": "The numeric rendering reference is enclosed by a linked external instrument."}

    following = sorted(((s, e, node) for s, e, node in external_spans if s >= end), key=lambda item: (item[0], item[1]))
    if following:
        next_start, next_end, next_node = following[0]
        bridge = raw[end:next_start]
        if _EXTERNAL_BRIDGE.fullmatch(bridge):
            target = _document_target(next_node)
            if target is None:
                return {"action": "unsupported", "reason": "Explicit external scope lacks a supported instrument type and link."}
            distinct_targets = {(target[0], canonical_code(target[1]))}
            previous_end = next_end
            for other_start, other_end, other_node in following[1:]:
                if not _ADDITIONAL_DOCUMENT.fullmatch(raw[previous_end:other_start]):
                    break
                other_target = _document_target(other_node)
                if other_target is None:
                    return {"action": "unsupported", "reason": "A shared external-instrument list includes an unlinked or unsupported target."}
                distinct_targets.add((other_target[0], canonical_code(other_target[1])))
                previous_end = other_end
            if len(distinct_targets) != 1:
                return {"action": "unsupported", "reason": "The citation text names multiple external instruments; a unique target cannot be selected."}
            return {"action": "external", "target_kind": target[0], "target_code": target[1], "target_label": target_label,
                    "reason": "A numeric citation/list is immediately qualified by a linked external instrument."}

    explicit = _EXPLICIT_TAIL.match(raw[end:])
    if explicit:
        qualifier = explicit.group("scope")
        if _local_tail(qualifier, document_kind):
            return {"action": "unchanged", "reason": "The text expressly identifies the current instrument."}
        return {"action": "unsupported", "reason": "An explicit qualification follows the citation but does not identify one linked external target or the current instrument."}
    return {"action": "unchanged", "reason": "No conflicting explicit scope found within the supported citation grammar."}


def preprocess_explicit_scopes(conn, source: Path) -> dict:
    """Amend reference metadata in-place, never source law, after verifying hashes.

    The connection must expose mapping rows (``sqlite3.Row`` as used by audit.py).
    Parsing and scope classification occur once per referenced source document.
    Original scope and target fields are retained in ``attributes_json`` under
    ``_explicit_scope_review``. No findings are independently generated here.
    """
    source = Path(source).resolve()
    summary = {"examined": 0, "corrected_external": 0, "unsupported_explicit_context": 0,
               "unchanged": 0, "source_context_failures": 0, "documents_parsed": 0, "examples": []}
    cursor = conn.execute("""SELECT r.*,d.source_path,d.source_sha256,d.kind AS document_kind
        FROM refs r JOIN documents d ON d.doc_id=r.source_document
        WHERE r.scope='markup_internal' ORDER BY r.source_document,r.ref_id""")

    for doc_id, group in itertools.groupby(cursor, key=lambda row: row["source_document"]):
        rows = list(group)
        first = rows[0]
        problem = None
        tree = None
        path = (source / first["source_path"]).resolve()
        try:
            if not path.is_relative_to(source):
                raise ValueError("The recorded source path is outside the supplied source root.")
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != first["source_sha256"]:
                raise ValueError("Source SHA-256 differs from the ingested source manifest.")
            tree = ET.fromstring(raw, ET.XMLParser(resolve_entities=False, no_network=True, huge_tree=True))
            summary["documents_parsed"] += 1
        except (OSError, ValueError, ET.XMLSyntaxError) as exc:
            problem = str(exc)

        updates = []
        for row in rows:
            summary["examined"] += 1
            if problem is not None:
                decision = {"action": "source_failure", "reason": problem}
            else:
                try:
                    matches = tree.xpath(row["source_xpath"])
                    if len(matches) != 1 or tag_of(matches[0]) != "XRefInternal":
                        raise ValueError("Recorded XPath does not identify exactly one XRefInternal element.")
                    decision = classify_explicit_scope(matches[0], first["document_kind"])
                except (ValueError, ET.XPathError) as exc:
                    decision = {"action": "source_failure", "reason": str(exc)}
            action = decision["action"]
            if action == "unchanged":
                summary["unchanged"] += 1
                continue
            attributes = json.loads(row["attributes_json"] or "{}")
            attributes["_explicit_scope_review"] = {
                "original_scope": row["scope"], "original_target_kind": row["target_kind"],
                "original_target_code": row["target_code"], "original_target_label": row["target_label"], "source_sha256_verified": problem is None,
                "source_xpath": row["source_xpath"], "decision": decision,
            }
            if action == "external":
                scope = "markup_internal_explicit_external"
                target_kind, target_code = decision["target_kind"], decision["target_code"]
                target_label = decision["target_label"]
                summary["corrected_external"] += 1
            else:
                scope = "unsupported_source_context" if action == "source_failure" else "unsupported_external_context"
                target_kind, target_code = row["target_kind"], row["target_code"]
                target_label = row["target_label"]
                summary["source_context_failures" if action == "source_failure" else "unsupported_explicit_context"] += 1
            updates.append((scope, target_kind, target_code, target_label, json.dumps(attributes, ensure_ascii=False), decision["reason"], row["ref_id"]))
            if len(summary["examples"]) < 20:
                summary["examples"].append({"ref_id": row["ref_id"], "document": doc_id,
                                            "source_xpath": row["source_xpath"], **decision})
        if updates:
            conn.executemany("""UPDATE refs SET scope=?,target_kind=?,target_code=?,target_label=?,attributes_json=?,
                resolution='pending',target_document=NULL,target_node=NULL,note=? WHERE ref_id=?""", updates)
    return summary
