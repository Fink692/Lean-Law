"""Transactional linting of explicitly normalized legislative amendments.

This module does not parse a parliamentary bill or determine legal validity. It
compares section/reference registries before and after a human-auditable list of
operations. An unresolved reference is a review item, not a proved legal error.

The default result contains findings and counts, not another copy of the corpus.
Use ``include_state=True`` to obtain the proposed registry for a small example.
Only Python's standard library is required.
"""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from typing import Any


SCHEMA_VERSION = "1.0"
_SECTION_OPS = {"add", "remove", "replace", "rename", "set_references", "replace_text"}
_OPS = _SECTION_OPS | {"retarget"}
_SCOPE = (
    "Structural lint of the supplied registry and explicitly normalized amendment "
    "operations only. Missing targets can reflect corpus or extraction limits. "
    "No conclusion about statutory meaning, commencement, constitutionality, "
    "bilingual equivalence, or legal validity follows from these findings. "
    "Renumbering does not implicitly amend incoming citations."
)


def _error(path: str, code: str, message: str) -> dict[str, str]:
    return {"path": path, "code": code, "message": message}


def _identifier(value: Any) -> bool:
    return isinstance(value, str) and bool(value) and value == value.strip()


def _normalize_reference(
    raw: Any,
    path: str,
    default_id: str,
    errors: list[dict[str, str]],
    source: tuple[str, str] | None = None,
) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        errors.append(_error(path, "invalid_reference", "Reference must be an object."))
        return None
    ref = dict(raw)
    ref.setdefault("id", default_id)
    if source is not None:
        for key, value in zip(("source_document", "source_section"), source):
            if key in ref and ref[key] != value:
                errors.append(_error(f"{path}.{key}", "conflicting_source", "Reference source must match the amended section."))
            ref[key] = value
    for key in ("id", "source_document", "source_section", "target_document", "target_section"):
        if not _identifier(ref.get(key)):
            errors.append(_error(f"{path}.{key}", "invalid_identifier", "Expected a nonempty string without outer whitespace."))
    for key in ("quote", "source_url"):
        if key in ref and not isinstance(ref[key], str):
            errors.append(_error(f"{path}.{key}", "invalid_evidence", "Evidence must be a string when supplied."))
    return ref


def _load_base(base: Any) -> tuple[dict, dict, dict, list]:
    errors: list[dict[str, str]] = []
    documents: dict[str, dict[str, Any]] = {}
    sections: dict[str, set[str]] = {}
    references: dict[str, dict[str, Any]] = {}
    if not isinstance(base, dict):
        return documents, sections, references, [_error("base", "invalid_base", "Base must be an object.")]
    raw_documents = base.get("documents")
    raw_references = base.get("references", [])
    if not isinstance(raw_documents, list):
        errors.append(_error("base.documents", "invalid_documents", "Documents must be an array."))
        raw_documents = []
    if not isinstance(raw_references, list):
        errors.append(_error("base.references", "invalid_references", "References must be an array."))
        raw_references = []
    for i, raw in enumerate(raw_documents):
        path = f"base.documents[{i}]"
        if not isinstance(raw, dict) or not _identifier(raw.get("id")):
            errors.append(_error(path, "invalid_document", "Document must have a nonempty string id."))
            continue
        document = raw["id"]
        if document in documents:
            errors.append(_error(f"{path}.id", "duplicate_document", f"Duplicate document id: {document}"))
            continue
        raw_sections = raw.get("sections")
        if not isinstance(raw_sections, list) or any(not _identifier(x) for x in raw_sections):
            errors.append(_error(f"{path}.sections", "invalid_sections", "Sections must be an array of nonempty strings without outer whitespace."))
            continue
        if len(set(raw_sections)) != len(raw_sections):
            errors.append(_error(f"{path}.sections", "duplicate_section", "Base contains duplicate section identifiers within one document."))
        texts = raw.get("texts", {})
        if not isinstance(texts, dict) or any(not _identifier(k) or not isinstance(v, str) for k, v in texts.items()):
            errors.append(_error(f"{path}.texts", "invalid_text_inventory", "Optional texts must map section identifiers to exact strings."))
            texts = {}
        elif any(k not in raw_sections for k in texts):
            errors.append(_error(f"{path}.texts", "unknown_text_section", "Text inventory keys must be present in the document's sections."))
        documents[document] = {**raw, "sections": list(raw_sections), "texts": dict(texts)}
        sections[document] = set(raw_sections)
    for i, raw in enumerate(raw_references):
        path = f"base.references[{i}]"
        before = len(errors)
        ref = _normalize_reference(raw, path, f"base:{i + 1:08d}", errors)
        if ref is None or len(errors) != before:
            continue
        assert ref is not None
        if ref["id"] in references:
            errors.append(_error(f"{path}.id", "duplicate_reference", f"Duplicate reference id: {ref['id']}"))
            continue
        source_document, source_section = ref["source_document"], ref["source_section"]
        if source_document not in sections or source_section not in sections[source_document]:
            errors.append(_error(path, "missing_reference_source", "A reference source must exist in the supplied base registry."))
            continue
        references[ref["id"]] = ref
    return documents, sections, references, errors


