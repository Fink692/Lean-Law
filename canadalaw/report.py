"""Build a self-contained, source-linked report from the actual saved results.

No result is invented when a verification receipt is absent or incomplete. The
HTML embeds its data, requires no network or CDN, and renders source content
through DOM textContent rather than HTML interpolation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlparse


KIND_LABELS = {
    "target_repealed": "Target marked repealed",
    "target_not_in_force": "Target marked not in force",
    "repealed_range_target": "Target in a repealed range",
    "missing_provision_in_snapshot": "Target absent from supported index",
    "missing_document_in_snapshot": "Instrument absent from snapshot",
    "ambiguous_target": "Multiple possible targets",
    "duplicate_sibling_designation": "Repeated sibling designation",
    "bilingual_section_inventory_difference": "Language section inventories differ",
    "missing_language_document": "Language counterpart absent",
    "numeric_pair_discrepancy": "Unequal parenthetical unit pair",
}


def _read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _clean(text) -> str:
    text = str(text or "")
    text = re.sub(r"(?<=\d)\.\s+(?=\d)", ".", text)
    return text.replace("S. C.", "S.C.")


def _md(text) -> str:
    return _clean(text).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")


def _url(value) -> str:
    value = str(value or "")
    parsed = urlparse(value)
    return value if parsed.scheme in {"https", "http"} and parsed.netloc and not re.search(r"[\s<>]", value) else ""


def _link(label, value) -> str:
    url = _url(value)
    return f"[{_md(label)}]({url})" if url else _md(label)


def _num(value) -> str:
    return f"{int(value or 0):,}"


def _count(value) -> int:
    return len(value) if isinstance(value, (list, dict)) else int(value or 0)


def _origin(case: dict) -> str:
    origin = case.get("origin") or {}
    status = origin.get("status")
    if status == "INTRODUCING_TEXT_VERIFIED":
        clauses = ", ".join(origin.get("provisions", []))
        return f"Introducing text inspected: {origin.get('instrument', '')}, {clauses}; royal assent {origin.get('royal_assent', 'date not supplied')}."
    if status == "ORIGINAL_PUBLICATION_VERIFIED":
        page = f", printed page {origin['printed_page']}" if origin.get("printed_page") else ""
        return f"Original publication inspected: {origin.get('instrument', '')}, Canada Gazette {origin.get('gazette_publication_date', '')}{page}."
    return "Introduction not established. Recorded history alone does not identify the introducing amendment."


def _verification(project: Path, stats: dict) -> dict:
    core_path = project / "lean/verification/receipt.json"
    corpus_path = project / "lean/verification/corpus-receipt.json"
    manifest_path = project / "lean/CanadaLaw/Generated/manifest.json"
    core = _read_json(core_path, {})
    corpus = _read_json(corpus_path, {})
    manifest = _read_json(manifest_path, {})
    core_mismatches = []
    for relative, expected in core.get("source_sha256", {}).items():
        file = project / "lean" / relative
        if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            core_mismatches.append(relative)
    core_passed = core.get("status") == "passed" and not core_mismatches
    counts = corpus.get("counts") or {}
    checked = _count(corpus.get("checked_modules"))
    total = _count(corpus.get("total_modules"))
    failed = _count(corpus.get("failed_modules"))
    comparable = {"nodes": stats.get("nodes"), "documents": stats.get("documents"), "references": stats.get("references_total")}
    count_mismatches = {key: {"receipt": counts.get(key), "analysis": value} for key, value in comparable.items() if counts.get(key) != value}
    verified_count_mismatches = {key: {"verified": corpus.get("verified_counts", {}).get(key), "analysis": value} for key, value in comparable.items() if corpus.get("verified_counts", {}).get(key) != value}
    manifest_matches = bool(manifest and corpus and hashlib.sha256(manifest_path.read_bytes()).hexdigest() == corpus.get("manifest_sha256"))
    schema_path = project / "lean" / manifest.get("schema_source", "CanadaLaw/CorpusSchema.lean")
    schema_matches = bool(schema_path.is_file() and corpus and hashlib.sha256(schema_path.read_bytes()).hexdigest() == corpus.get("schema_source_sha256"))
    revision_matches = bool(manifest.get("database_metadata", {}).get("corpus_revision") == stats.get("metadata", {}).get("corpus_revision"))
    corpus_passed = bool(corpus.get("status") == "passed" and total > 0 and checked == total and total == len(manifest.get("modules", [])) and failed == 0 and not count_mismatches and not verified_count_mismatches and manifest_matches and schema_matches and revision_matches)
    def sources_match(receipt):
        hashes = receipt.get("source_sha256", {})
        return bool(hashes and all((project / "lean" / name).is_file() and hashlib.sha256((project / "lean" / name).read_bytes()).hexdigest() == expected for name, expected in hashes.items()))

    arithmetic = _read_json(project / "lean/verification/reviewed-arithmetic-receipt.json", {})
    arithmetic_log = project / "lean" / arithmetic.get("log", "verification/reviewed-arithmetic.log")
    arithmetic_names = {"CanadaLaw.ReviewedArithmetic." + name for name in ("exact_conversion", "printed_thresholds_unequal", "distinguishing_32mm_example", "both_lower_bounds_are_satisfiable")}
    arithmetic_passed = bool(arithmetic.get("status") == "passed" and arithmetic.get("proof_count") == 4 and
        arithmetic.get("compiler_exit_code") == 0 and set(arithmetic.get("named_declarations", [])) == arithmetic_names and
        set(arithmetic.get("axiom_free_declarations", [])) == arithmetic_names and sources_match(arithmetic) and
        arithmetic_log.is_file() and hashlib.sha256(arithmetic_log.read_bytes()).hexdigest() == arithmetic.get("log_sha256") and
        arithmetic.get("toolchain", "").startswith("Lean (version 4.19.0,") and
        all(command.get("exit_code") == 0 for command in arithmetic.get("commands", [])))
    designations = _read_json(project / "lean/verification/reviewed-designations-receipt.json", {})
    proofs = designations.get("proofs", [])
    designation_count = designations.get("proof_count", designations.get("duplicate_record_witnesses", 0))
    designations_passed = bool(corpus_passed and designations.get("status") == "passed" and designation_count == 5 and
        len(proofs) == 5 and sources_match(designations) and
        designations.get("corpus_manifest_sha256") == corpus.get("manifest_sha256") and
        designations.get("database_sha256") == corpus.get("database_sha256") and
        designations.get("schema_source_sha256") == corpus.get("schema_source_sha256") and
        all(proof.get("status") == "passed" and proof.get("exit_code") == 0 for proof in proofs) and
        not (set(designations.get("axioms_found", [])) - {"propext", "Quot.sound", "Classical.choice"}))
    return {
        "core": core,
        "core_passed": core_passed,
        "core_source_mismatches": core_mismatches,
        "corpus": {key: value for key, value in corpus.items() if key not in {"module_results", "source_sha256"}},
        "corpus_passed": corpus_passed,
        "corpus_receipt_present": bool(corpus),
        "corpus_count_mismatches": count_mismatches,
        "corpus_verified_count_mismatches": verified_count_mismatches,
        "corpus_manifest_hash_matches": manifest_matches,
        "corpus_schema_hash_matches": schema_matches,
        "corpus_revision_matches": revision_matches,
        "corpus_checked_modules": checked,
        "corpus_total_modules": total,
        "corpus_failed_modules": failed,
        "corpus_manifest_present": bool(manifest),
        "manifest_counts": manifest.get("counts", {}),
        "reviewed_arithmetic_passed": arithmetic_passed,
        "reviewed_arithmetic_declarations": len(arithmetic_names) if arithmetic_passed else 0,
        "reviewed_arithmetic_receipt": arithmetic,
        "reviewed_designations_passed": designations_passed,
        "reviewed_designations_count": designation_count if designations_passed else 0,
        "reviewed_designations_receipt_present": bool(designations),
        "reviewed_designations": designations,
    }


def _load(project: Path) -> dict:
    stats = _read_json(project / "results/statistics.json")
    if not isinstance(stats, dict):
        raise FileNotFoundError("results/statistics.json must exist before report generation")
    review = _read_json(project / "results-reviewed/review.json", {"cases": []})
    findings = []
    with (project / "results/findings.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            findings.append({
                "id": row["finding_id"], "kind": row["kind"], "title": row.get("title", row.get("doc_id", "")),
                "document": row.get("doc_id", ""), "section": row.get("section_label", ""),
                "description": row.get("description", ""), "source_url": _url(row.get("source_url")),
                "pinned_source_url": _url(row.get("pinned_source_url")), "source_xpath": row.get("source_xpath", ""),
                "source_sha256": row.get("source_sha256", ""), "details": row.get("details", {}),
                "history": [{key: item.get(key, "") for key in ("citation_text", "enact_id", "item_type")} for item in row.get("provision_history", [])],
                "evidence_level": row.get("evidence_level", ""),
                "legal_error_confirmed": bool(row.get("legal_error_confirmed", False)),
            })
    if len(findings) != stats.get("findings"):
        raise ValueError(f"Findings file contains {len(findings)} rows but statistics report {stats.get('findings')}; rerun the audit before reporting")
    inventory = stats.get("section_inventory", [])
    metrics = {
        "unique_instruments": stats.get("unique_instruments", 0),
        "language_documents": stats.get("documents", 0),
        "english_documents": stats.get("documents_by_language", {}).get("eng", 0),
        "french_documents": stats.get("documents_by_language", {}).get("fra", 0),
        "raw_sections": stats.get("node_kinds", {}).get("Section", 0),
        "body_sections_both": sum(row["count"] for row in inventory if row["region"] == "body"),
        "body_sections_english": sum(row["count"] for row in inventory if row["region"] == "body" and row["language"] == "eng"),
        "body_sections_french": sum(row["count"] for row in inventory if row["region"] == "body" and row["language"] == "fra"),
        "body_sections_marked_present_both": sum(row["count"] for row in inventory if row["region"] == "body" and row["status"] in {"present", "present_in_consolidation"}),
        "nodes": stats.get("nodes", 0), "references": stats.get("references_total", 0),
        "candidates": len(findings), "rule_candidates": stats.get("rule_candidate_nodes", 0),
        "reviewed_cases": len(review.get("cases", [])),
        "origin_checked_cases": review.get("origin_verified_case_count", 0),
        "confirmed_legal_errors": review.get("legal_error_confirmed_count", stats.get("confirmed_legal_errors", 0)),
    }
    cases = []
    for case in review.get("cases", []):
        item = dict(case)
        for key in ("title", "citation", "observation", "interpretation_limit", "bilingual_comparison"):
            item[key] = _clean(item.get(key))
        item["origin_summary"] = _origin(item)
        cases.append(item)
    bill_folder = project / "examples/bills"
    bills = {"coverage": _read_json(bill_folder / "full_snapshot_projection_coverage.json", {})}
    for name, filename in (("historic", "c213_full_snapshot_result.json"), ("repeal", "full_snapshot_synthetic_repeal_result.json"), ("repaired", "full_snapshot_synthetic_repaired_result.json")):
        result = _read_json(bill_folder / filename, {})
        bills[name] = {key: result.get(key) for key in ("status", "applied", "proposal", "counts", "validation_errors", "analysis_gaps")}
    coverage = bills["coverage"]
    expected_projection = {"documents": coverage.get("documents"), "sections": coverage.get("section_identifiers", 0) + coverage.get("document_sentinels", 0), "references": coverage.get("included_reference_records")}
    bills["full_projection_checked"] = bool(coverage and coverage.get("source_revision") == stats.get("metadata", {}).get("corpus_revision") and
        all(bills[name].get("status") == "ok" and bills[name].get("applied") is True and
            bills[name].get("counts", {}).get("before") == expected_projection for name in ("historic", "repeal", "repaired")))
    return {"stats": stats, "metrics": metrics, "review": {**review, "cases": cases}, "findings": findings,
            "verification": _verification(project, stats), "kind_labels": KIND_LABELS, "bills": bills}


def _markdown(data: dict) -> str:
    stats, metrics, review, verification = (data[k] for k in ("stats", "metrics", "review", "verification"))
    core, corpus = verification["core"], verification["corpus"]
    metadata = stats.get("metadata", {})
    revision = metadata.get("corpus_revision", "UNRECORDED")
    source = f"https://github.com/justicecanada/laws-lois-xml/tree/{revision}"
    en_counts = {r["kind"]: r["count"] for r in stats.get("document_language_kind", []) if r["language"] == "eng"}
    lines = [
        "# Canadian federal law: corpus, checks and reviewed findings",
        "",
        f"Snapshot retrieved **{metadata.get('retrieved_date', 'date unrecorded')}**. Source revision: {_link(revision, source)}.",
        "",
        f"Built a reproducible bilingual federal corpus, a structural reference checker, a bill-amendment linter, and a verified finite-model logic engine. **{_num(metrics['reviewed_cases'])} published numbering or measurement anomalies were checked against official sources; {_num(metrics['origin_checked_cases'])} have inspected original publication or introducing text.** These observations do not establish contradictory legal duties. Confirmed legal contradictions: **{_num(metrics['confirmed_legal_errors'])}**.",
        "",
        "## What the counts mean",
        "",
        "| Measure | Count | Meaning |",
        "| --- | ---: | --- |",
        f"| Distinct instruments | {_num(metrics['unique_instruments'])} | {_num(en_counts.get('act'))} Acts, {_num(en_counts.get('regulation'))} regulatory instruments, {_num(en_counts.get('constitution'))} constitutional texts; includes retained repealed material. |",
        f"| Language documents | {_num(metrics['language_documents'])} | {_num(metrics['english_documents'])} English plus {_num(metrics['french_documents'])} French versions. |",
        f"| English main-body section records | {_num(metrics['body_sections_english'])} | Includes repealed-range placeholders and not-in-force material; French main-body count is {_num(metrics['body_sections_french'])}. |",
        f"| All section records | {_num(metrics['raw_sections'])} | Both languages and every imported context, including schedules, quoted amendments and related provisions. |",
        f"| Structural records | {_num(metrics['nodes'])} | Includes sections, subsections, paragraphs, definitions, schedules, document roots and other supported structures. |",
        f"| Extracted reference records | {_num(metrics['references'])} | Includes markup and lexical candidates, both languages, unresolved and nonoperative contexts. |",
        f"| Passages flagged for semantic review | {_num(metrics['rule_candidates'])} | Pattern matches and definitions, not formally translated legal rules. |",
        f"| Machine review candidates | {_num(metrics['candidates'])} | Potential source/model issues; this is not an error count. |",
        "",
        f"The body-section record total across both languages is {_num(metrics['body_sections_both'])}; {_num(metrics['body_sections_marked_present_both'])} are marked present or present in consolidation. A repealed range can be one record. Those labels do not settle every commencement question. Currency dates vary by source file. The retrieved repository snapshot is not a guarantee that every document is current on the retrieval date.",
        "",
        "## Five source-reviewed cases",
        "",
    ]
    for i, case in enumerate(review.get("cases", []), 1):
        urls = case.get("official_urls", [])
        links = " · ".join(_link(f"Source {j + 1}", url) for j, url in enumerate(urls))
        lines += [f"### {i}. {_md(case['title'])}", "", f"**{_md(case['citation'])}.** {_md(case['observation'])}", "",
                  f"**Origin:** {_md(case['origin_summary'])}", "", f"**Limit:** {_md(case['interpretation_limit'])}", "", links, ""]
    lines += ["## What Lean verifies", ""]
    if verification["core_passed"]:
        lines += [f"The core receipt records **{_num(core.get('named_theorems_and_regressions'))} checked declarations** using {core.get('toolchain', 'the pinned toolchain')}. The proofs establish soundness and completeness for the explicit finite obligation/prohibition model, sound diagnostic witnesses, integer-interval checks, and structural bounds. Synthetic regressions and a narrow Constitution Act, 1982 section 4 model are included. Counts of proof declarations are separate from counts of laws.", ""]
    else:
        lines += ["**Core verification is not confirmed by a passing, source-matching receipt.** Do not treat the current core as verified until that check succeeds.", ""]
    if verification["reviewed_arithmetic_passed"]:
        lines += ["A separate source-hash-bound arithmetic receipt records **four additional checked declarations**: 1.375 inches equals 34.925 mm; the printed thresholds differ; 32 mm meets one but not the other; and both lower bounds are jointly satisfiable. These prove arithmetic, not which threshold legally controls. [Arithmetic receipt](../lean/verification/reviewed-arithmetic-receipt.json).", ""]
    if verification["reviewed_designations_passed"]:
        lines += ["A further source-bound receipt records **five duplicate-record witnesses across four reviewed numbering cases**, using actual imported node constants. The Criminal Code contributes English and French witnesses. These are facts about repeated designations in the encoded source, not proofs of contradictory legal obligations. [Duplicate-record receipt](../lean/verification/reviewed-designations-receipt.json).", ""]
    if verification["corpus_passed"]:
        counts = corpus.get("counts", {})
        lines += [f"The separate corpus receipt records **{_num(verification['corpus_checked_modules'])}/{_num(verification['corpus_total_modules'])} generated modules checked**, covering {_num(counts.get('documents'))} language documents, {_num(counts.get('nodes'))} structural nodes and {_num(counts.get('references'))} reference records. It records {_num(counts.get('certified_explicit_references'))} explicit-reference target certificates and {_num(counts.get('certified_inferred_references'))} inferred-reference certificates. These check imported record identity/bounds; inferred legal scope remains an assumption.", ""]
    else:
        progress = f" Recorded module progress: {_num(verification['corpus_checked_modules'])}/{_num(verification['corpus_total_modules'])}." if verification["corpus_receipt_present"] else ""
        lines += ["**Full generated-corpus Lean compilation is pending or unconfirmed.** A passing receipt matching the analysis counts is required before claiming completion." + progress, ""]
    bills = data["bills"]
    if bills["full_projection_checked"]:
        coverage = bills["coverage"]
        bill_text = (
            f"The linter runs on a containing-section projection of all {_num(coverage.get('documents'))} language documents: {_num(coverage.get('section_identifiers'))} section identifiers and {_num(coverage.get('included_reference_records'))} supported reference edges. Its {_num(coverage.get('document_sentinels'))} document-level sentinels are bookkeeping records, not additional sections. "
            f"A synthetic bilingual repeal of Access to Information Act section 3 creates **{_num(bills['repeal']['counts']['introduced'])} newly unresolved citations**; explicit renumbering and corresponding citation repairs leave **{_num(bills['repaired']['counts']['introduced'])}**. "
            f"Historic Bill C-213 (first reading, 2016-01-28), replayed as a bilingual voting-age section replacement against this later snapshot, introduces **{_num(bills['historic']['counts']['introduced'])}** missing targets. This is not an introduction-date replay or a legal-validity result."
        )
        bill_limit = "The projection omits unresolved/inferred references, unsupported schedule contexts and ambiguous containing-section labels. It cannot detect paragraph removals inside a surviving section or changes of meaning behind an unchanged section number. Invalid amendment operations roll back the dry run. [Projection coverage](../examples/bills/full_snapshot_projection_coverage.json)."
    else:
        bill_text = "The linter applies an explicit amendment plan atomically. It checks missing/duplicate targets, exact phrase matches, renumbering and newly unresolved citations. The reduced historic C-213 replay replaces English/French section 3 against a later pinned snapshot; it is not an introduction-date reconstruction or a full-bill validity check."
        bill_limit = "A complete recorded run against the containing-section projection was not available when this report was built."
    lines += [
        "The trusted boundary includes official source selection, extraction, scope resolution, formal modeling and compilation/runtime assumptions. Lean does not prove that natural-language law was translated faithfully. Unsatisfiable model assumptions are reported separately; they cannot be read as a useful consistency result. No entire-corpus legal semantics, judicial interpretation, bilingual equivalence or blanket legal validity has been proved.",
        "",
        "## Bill lint and reproducibility",
        "",
        bill_text,
        "",
        bill_limit,
        "",
        "```sh",
        "python -m canadalaw.report --project .",
        "python -m unittest discover -s tests -v",
        "python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json",
        "cd lean",
        "python verify.py",
        "```",
        "",
        "Full import/audit commands and corpus proof verification are documented in the project README. The HTML explorer works offline. Relative evidence links use the accompanying project folder; official publication links need a connection.",
        "",
        "## What remains unfinished",
        "",
        "Full semantic translation and expert validation; complete historical amendment replay; automatic interpretation of arbitrary bills; provincial, territorial, municipal, Indigenous and case law; complete schedule/table reference resolution; and a reliable determination of the legal consequence of each candidate. The selected reviews do not estimate the automatic checker's precision. Source dates and historical notes are not treated as introducing-law proof.",
        "",
        "## Evidence files",
        "",
        "[Interactive explorer](CANADA_LAW_EXPLORER.html) · [Statistics](statistics.json) · [Candidates CSV](findings.csv) · [Full candidate evidence](findings.jsonl) · [Source review](../results-reviewed/review.json) · [Core receipt](../lean/verification/receipt.json)",
        "",
        "Official corpus instructions: https://laws.justice.gc.ca/eng/FAQ/index.html. Constitutional source: https://laws.justice.gc.ca/eng/Const/FullText.html. Bill source: https://www.parl.ca/DocumentViewer/en/42-1/bill/C-213/first-reading.",
        "",
    ]
    return "\n".join(lines)


_HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Canadian Federal Law Explorer</title>
<style>
:root{--ink:#142731;--muted:#526773;--paper:#f4f7f9;--line:#dce5e9;--teal:#087e8b;--dark:#123c48;--warm:#fff6df;--green:#16664a;--white:#fff;--shadow:0 6px 30px #132c3c08}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:#096b84;text-underline-offset:3px}a:hover{color:#124658}button,input,select{font:inherit}button{cursor:pointer}button:disabled{cursor:default;opacity:.45}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #e7a329;outline-offset:3px}header,.wrap{max-width:1220px;margin:auto;padding:0 28px}.masthead{padding-top:34px;display:flex;align-items:center;justify-content:space-between;gap:16px}.brand{font-size:13px;font-weight:750;letter-spacing:.1em;display:flex;align-items:center;gap:10px}.brand:before{content:"";width:14px;height:22px;background:var(--teal);border-radius:3px}.stamp{color:var(--muted);font-size:13px}.hero{padding:35px 0 20px}.eyebrow{font-size:13px;color:var(--teal);font-weight:750;letter-spacing:.07em;text-transform:uppercase}h1{font-size:clamp(32px,5vw,52px);line-height:1.1;letter-spacing:-.035em;margin:12px 0 16px;max-width:850px}h2{font-size:27px;line-height:1.25;letter-spacing:-.02em;margin:0 0 12px}h3{font-size:19px;line-height:1.4;margin:0 0 9px}p{margin:0 0 14px}.lede{font-size:19px;color:var(--muted);max-width:850px}.nav{display:flex;gap:20px;flex-wrap:wrap;padding:13px 0 25px;border-bottom:1px solid var(--line);font-size:14px;font-weight:600}.nav a{text-decoration:none;color:var(--muted)}section{scroll-margin-top:24px;margin:36px 0}.section-head{display:flex;align-items:start;justify-content:space-between;gap:20px;margin-bottom:18px}.section-head p{color:var(--muted);max-width:800px}.notice{background:var(--dark);color:#fff;border-radius:16px;padding:22px 25px;margin:25px 0}.notice strong{display:block;font-size:21px;margin-bottom:5px}.notice p{margin:0;color:#dcebf0}.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px}.metric{background:#fff;border:1px solid var(--line);border-radius:13px;padding:20px;box-shadow:var(--shadow)}.metric .number{font-size:34px;font-weight:760;line-height:1.15;letter-spacing:-.03em;margin-bottom:8px}.metric .label{font-size:14px;font-weight:650}.metric .sub{font-size:12px;color:var(--muted);line-height:1.45;margin-top:7px}.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:var(--shadow)}.fine{font-size:13px;color:var(--muted)}.space-top{margin-top:18px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}.compact{margin-bottom:0}.pill{display:inline-block;padding:3px 10px;border-radius:999px;background:#e8f3f4;color:#096774;font-size:12px;font-weight:650;line-height:1.6}.pill.warn{background:#fff1cc;color:#7f5905}.pill.good{background:#e8f4ed;color:#176244}.scroll{overflow:auto;border:1px solid var(--line);border-radius:12px;background:#fff}.scroll:focus-visible{outline:3px solid #e7a329}table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}th{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em;position:sticky;top:0;background:#f4f8fa;z-index:1}th,td{padding:14px 16px;border-bottom:1px solid var(--line);vertical-align:top}tbody tr:last-child td{border-bottom:0}.counts-table td:first-child{font-weight:600}.counts-table td:nth-child(2){font-variant-numeric:tabular-nums;white-space:nowrap}.review-table{min-width:900px}.review-table td:nth-child(1){width:24%}.review-table td:nth-child(2){width:38%}.review-table td:nth-child(3){width:26%}.review-table td:nth-child(4){width:12%}.review-detail{border-top:1px solid var(--line);padding-top:18px;margin-top:18px}.review-detail:first-child{border-top:0;margin-top:0;padding-top:0}details summary{cursor:pointer;font-weight:600;color:var(--dark)}details[open] summary{margin-bottom:12px}.evidence-list{display:flex;flex-wrap:wrap;gap:14px;margin:12px 0}.review-content{padding:5px 0 2px}blockquote{border-left:3px solid #b7d4dc;background:#f7fafb;margin:14px 0;padding:12px 16px;white-space:pre-wrap}.source-label{font-size:12px;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.03em;margin-bottom:5px}.toolbar{display:grid;grid-template-columns:minmax(220px,2fr) minmax(180px,1.3fr) 115px 145px;gap:10px;margin:18px 0 13px}.field label{display:block;font-size:12px;color:var(--muted);font-weight:650;margin-bottom:5px}.field input,.field select{border:1px solid #c5d4dc;border-radius:8px;background:#fff;color:var(--ink);padding:10px 11px;width:100%;min-height:44px}.bar{height:14px;display:flex;border-radius:10px;overflow:hidden;margin:14px 0 14px;background:#e8eef1}.bar span{min-width:2px}.legend{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:12px;color:var(--muted)}.legend-item{display:flex;align-items:center;gap:6px}.dot{width:9px;height:9px;display:inline-block;border-radius:3px}.candidate-table{min-width:930px}.candidate-table td:nth-child(1){width:19%}.candidate-table td:nth-child(2){width:25%}.candidate-table td:nth-child(3){width:10%}.candidate-table td:nth-child(4){width:36%}.candidate-table td:nth-child(5){width:10%}.candidate-title{font-weight:600;line-height:1.45;display:block}.cell-meta{font-size:11px;line-height:1.5;color:var(--muted);margin-top:7px;word-break:break-word}.small-btn{background:#fff;border:1px solid #c8d7de;border-radius:8px;padding:6px 11px;color:#18556b;font-size:13px;white-space:nowrap}.small-btn:hover{background:#f0f7f9}.expanded td{padding:20px 24px;background:#f8fbfc}.expanded[hidden]{display:none}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f1f6f8;border:1px solid #dce8ed;border-radius:9px;padding:14px;font:12px/1.55 ui-monospace,SFMono-Regular,Consolas,monospace;max-height:450px;overflow:auto}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:.88em;overflow-wrap:anywhere}dl{display:grid;grid-template-columns:150px minmax(0,1fr);gap:7px 16px;font-size:13px;margin:14px 0}dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}.pagination{display:flex;align-items:center;justify-content:space-between;gap:18px;margin:15px 0}.page-controls{display:flex;align-items:center;gap:10px;white-space:nowrap}.page-controls button{background:#fff;border:1px solid #bfced6;border-radius:8px;padding:8px 14px}.page-controls span{font-size:13px;color:var(--muted)}.downloads{display:flex;gap:12px;flex-wrap:wrap;margin-top:18px}.download{border:1px solid #bfd2da;background:#fff;border-radius:9px;text-decoration:none;padding:8px 13px;font-size:13px;font-weight:600}.statusline{font-weight:700;font-size:19px;margin:10px 0}.statusline.good{color:var(--green)}.statusline.pending{color:#825d08}.warnbox{padding:15px 17px;background:var(--warm);border-radius:10px;font-size:14px}.empty{text-align:center;color:var(--muted);padding:40px}footer{border-top:1px solid var(--line);padding:25px 0 35px;font-size:13px;color:var(--muted)}.nowrap{white-space:nowrap}.sr-only{position:absolute;clip:rect(0,0,0,0);width:1px;height:1px;overflow:hidden}
@media(max-width:850px){.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}.grid2{grid-template-columns:1fr}.toolbar{grid-template-columns:1fr 1fr}.section-head{display:block}.metric .number{font-size:31px}.panel{padding:20px}.masthead{align-items:flex-start}.stamp{max-width:150px;text-align:right}}
@media(max-width:520px){header,.wrap{padding:0 17px}.masthead{padding-top:22px}.hero{padding-top:28px}.lede{font-size:17px}.nav{gap:11px 18px}.notice{padding:19px}.notice strong{font-size:19px}.metric{padding:15px}.metric .number{font-size:28px}.metrics{gap:9px}.metric .label{font-size:13px}.panel{padding:17px}.toolbar{grid-template-columns:1fr 1fr}.field:first-child{grid-column:1/-1}.field:nth-child(2){grid-column:1/-1}.pagination{align-items:flex-start;flex-direction:column;gap:10px}h2{font-size:24px}section{margin:29px 0}dl{grid-template-columns:1fr;gap:2px}dd{margin-bottom:8px}}
@media print{.toolbar,.pagination,.downloads,.nav,.page-controls{display:none}.wrap,header{max-width:none;padding:0}.panel,.metric{box-shadow:none}body{background:#fff}.scroll{overflow:visible}table{font-size:10px}.candidate-table{min-width:0}section{break-inside:avoid}}
</style></head><body>
<header><div class="masthead"><div class="brand">CANADA / LAW</div><div class="stamp" id="stamp"></div></div><div class="hero"><div class="eyebrow">Federal corpus · English + French</div><h1>Canadian federal law explorer</h1><p class="lede">A pinned corpus, traceable structural checks, reviewed examples, and a small verified logic engine.</p></div><nav class="nav" aria-label="Page sections"><a href="#overview">Coverage</a><a href="#reviewed">Reviewed examples</a><a href="#candidates">Candidate browser</a><a href="#verification">What Lean checks</a><a href="#run">Files &amp; commands</a></nav></header>
<main class="wrap">
<div class="notice" id="notice"></div>
<section id="overview"><div class="section-head"><div><h2>What is in the snapshot</h2><p>Counts preserve language versions and source context. A record count is not a count of independent laws or proved propositions.</p></div></div><div class="metrics" id="metrics"></div><div class="panel space-top"><div class="scroll" tabindex="0" role="region" aria-label="Detailed corpus counts"><table class="counts-table"><thead><tr><th>Measure</th><th>Count</th><th>How to read it</th></tr></thead><tbody id="countRows"></tbody></table></div><p class="fine space-top" id="snapshotNote"></p><div id="snapshotLink"></div></div></section>
<section id="reviewed"><div class="section-head"><div><div class="eyebrow">Source review</div><h2>Five examples, checked against publications</h2><p>Numbering collisions and unequal printed quantities were checked in the source. Their legal effect requires interpretation. The selection does not estimate the automatic checker's accuracy.</p></div><span class="pill good" id="reviewBadge"></span></div><div class="scroll" tabindex="0" role="region" aria-label="Source-reviewed cases"><table class="review-table"><thead><tr><th>Provision</th><th>Observed in the publication</th><th>Origin evidence</th><th>Source</th></tr></thead><tbody id="reviewRows"></tbody></table></div><div class="panel space-top" id="reviewDetails"></div></section>
<section id="candidates"><div class="section-head"><div><div class="eyebrow">Automatic checks</div><h2>Browse the machine review queue</h2><p id="queueNote"></p></div><span class="pill warn">Review candidates</span></div><div class="panel"><div class="bar" id="categoryBar" aria-hidden="true"></div><div class="legend" id="legend"></div><div class="toolbar"><div class="field"><label for="search">Search title, provision, text or ID</label><input id="search" type="search" autocomplete="off" placeholder="Try Criminal Code, 84, or a phrase"></div><div class="field"><label for="kindFilter">Check</label><select id="kindFilter"><option value="">All checks</option></select></div><div class="field"><label for="languageFilter">Language</label><select id="languageFilter"><option value="">Both</option><option value="eng">English</option><option value="fra">French</option></select></div><div class="field"><label for="typeFilter">Instrument</label><select id="typeFilter"><option value="">All types</option><option value="act">Acts</option><option value="regulation">Regulations</option><option value="constitution">Constitution</option></select></div></div><div class="fine" id="resultCount" aria-live="polite"></div><div class="scroll space-top" tabindex="0" role="region" aria-label="Machine review candidates"><table class="candidate-table"><thead><tr><th>Check</th><th>Source</th><th>Section</th><th>What needs review</th><th>Evidence</th></tr></thead><tbody id="candidateRows"></tbody></table></div><div class="pagination"><div class="fine">Every row is a review item. Recorded history is context, not causal proof.</div><div class="page-controls"><button id="previous" type="button">Previous</button><span id="pageLabel"></span><button id="next" type="button">Next</button><label class="sr-only" for="pageSize">Rows per page</label><select id="pageSize" aria-label="Rows per page"><option value="25">25 rows</option><option value="50">50 rows</option><option value="100">100 rows</option></select></div></div></div></section>
<section id="verification"><div class="section-head"><div><div class="eyebrow">Proof boundaries</div><h2>What Lean checks</h2><p>Formal guarantees apply to the supplied model and generated data. Source interpretation remains a separate task.</p></div></div><div class="grid2"><article class="panel"><h3>Finite-model logic engine</h3><div id="coreStatus"></div><p>A world assigns values to explicit Boolean facts. Rules have an action, scope, trigger, exception and supplied priority. Lean proves the conflict checker matches this finite model and that each emitted witness contains opposing effective duties.</p><p>Integer intervals and a selected five-year House-term model are also checked. A synthetic seven-year ordinary term is flagged. Assumptions that admit no worlds receive a separate status.</p><a href="../lean/verification/receipt.json">Read core verification receipt</a></article><article class="panel"><h3>Generated corpus records</h3><div id="corpusStatus"></div><p id="corpusCounts"></p><p>The generated records describe imported text and structure. Target certificates can check the selected record's document and citation. They do not prove that a parser chose the legally correct target.</p><div id="corpusReceiptLink"></div></article></div><div class="warnbox space-top"><strong>Semantic coverage is incomplete.</strong> Natural-language rule extraction, legal interpretation, bilingual equivalence, case law, commencement and full historical replay are not established by compiling the records. The project has not proved that Canadian law is consistent or inconsistent.</div></section>
<section id="run"><div class="section-head"><div><h2>Reproduce and inspect</h2><p>Keep this HTML file for an offline view. The evidence files and runnable project preserve the full result.</p></div></div><div class="grid2"><article class="panel"><h3>Bill lint demonstrations</h3><p>The amendment tool checks an explicit, reviewed operation list. Invalid operations roll back the entire dry run. Repeal and renumbering show which citations become unresolved.</p><div id="billResults"></div><div class="evidence-list"><a href="../examples/bills/c213_42_1_README.md">Historic C-213 replay</a><a href="../examples/bills/full_snapshot_projection_coverage.json">Projection coverage</a><a href="../docs/BILL_LINT.md">Amendment tool guide</a></div><pre>python -m canadalaw.report --project .
python -m unittest discover -s tests -v
python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json
cd lean
python verify.py</pre></article><article class="panel"><h3>What remains to be done</h3><p>Translate and independently validate legal semantics; replay complete amendment histories; interpret arbitrary bill text; extend to provincial, territorial, municipal, Indigenous and case law; and determine the consequence of each candidate.</p><p>Some schedules, tables, implicit references and legal time rules remain outside supported resolution. Original publication evidence is distinguished from historical metadata and from a completed amendment replay.</p><div class="downloads"><a class="download" href="CANADA_LAW_REPORT.md" download>Read report</a><a class="download" href="statistics.json" download>Statistics JSON</a><a class="download" href="findings.csv" download>Candidates CSV</a><a class="download" href="findings.jsonl" download>Full evidence JSONL</a><a class="download" href="../results-reviewed/review.json" download>Source reviews</a><a class="download" href="../README.md">Project README</a></div></article></div></section>
<footer><p id="footerNote"></p><p class="compact">A source-linked research tool. Published observations and model guarantees are labeled separately.</p></footer></main>
<script id="dataset" type="application/json">__DATA_JSON__</script>
<script>
'use strict';
const data=JSON.parse(document.getElementById('dataset').textContent), stats=data.stats, metrics=data.metrics, review=data.review, verification=data.verification;
const byId=id=>document.getElementById(id), fmt=value=>Number(value||0).toLocaleString('en-CA');
function node(tag,text,klass){const el=document.createElement(tag);if(text!==undefined&&text!==null)el.textContent=String(text);if(klass)el.className=klass;return el;}
function append(parent,...children){for(const child of children)if(child)parent.append(child);return parent;}
function link(label,url){try{const parsed=new URL(url);if(!['https:','http:'].includes(parsed.protocol))return node('span',label);const a=node('a',label);a.href=parsed.href;a.target='_blank';a.rel='noopener noreferrer';return a;}catch{return node('span',label);}}
function evidenceLinks(urls){const box=node('div',null,'evidence-list');(urls||[]).forEach((url,i)=>box.append(link('Official source '+(i+1),url)));return box;}
function paragraph(parent,text,klass){parent.append(node('p',text,klass));}
function pretty(value){return JSON.stringify(value,null,2);}
const meta=stats.metadata||{};
byId('stamp').textContent='Snapshot retrieved '+(meta.retrieved_date||'date unrecorded');
append(byId('notice'),node('strong',fmt(metrics.reviewed_cases)+' published anomalies source-checked. '+fmt(metrics.confirmed_legal_errors)+' legal contradictions established.'),node('p','The checked observations are numbering collisions and unequal printed quantities. Their legal consequences remain open to interpretation.'));
const cards=[['unique_instruments','Distinct instruments','Acts, regulations and three constitutional texts; retained repealed material included.'],['language_documents','English + French documents','Each language version is counted as a document, not a separate instrument.'],['body_sections_english','English body-section records','Includes repealed-range placeholders and not-in-force markers.'],['references','Extracted reference records','Includes inferred, unresolved, bilingual and nonoperative records.']];
for(const [key,label,sub] of cards)append(byId('metrics'),append(node('article',null,'metric'),node('div',fmt(metrics[key]),'number'),node('div',label,'label'),node('div',sub,'sub')));
const countRows=[['All section records',metrics.raw_sections,'Both languages, all imported contexts.'],['Body-section records, both languages',metrics.body_sections_both,'Main bodies only; English '+fmt(metrics.body_sections_english)+', French '+fmt(metrics.body_sections_french)+'. A repealed range can be one record.'],['Body-section records marked present',metrics.body_sections_marked_present_both,'Includes “present in consolidation”; these labels do not settle all commencement questions.'],['All structural records',metrics.nodes,'Includes roots, sections, subsections, paragraphs, definitions and schedules.'],['Passages flagged for semantic review',metrics.rule_candidates,'Text patterns and definitions; no automatic proof of legal meaning.'],['Machine review candidates',metrics.candidates,'Potential source or model issues; not a count of errors in law.']];
for(const row of countRows){const tr=node('tr');row.forEach((value,i)=>tr.append(node('td',i===1?fmt(value):value)));byId('countRows').append(tr);}
byId('snapshotNote').textContent='Source-file currency dates vary. This is a pinned repository snapshot, not a guarantee that every text is current on '+(meta.retrieved_date||'the retrieval date')+'. English and French records are retained separately. The constitutional texts include interpretive and translation-status qualifications in their source.';
append(byId('snapshotLink'),node('span','Pinned source revision: ','fine'),link(meta.corpus_revision||'unrecorded','https://github.com/justicecanada/laws-lois-xml/tree/'+(meta.corpus_revision||'')));
byId('reviewBadge').textContent=fmt(metrics.origin_checked_cases)+' original-source traces';
for(const [index,item] of review.cases.entries()){
 const tr=node('tr');tr.append(append(node('td'),node('strong',(index+1)+'. '+item.citation)));tr.append(node('td',item.observation));tr.append(node('td',item.origin_summary));tr.append(append(node('td'),link('Open source',(item.official_urls||[])[0]||'')));byId('reviewRows').append(tr);
 const detail=node('details',null,'review-detail');detail.append(node('summary',(index+1)+'. '+item.title));const body=node('div',null,'review-content');paragraph(body,item.interpretation_limit);if(item.bilingual_comparison)paragraph(body,item.bilingual_comparison,'fine');body.append(evidenceLinks(item.official_urls));
 if(item.mechanical_witness){const w=item.mechanical_witness;paragraph(body,'Arithmetic witness: '+w.witness_mm+' mm meets the printed '+w.printed_mm+' mm minimum but falls below '+(w.converted_mm_numerator/w.converted_mm_denominator)+' mm. Both lower bounds can still be met together.','warnbox');}
 for(const source of item.evidence_nodes||[]){const label=node('div',(source.doc_id||'')+' · '+(source.citation||''),'source-label');body.append(label);body.append(node('blockquote',source.own_text||''));}
 const provenance=node('details');provenance.append(node('summary','Origin and exact source locators'));const proof={review_id:item.review_id,origin:item.origin,evidence:(item.evidence_nodes||[]).map(s=>({document:s.doc_id,citation:s.citation,source_xpath:s.source_xpath,source_sha256:s.source_sha256,text_sha256:s.text_sha256,source_current_date:s.source_current_date})),historical_replay_completed:item.historical_replay_completed};provenance.append(node('pre',pretty(proof)));body.append(provenance);detail.append(body);byId('reviewDetails').append(detail);
}
byId('queueNote').textContent=fmt(metrics.candidates)+' automatic review candidates. Most are unreviewed. A reference to repealed material can remain legally meaningful; an absent index match can be an extraction or scope limit. The five source reviews above are a separate, selected evidence set.';
const colors=['#1a6680','#4594a5','#83b3b7','#b9cebf','#bf9c63','#9e84a7','#c4a79b','#748da8'];
const kinds=Object.entries(stats.findings_by_kind||{}).sort((a,b)=>b[1]-a[1]);
kinds.forEach(([kind,count],i)=>{const color=colors[i%colors.length],segment=node('span');segment.style.width=(100*count/Math.max(1,metrics.candidates))+'%';segment.style.backgroundColor=color;byId('categoryBar').append(segment);const legend=node('span',null,'legend-item'),dot=node('span',null,'dot');dot.style.backgroundColor=color;append(legend,dot,node('span',(data.kind_labels[kind]||kind)+' · '+fmt(count)));byId('legend').append(legend);const option=node('option',(data.kind_labels[kind]||kind)+' ('+fmt(count)+')');option.value=kind;byId('kindFilter').append(option);});
const records=data.findings.map(item=>({...item,_search:[item.id,item.kind,item.title,item.document,item.section,item.description,pretty(item.details)].join(' ').toLocaleLowerCase()}));
let filtered=records,page=0,pageSize=25;
function rowEvidence(item){const box=node('div');append(box,node('h3',item.title+' · '+(item.section?'section '+item.section:'document')),node('p',item.description));const context=item.details.context||item.details.reference_text||'';if(context){box.append(node('div','Recorded source context','source-label'));box.append(node('blockquote',context));}box.append(evidenceLinks([item.source_url,item.pinned_source_url].filter(Boolean)));const dl=node('dl');[['Finding ID',item.id],['Document',item.document],['Source XPath',item.source_xpath],['Source SHA-256',item.source_sha256],['Evidence classification',item.evidence_level],['Legal-error status',item.legal_error_confirmed?'Marked confirmed in result':'Not established']].forEach(([label,value])=>append(dl,node('dt',label),node('dd',value)));box.append(dl);
 box.append(node('div','Recorded provision history','source-label'));if(item.history.length){const list=node('ul');item.history.forEach(h=>list.append(node('li',h.citation_text+(h.enact_id?' · enactment ID '+h.enact_id:''))));box.append(list);}else paragraph(box,'No provision history was captured for this location.','fine');paragraph(box,'History is contextual evidence. It does not identify the law that introduced a defect.','fine');const details=node('details');details.append(node('summary','Full recorded check details'));details.append(node('pre',pretty(item.details)));box.append(details);return box;}
function render(){const rows=byId('candidateRows');rows.replaceChildren();const pages=Math.max(1,Math.ceil(filtered.length/pageSize));page=Math.min(page,pages-1);const start=page*pageSize;for(const item of filtered.slice(start,start+pageSize)){const tr=node('tr'),kind=node('td');kind.append(node('span',data.kind_labels[item.kind]||item.kind,'pill'));kind.append(node('div',item.id,'cell-meta'));tr.append(kind);const source=node('td');source.append(link(item.title,item.source_url));source.append(node('div',item.document,'cell-meta'));tr.append(source);tr.append(node('td',item.section||'—'));tr.append(node('td',item.description));const button=node('button','View','small-btn');button.type='button';button.setAttribute('aria-expanded','false');button.setAttribute('aria-label','View evidence for '+item.id);tr.append(append(node('td'),button));const expanded=node('tr',null,'expanded');expanded.hidden=true;const cell=node('td');cell.colSpan=5;expanded.append(cell);button.addEventListener('click',()=>{expanded.hidden=!expanded.hidden;button.textContent=expanded.hidden?'View':'Close';button.setAttribute('aria-expanded',String(!expanded.hidden));if(!expanded.hidden&&!cell.childNodes.length)cell.append(rowEvidence(item));});append(rows,tr,expanded);}if(!filtered.length){const cell=node('td','No candidates match these filters.','empty');cell.colSpan=5;rows.append(append(node('tr'),cell));}byId('resultCount').textContent=filtered.length?'Showing '+fmt(start+1)+'–'+fmt(Math.min(start+pageSize,filtered.length))+' of '+fmt(filtered.length)+' candidates':'0 matching candidates';byId('pageLabel').textContent='Page '+fmt(page+1)+' of '+fmt(pages);byId('previous').disabled=page===0;byId('next').disabled=page>=pages-1;}
function filter(){const query=byId('search').value.trim().toLocaleLowerCase(),kind=byId('kindFilter').value,language=byId('languageFilter').value,type=byId('typeFilter').value;filtered=records.filter(item=>(!query||item._search.includes(query))&&(!kind||item.kind===kind)&&(!language||item.document.split(':')[0]===language)&&(!type||item.document.split(':')[1]===type));page=0;render();}
let searchTimer;byId('search').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(filter,130);});['kindFilter','languageFilter','typeFilter'].forEach(id=>byId(id).addEventListener('change',filter));byId('pageSize').addEventListener('change',()=>{pageSize=Number(byId('pageSize').value);page=0;render();});byId('previous').addEventListener('click',()=>{page--;render();});byId('next').addEventListener('click',()=>{page++;render();});render();
const core=verification.core||{},coreStatus=node('div',verification.core_passed?fmt(core.named_theorems_and_regressions)+' declarations checked':'Verification not confirmed','statusline '+(verification.core_passed?'good':'pending'));byId('coreStatus').append(coreStatus);if(verification.core_passed)paragraph(byId('coreStatus'),core.toolchain||'Pinned Lean toolchain','fine');else paragraph(byId('coreStatus'),'A passing receipt with matching source hashes is required.','fine');
if(verification.reviewed_arithmetic_passed){paragraph(byId('coreStatus'),'Four additional reviewed-arithmetic declarations have a matching source-bound receipt: 1.375 inches = 34.925 mm; 32 mm distinguishes the printed thresholds; both lower bounds remain jointly satisfiable.','fine');const arithmeticLink=node('a','Read arithmetic verification receipt');arithmeticLink.href='../lean/verification/reviewed-arithmetic-receipt.json';byId('coreStatus').append(arithmeticLink);}
const corpus=verification.corpus||{},counts=corpus.counts||{};byId('corpusStatus').append(node('div',verification.corpus_passed?'All recorded corpus modules checked':'Corpus compilation pending / unconfirmed','statusline '+(verification.corpus_passed?'good':'pending')));if(verification.corpus_passed){byId('corpusCounts').textContent=fmt(verification.corpus_checked_modules)+'/'+fmt(verification.corpus_total_modules)+' modules; '+fmt(counts.documents)+' language documents, '+fmt(counts.nodes)+' structural nodes and '+fmt(counts.references)+' reference records. Target certificates: '+fmt(counts.certified_explicit_references)+' explicit and '+fmt(counts.certified_inferred_references)+' inferred references. Inferred legal scope remains unverified.';}else{byId('corpusCounts').textContent='No complete proof claim is made for the generated corpus until a passing receipt agrees with these analysis counts.'+(verification.corpus_receipt_present?' Recorded progress: '+fmt(verification.corpus_checked_modules)+'/'+fmt(verification.corpus_total_modules)+' modules.':'');}if(verification.corpus_receipt_present){const a=node('a','Read corpus verification receipt');a.href='../lean/verification/corpus-receipt.json';byId('corpusReceiptLink').append(a);}
if(verification.reviewed_designations_passed){paragraph(byId('corpusReceiptLink'),'Five additional duplicate-record witnesses cover four reviewed numbering cases, with English and French witnesses for the Criminal Code. They check actual imported nodes and certify repeated designations, not conflicting legal duties.','fine');const a=node('a','Read duplicate-record verification receipt');a.href='../lean/verification/reviewed-designations-receipt.json';byId('corpusReceiptLink').append(a);}
byId('footerNote').textContent='Built from revision '+(meta.corpus_revision||'unrecorded')+'. '+fmt(stats.source_files)+' source files indexed; '+fmt(stats.history_items)+' history entries retained. Receipt status reflects the files present when this explorer was generated. Relative evidence downloads use the accompanying project folder.';
const bills=data.bills||{};if(bills.full_projection_checked){const coverage=bills.coverage;paragraph(byId('billResults'),'The containing-section projection covers '+fmt(coverage.documents)+' language documents, '+fmt(coverage.section_identifiers)+' section identifiers and '+fmt(coverage.included_reference_records)+' supported reference edges. '+fmt(coverage.document_sentinels)+' document-level sentinels are bookkeeping records, not additional sections.');paragraph(byId('billResults'),'Synthetic bilingual repeal of Access to Information Act section 3: '+fmt(bills.repeal.counts.introduced)+' newly unresolved citations. Explicit renumbering and citation repairs: '+fmt(bills.repaired.counts.introduced)+'. Historic C-213 voting-age replacement: '+fmt(bills.historic.counts.introduced)+' newly missing targets.','warnbox');paragraph(byId('billResults'),'The projection omits unresolved and inferred references, unsupported schedule contexts and ambiguous containing-section labels. It does not check paragraph removals inside a surviving section. The C-213 replay uses the later pinned snapshot, not the 2016 baseline, and does not decide legal validity.','fine');}else{paragraph(byId('billResults'),'Historic C-213 is demonstrated through an explicitly labeled reduced bilingual section-3 fixture. A full-projection receipt was not available when this page was generated.');}
</script></body></html>'''


def build_report(project_root: Path, output: Path | None = None) -> dict:
    project = Path(project_root).resolve()
    output = Path(output).resolve() if output else project / "results"
    output.mkdir(parents=True, exist_ok=True)
    data = _load(project)
    markdown = _markdown(data)
    # Escape script delimiters and Unicode line separators before embedding JSON.
    # Every later source value is inserted into the DOM through textContent.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("&", "\\u0026").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    html = _HTML.replace("__DATA_JSON__", payload)
    report = output / "CANADA_LAW_REPORT.md"
    explorer = output / "CANADA_LAW_EXPLORER.html"
    report.write_text(markdown, encoding="utf-8")
    explorer.write_text(html, encoding="utf-8")
    return {"report": str(report), "explorer": str(explorer), "report_word_count": len(markdown.split()),
            "explorer_bytes": explorer.stat().st_size, "findings_included": len(data["findings"]),
            "core_verified": data["verification"]["core_passed"], "corpus_verified": data["verification"]["corpus_passed"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    print(json.dumps(build_report(args.project, args.output), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