def _provenance(operation: dict, index: int, proposal_id: str) -> dict[str, Any]:
    record = {
        "proposal_id": proposal_id,
        "operation_index": index,
        "operation_number": index + 1,
        "operation_id": operation.get("id", f"operation:{index + 1}"),
        "operation": operation["op"],
    }
    for key in ("clause", "source_url", "quote", "document", "section", "new_section", "reference", "old_text", "new_text"):
        if key in operation:
            record[key] = operation[key]
    return record


def _load_operations(proposal: Any) -> tuple[dict, list, list]:
    errors: list[dict[str, str]] = []
    if not isinstance(proposal, dict):
        return {}, [], [_error("proposal", "invalid_proposal", "Proposal must be an object.")]
    metadata = {key: proposal[key] for key in ("id", "title", "synthetic", "source_url", "review_status") if key in proposal}
    if not _identifier(proposal.get("id")):
        errors.append(_error("proposal.id", "invalid_identifier", "A proposal id is required."))
    if "title" in proposal and not isinstance(proposal["title"], str):
        errors.append(_error("proposal.title", "invalid_title", "Title must be a string."))
    if not isinstance(proposal.get("synthetic"), bool):
        errors.append(_error("proposal.synthetic", "missing_synthetic_flag", "Explicitly mark whether the proposal is a synthetic demonstration."))
    operations = proposal.get("operations")
    if not isinstance(operations, list):
        errors.append(_error("proposal.operations", "invalid_operations", "Operations must be an array."))
        return metadata, [], errors
    operation_ids: set[str] = set()
    for i, operation in enumerate(operations):
        path = f"proposal.operations[{i}]"
        if not isinstance(operation, dict):
            errors.append(_error(path, "invalid_operation", "Operation must be an object."))
            continue
        op = operation.get("op")
        if not isinstance(op, str) or op not in _OPS:
            errors.append(_error(f"{path}.op", "unknown_operation", f"Allowed operations: {', '.join(sorted(_OPS))}."))
            continue
        allowed = {"op", "id", "clause", "source_url", "quote", "notes"}
        allowed.update({"document", "section"} if op in _SECTION_OPS else {"reference", "target_document", "target_section"})
        if op in {"add", "replace"}:
            allowed.add("text")
        if op in {"add", "replace", "set_references", "replace_text"}:
            allowed.add("references")
        if op == "rename":
            allowed.add("new_section")
        if op == "replace_text":
            allowed.update({"old_text", "new_text", "references_unchanged"})
        for key in operation:
            if key not in allowed:
                errors.append(_error(f"{path}.{key}", "unexpected_field", "Field is not supported for this operation; spell out separate operations explicitly."))
        for key in ("clause", "source_url", "quote", "notes", "text"):
            if key in operation and not isinstance(operation[key], str):
                errors.append(_error(f"{path}.{key}", "invalid_text", "Expected a string."))
        op_id = operation.get("id", f"operation:{i + 1}")
        if not _identifier(op_id):
            errors.append(_error(f"{path}.id", "invalid_identifier", "Operation id must be a nonempty string."))
        elif op_id in operation_ids:
            errors.append(_error(f"{path}.id", "duplicate_operation_id", "Operation ids must be unique within a proposal."))
        else:
            operation_ids.add(op_id)
        required = ("document", "section") if op in _SECTION_OPS else ("reference", "target_document", "target_section")
        if op == "rename":
            required += ("new_section",)
        for key in required:
            if not _identifier(operation.get(key)):
                errors.append(_error(f"{path}.{key}", "invalid_identifier", "Expected a nonempty string without outer whitespace."))
        if op in {"replace", "set_references"} and "references" not in operation:
            errors.append(_error(f"{path}.references", "missing_reference_inventory", "Supply the complete outgoing-reference inventory, including [] if empty."))
        if op == "replace_text":
            if not isinstance(operation.get("old_text"), str) or not operation.get("old_text"):
                errors.append(_error(f"{path}.old_text", "invalid_match_text", "old_text must be a nonempty exact string."))
            if not isinstance(operation.get("new_text"), str):
                errors.append(_error(f"{path}.new_text", "invalid_replacement_text", "new_text must be a string (empty is allowed)."))
            if "references_unchanged" in operation and operation["references_unchanged"] is not True:
                errors.append(_error(f"{path}.references_unchanged", "invalid_reference_assertion", "Omit this field or explicitly set it to true after reviewing the reference inventory."))
            if "references" in operation and "references_unchanged" in operation:
                errors.append(_error(path, "ambiguous_reference_update", "Supply either a new reference inventory or references_unchanged, not both."))
        if "references" in operation:
            if op not in {"add", "replace", "set_references", "replace_text"}:
                errors.append(_error(f"{path}.references", "unexpected_references", "This operation does not accept a reference inventory."))
            elif not isinstance(operation["references"], list):
                errors.append(_error(f"{path}.references", "invalid_references", "References must be an array."))
            else:
                for j, ref in enumerate(operation["references"]):
                    _normalize_reference(ref, f"{path}.references[{j}]", f"{proposal.get('id', 'proposal')}/op:{i + 1}/ref:{j + 1}", errors,
                                         (operation.get("document"), operation.get("section")))
    return metadata, operations, errors


def _findings(sections: dict[str, set[str]], references: dict[str, dict]) -> dict[tuple, dict]:
    result: dict[tuple, dict] = {}
    for ref in references.values():
        target_document, target_section = ref["target_document"], ref["target_section"]
        if target_document not in sections:
            reason = "document_absent"
        elif target_section not in sections[target_document]:
            reason = "section_absent"
        else:
            continue
        key = (ref["id"], target_document, target_section, reason)
        evidence = {k: ref[k] for k in ("quote", "source_url", "source_file", "source_line", "xml_path", "evidence", "source_provision_id") if k in ref}
        result[key] = {
            "category": "unresolved_reference_target",
            "severity": "review",
            "reason": reason,
            "reference_id": ref["id"],
            "source": {"document": ref["source_document"], "section": ref["source_section"], **evidence},
            "target": {"document": target_document, "section": target_section},
        }
    return result


def _unique_provenance(*groups: list[dict]) -> list[dict]:
    result: list[dict] = []
    seen: set[int] = set()
    for group in groups:
        for record in group:
            if record["operation_index"] not in seen:
                seen.add(record["operation_index"])
                result.append(record)
    return sorted(result, key=lambda item: item["operation_index"])


def lint_amendment(base: dict, proposal: dict, *, include_state: bool = False) -> dict:
    """Lint an ordered, atomic amendment proposal without mutating either input.

    Base documents contain unique ``id`` and ``sections: list[str]``. References
    identify source/target document and section; optional stable ``id``, ``quote``
    and ``source_url`` retain evidence. Unknown targets are existing review items;
    unknown sources invalidate the base.

    Each proposal has ``id``, ``synthetic: bool`` and ordered ``operations``:

    * ``add``: add an absent section; optional complete ``references`` (default []).
    * ``remove``: repeal an existing section and remove its outgoing references.
    * ``replace`` / ``set_references``: existing section, required full references.
    * ``rename``: existing section to absent ``new_section``; incoming references
      keep their written target until explicitly amended.
    * ``retarget``: existing ``reference`` id to target_document/target_section.
    * ``replace_text``: replace the unique exact ``old_text`` with ``new_text``
      in a section present in its document's optional ``texts`` map. A supplied
      ``references`` list replaces outgoing edges; ``references_unchanged: true``
      deliberately retains them. Neither supplied leaves an explicit analysis gap.

    All section operations require ``document`` and ``section``. Documents must
    already exist. New reference targets need not exist: that is what lint checks.
    Invalid operations reject the complete transaction. The original registry is
    never modified, including when the caller requests the proposed result state.
    """
    documents, sections, references, base_errors = _load_base(base)
    metadata, operations, proposal_errors = _load_operations(proposal)
    before_counts = {
        "documents": len(documents),
        "sections": sum(len(x) for x in sections.values()),
        "references": len(references),
    }
    existing = _findings(sections, references) if not base_errors else {}
    report: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "status": "invalid_base" if base_errors else "rejected" if proposal_errors else "ok",
        "applied": False,
        "proposal": metadata,
        "scope": _SCOPE,
        "validation_errors": base_errors + proposal_errors,
        "existing_findings": list(existing.values()),
        "introduced_findings": [],
        "resolved_findings": [],
        "remaining_findings": list(existing.values()),
        "changes": [],
        "analysis_gaps": [],
        "counts": {"before": before_counts, "after": dict(before_counts),
                   "existing": len(existing), "introduced": 0, "resolved": 0, "remaining": len(existing)},
    }
    if base_errors or proposal_errors:
        return report

    # Values already hold private copies. Sets and section lists are private too.
    # An outgoing index avoids scanning the entire federal corpus per operation.
    outgoing: dict[tuple[str, str], set[str]] = defaultdict(set)
    for ref_id, ref in references.items():
        outgoing[(ref["source_document"], ref["source_section"])].add(ref_id)
    target_changes: dict[tuple[str, str], list[dict]] = defaultdict(list)
    reference_changes: dict[str, list[dict]] = defaultdict(list)
    removed_reference_causes: dict[str, list[dict]] = defaultdict(list)
    provisional_changes: list[dict] = []
    provisional_gaps: list[dict] = []

    def reject(index: int, code: str, message: str) -> dict:
        report["status"] = "rejected"
        report["validation_errors"] = [_error(f"proposal.operations[{index}]", code, message)]
        # Deliberately retain original counts/findings and omit provisional state.
        return report

    for i, operation in enumerate(operations):
        op = operation["op"]
        provenance = _provenance(operation, i, metadata["id"])
        if op == "retarget":
            ref_id = operation["reference"]
            if ref_id not in references:
                return reject(i, "unknown_reference", f"Reference does not exist at this step: {ref_id}")
            old = references[ref_id]
            references[ref_id] = {**old, "target_document": operation["target_document"], "target_section": operation["target_section"]}
            reference_changes[ref_id].append(provenance)
            provisional_changes.append({**provenance, "old_target": {"document": old["target_document"], "section": old["target_section"]},
                                        "new_target": {"document": operation["target_document"], "section": operation["target_section"]}})
            continue

        document, section = operation["document"], operation["section"]
        key = (document, section)
        if document not in sections:
            return reject(i, "unknown_document", f"Document does not exist in the base registry: {document}")
        present = section in sections[document]
        if op == "add" and present:
            return reject(i, "duplicate_section", f"Section already exists: {document} / {section}")
        if op != "add" and not present:
            return reject(i, "unknown_section", f"Section does not exist at this step: {document} / {section}")
        if op == "rename" and operation["new_section"] in sections[document]:
            return reject(i, "occupied_rename_target", f"Renumbering target already exists: {document} / {operation['new_section']}")

        if op == "replace_text":
            texts = documents[document]["texts"]
            if section not in texts:
                return reject(i, "section_text_unavailable", f"Exact text was not supplied for section: {document} / {section}")
            old_text, new_text = operation["old_text"], operation["new_text"]
            original = texts[section]
            position = original.find(old_text)
            if position < 0:
                return reject(i, "old_text_not_found", "The exact old_text is absent from the current section text at this step.")
            if original.find(old_text, position + 1) >= 0:
                return reject(i, "ambiguous_old_text", "The old_text occurs more than once, including possible overlapping occurrences. Supply a larger unique passage.")
            revised = original[:position] + new_text + original[position + len(old_text):]
            texts[section] = revised
            provenance = {**provenance, "matched_offset": position,
                          "before_text_sha256": sha256(original.encode("utf-8")).hexdigest(),
                          "after_text_sha256": sha256(revised.encode("utf-8")).hexdigest(),
                          "reference_inventory_status": "provided" if "references" in operation else "reviewed_unchanged" if operation.get("references_unchanged") else "not_recomputed"}
            if "references" not in operation and not operation.get("references_unchanged"):
                provisional_gaps.append({"code": "text_change_reference_inventory_not_supplied", "document": document, "section": section,
                                         "operation_index": i, "message": "The phrase match was checked, but outgoing references were inherited without re-extraction. Review them before relying on the after-state graph."})
            if "references" in operation:
                for ref_id in list(outgoing.get(key, set())):
                    references.pop(ref_id)
                    removed_reference_causes[ref_id].append(provenance)
                outgoing[key].clear()

        if op == "add":
            sections[document].add(section)
            documents[document]["sections"].append(section)
            if "text" in operation:
                documents[document]["texts"][section] = operation["text"]
            target_changes[key].append(provenance)
        elif op in {"remove", "replace", "set_references"}:
            for ref_id in list(outgoing.get(key, set())):
                references.pop(ref_id)
                removed_reference_causes[ref_id].append(provenance)
            outgoing[key].clear()
            if op == "remove":
                sections[document].remove(section)
                documents[document]["sections"].remove(section)
                documents[document]["texts"].pop(section, None)
                target_changes[key].append(provenance)
            elif op == "replace":
                if "text" in operation:
                    documents[document]["texts"][section] = operation["text"]
                else:
                    # Avoid retaining the old body's text under a replacement.
                    documents[document]["texts"].pop(section, None)
        elif op == "rename":
            new_section = operation["new_section"]
            new_key = (document, new_section)
            sections[document].remove(section)
            sections[document].add(new_section)
            order = documents[document]["sections"]
            order[order.index(section)] = new_section
            if section in documents[document]["texts"]:
                documents[document]["texts"][new_section] = documents[document]["texts"].pop(section)
            for ref_id in list(outgoing.get(key, set())):
                references[ref_id] = {**references[ref_id], "source_section": new_section}
            outgoing[new_key] = outgoing.pop(key, set())
            target_changes[key].append(provenance)
            target_changes[new_key].append(provenance)

        if op in {"add", "replace", "set_references", "replace_text"}:
            for j, raw_ref in enumerate(operation.get("references", [])):
                unused_errors: list[dict] = []
                ref = _normalize_reference(raw_ref, "", f"{metadata['id']}/op:{i + 1}/ref:{j + 1}", unused_errors, key)
                assert ref is not None and not unused_errors
                if ref["id"] in references:
                    return reject(i, "duplicate_reference", f"Reference id already exists at this step: {ref['id']}")
                references[ref["id"]] = ref
                outgoing[key].add(ref["id"])
                reference_changes[ref["id"]].append(provenance)
        provisional_changes.append(provenance)

    after = _findings(sections, references)
    introduced = []
    for key, finding in after.items():
        if key in existing:
            continue
        target = finding["target"]
        introduced.append({**finding, "introduced_by": _unique_provenance(
            reference_changes.get(finding["reference_id"], []),
            target_changes.get((target["document"], target["section"]), []))})
    resolved = []
    for key, finding in existing.items():
        if key in after:
            continue
        ref_id = finding["reference_id"]
        target = finding["target"]
        reason = "reference_removed" if ref_id not in references else (
            "reference_retargeted" if (references[ref_id]["target_document"], references[ref_id]["target_section"]) !=
            (target["document"], target["section"]) else "target_now_present")
        resolved.append({**finding, "resolution_reason": reason, "resolved_by": _unique_provenance(
            reference_changes.get(ref_id, []), removed_reference_causes.get(ref_id, []),
            target_changes.get((target["document"], target["section"]), []))})
    report.update(status="ok", applied=True, introduced_findings=introduced,
                  resolved_findings=resolved, remaining_findings=list(after.values()), changes=provisional_changes,
                  analysis_gaps=provisional_gaps)
    report["counts"].update(after={"documents": len(documents), "sections": sum(len(x) for x in sections.values()), "references": len(references)},
                            introduced=len(introduced), resolved=len(resolved), remaining=len(after))
    if include_state:
        report["proposed_state"] = {"documents": list(documents.values()), "references": list(references.values())}
    return report


def main(argv: list[str] | None = None) -> int:
    """Small independent CLI; exit 2 rejects input, 1 flags new review items."""
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path, help="Normalized registry JSON")
    parser.add_argument("proposal", type=Path, help="Explicit structured amendment JSON")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--include-state", action="store_true")
    args = parser.parse_args(argv)
    try:
        base = json.loads(args.base.read_text(encoding="utf-8"))
        proposal = json.loads(args.proposal.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    report = lint_amendment(base, proposal, include_state=args.include_state)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 2 if not report["applied"] else 1 if report["introduced_findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
