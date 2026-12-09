#!/usr/bin/env python3
"""Verify that the delivered evidence, code, corpus and proof receipts agree.

This is a release-integrity check, not an independent legal interpretation or
replacement for replaying the Lean compiler. It checks every generated source
hash against an actual successful compiler receipt, reruns the Python tests,
and checks the pinned source inventory and final database counts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import platform
import sqlite3
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def read(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_sources():
    manifest = read("data/source/justice-snapshot.json")
    source = ROOT / "data/source/justice"
    expected = set()
    for entry in manifest["files"]:
        relative = entry["path"]
        path = (source / relative).resolve()
        require(path.is_relative_to(source.resolve()), "Source path escapes snapshot")
        require(path.is_file() and digest(path) == entry["sha256"], f"Source file changed: {relative}")
        require(relative not in expected, f"Duplicate source inventory entry: {relative}")
        expected.add(relative)
    actual = {p.relative_to(source).as_posix() for p in source.rglob("*")
              if p.is_file() and ".git" not in p.relative_to(source).parts}
    require(actual == expected, "Source file inventory differs from snapshot")
    return {"revision": manifest["revision"], "files": len(expected)}


def check_database():
    stats = read("results/statistics.json")
    manifest = read("lean/CanadaLaw/Generated/manifest.json")
    database = ROOT / "data/canada-final.sqlite"
    sha = digest(database)
    require(sha == manifest["database_sha256"], "Database differs from Lean export input")
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as conn:
        counts = {table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                  for table in ("documents", "nodes", "refs", "findings")}
        metadata = dict(conn.execute("SELECT key,value FROM metadata"))
        require(counts["documents"] == stats["documents"] == manifest["counts"]["documents"], "Document counts differ")
        require(counts["nodes"] == stats["nodes"] == manifest["counts"]["nodes"], "Node counts differ")
        require(counts["refs"] == stats["references_total"] == manifest["counts"]["references"], "Reference counts differ")
        require(counts["findings"] == stats["findings"], "Finding counts differ")
        require(metadata["corpus_revision"] == stats["metadata"]["corpus_revision"]
                == manifest["database_metadata"]["corpus_revision"], "Source revisions differ")
        require(json.loads(metadata["parse_errors"]) == [], "Source parse errors recorded")
        require(conn.execute("PRAGMA quick_check").fetchone()[0] == "ok", "Database quick_check failed")
    validation = read("results/database-validation.json")
    require(validation["integrity_check"] == "ok", "Recorded integrity check failed")
    require(all(v == 0 for k, v in validation.items() if k not in {"integrity_check", "node_range"}), "Recorded structural database validation failed")
    return {"sha256": sha, "counts": counts, "source_revision": metadata["corpus_revision"], "quick_check": "ok"}


def check_source_evidence():
    database = ROOT / "data/canada-final.sqlite"
    review = read("results-reviewed/review.json")
    checked_files = 0
    checked_nodes = 0
    with sqlite3.connect(f"file:{database}?mode=ro", uri=True) as conn:
        conn.row_factory = sqlite3.Row
        for row in conn.execute("SELECT path,category,sha256 FROM source_files"):
            base = ROOT / ("data/source" if row["category"] == "constitution" else "data/source/justice")
            path = (base / row["path"]).resolve()
            require(path.is_relative_to(base.resolve()), "Database source path escapes snapshot")
            require(path.is_file() and digest(path) == row["sha256"], f"Database source hash differs: {row['path']}")
            checked_files += 1
        for case in review["cases"]:
            require(case["review_status"] == "SOURCE_CONFIRMED", "Unexpected source-review status")
            require(not case["legal_error_confirmed"] and not case["logical_contradiction_confirmed"], "Unexpected legal contradiction claim")
            for node in case["evidence_nodes"]:
                actual = conn.execute("SELECT n.*,d.source_sha256 FROM nodes n JOIN documents d USING(doc_id) WHERE n.node_id=?",
                                      (node["node_id"],)).fetchone()
                require(actual is not None, "Reviewed evidence node missing")
                for field in ("doc_id", "kind", "label", "citation", "parent_id", "section_label", "region", "status",
                              "source_xpath", "own_text", "text_sha256", "source_sha256"):
                    require(actual[field] == node[field], f"Reviewed node {node['node_id']} changed: {field}")
                checked_nodes += 1
    require(len(review["cases"]) == review["published_anomaly_case_count"] == 5, "Reviewed case counts differ")
    gazettes = read("data/source/review-evidence/manifest.json")
    for source in gazettes:
        require(digest(ROOT / source["local_path"]) == source["sha256"], "Original Gazette PDF hash differs")
    bill = read("data/source/bills/C-213_42-1_manifest.json")
    for source in bill["sources"]:
        require(digest(ROOT / "data/source/bills" / source["file"]) == source["sha256"], "Original bill XML hash differs")
    provenance = read("examples/bills/c213_42_1_provenance.json")
    for source in provenance["baseline_sources"] + provenance["amendment_text_sources"]:
        require(digest(ROOT / source["path"]) == source["sha256"], "Bill demonstration source hash differs")
    return {"status": "passed", "database_source_files": checked_files,
            "reviewed_cases": len(review["cases"]), "reviewed_node_records": checked_nodes,
            "gazette_pdfs": len(gazettes), "bill_source_documents": len(bill["sources"])}


def check_core():
    receipt = read("lean/verification/receipt.json")
    require(receipt["status"] == "passed", "Core Lean verification is not passed")
    expected_sources = {"CanadaLaw/Logic.lean", "CanadaLaw/Intervals.lean", "CanadaLaw/Structures.lean",
                        "CanadaLaw/Examples.lean", "CanadaLaw/Constitution.lean", "CanadaLaw/JsonModel.lean",
                        "CanadaLaw.lean", "Main.lean", "lean-toolchain", "lakefile.toml", "verify.py"}
    require(set(receipt["source_sha256"]) == expected_sources, "Core source-hash coverage differs")
    require(receipt["named_theorems_and_regressions"] == len(receipt["theorems"]) == 28, "Core declaration counts differ")
    require(receipt["negative_proof_checks_rejected"] == 2 and receipt["json_parser_invalid_index_rejected"] is True,
            "Core negative-proof or invalid-model checks incomplete")
    for relative, sha in receipt["source_sha256"].items():
        require(digest(ROOT / "lean" / relative) == sha, f"Core source changed after verification: {relative}")
    require(not receipt["full_canadian_law_semantics_formalized"], "Unexpected full semantic claim")
    return {"status": "passed", "named_declarations": receipt["named_theorems_and_regressions"],
            "receipt_sha256": digest(ROOT / "lean/verification/receipt.json")}


def check_corpus():
    manifest_path = ROOT / "lean/CanadaLaw/Generated/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    receipt = read("lean/verification/corpus-receipt.json")
    require(receipt["status"] == "passed", "Full corpus Lean verification is not passed")
    require(receipt["manifest_sha256"] == digest(manifest_path), "Corpus manifest changed after verification")
    require(receipt["database_sha256"] == manifest["database_sha256"], "Corpus database hashes differ")
    require(digest(ROOT / "lean" / manifest["schema_source"]) == manifest["schema_sha256"]
            == receipt["schema_source_sha256"], "Corpus schema changed after verification")
    require(not receipt["failed_modules"], "Failed generated Lean modules")
    expected = {m["module"]: m for m in manifest["modules"]}
    actual = {m["module"]: m for m in receipt["module_results"]}
    require(len(expected) == len(manifest["modules"]) == receipt["total_modules"]
            == receipt["checked_modules"] == len(receipt["module_results"]) == len(actual), "Generated module counts differ")
    require(expected.keys() == actual.keys(), "Generated module inventory differs")
    for name, entry in expected.items():
        result = actual[name]
        require(result["status"] == "passed" and result["exit_code"] == 0, f"Module did not pass: {name}")
        require(digest(ROOT / "lean" / entry["source"]) == entry["source_sha256"]
                == result["source_sha256"], f"Generated source changed: {name}")
        require(entry["rows"] == result["rows"] and entry["kind"] == result["kind"], f"Module coverage changed: {name}")
    generated = ROOT / "lean/CanadaLaw/Generated"
    expected_paths = {(ROOT / "lean" / m["source"]).resolve() for m in expected.values()}
    require(expected_paths == {p.resolve() for p in generated.rglob("*.lean")}, "Unrecorded generated Lean source")
    expected_count_keys = {"documents", "nodes", "references", "certified_explicit_references", "certified_inferred_references"}
    require(set(receipt["verified_counts"]) == expected_count_keys, "Verified corpus count coverage is incomplete")
    require(all(receipt["verified_counts"][k] == manifest["counts"][k] for k in expected_count_keys), "Verified corpus row counts differ")
    require(receipt.get("wrong_target_identity_rejected") is True, "Negative target-identity proof was not rejected")
    return {"status": "passed", "modules": len(expected), "verified_counts": receipt["verified_counts"],
            "receipt_sha256": digest(ROOT / "lean/verification/corpus-receipt.json")}


def check_supplemental_proofs():
    observed = {}
    for name, count in [("arithmetic", 4), ("designations", 5)]:
        path = f"lean/verification/reviewed-{name}-receipt.json"
        receipt = read(path)
        require(receipt["status"] == "passed", f"Reviewed {name} proof verification is not passed")
        require(receipt["proof_count"] == len(receipt["named_declarations"]) == count, f"Reviewed {name} proof counts differ")
        require(len(set(receipt["named_declarations"])) == count, f"Duplicate reviewed {name} declarations")
        for relative, sha in receipt["source_sha256"].items():
            require(digest(ROOT / "lean" / relative) == sha, f"Reviewed {name} source changed: {relative}")
        require(not receipt["axioms_found"], f"Reviewed {name} proofs use unexpected axioms")
        if name == "arithmetic":
            require(set(receipt["source_sha256"]) == {"CanadaLaw/Structures.lean", "CanadaLaw/ReviewedArithmetic.lean"},
                    "Arithmetic source-hash coverage incomplete")
            require(receipt["compiler_exit_code"] == 0, "Arithmetic compilation did not succeed")
            require(digest(ROOT / "lean" / receipt["log"]) == receipt["log_sha256"], "Arithmetic proof log changed")
            require(set(receipt["axiom_free_declarations"]) == set(receipt["named_declarations"]), "Arithmetic axiom audit incomplete")
        else:
            manifest = read("lean/CanadaLaw/Generated/manifest.json")
            require(receipt["corpus_manifest_sha256"] == digest(ROOT / "lean/CanadaLaw/Generated/manifest.json"), "Designation proof manifest differs")
            require(receipt["database_sha256"] == manifest["database_sha256"], "Designation proof database differs")
            require(receipt["schema_source_sha256"] == manifest["schema_sha256"], "Designation proof schema differs")
            require(len(receipt["proofs"]) == count and all(p["status"] == "passed" for p in receipt["proofs"]), "Designation proof coverage incomplete")
            require(set(receipt["source_sha256"]) == {p["source"] for p in receipt["proofs"]}, "Designation source-hash coverage incomplete")
            require(all(p["source_sha256"] == receipt["source_sha256"][p["source"]] and p["exit_code"] == 0
                        for p in receipt["proofs"]), "Designation compiler evidence differs")
        observed[name] = {"status": "passed", "proof_count": count, "receipt_sha256": digest(ROOT / path)}
    return observed


def check_bills():
    coverage = read("examples/bills/full_snapshot_projection_coverage.json")
    observed = {}
    for filename, introduced in [("c213_full_snapshot_result.json", 0),
                                 ("full_snapshot_synthetic_repeal_result.json", 19),
                                 ("full_snapshot_synthetic_repaired_result.json", 0)]:
        report = read("examples/bills/" + filename)
        require(report["status"] == "ok" and report["applied"], f"Bill run failed: {filename}")
        require(report["corpus_projection"] == coverage, f"Bill run used different corpus coverage: {filename}")
        require(report["counts"]["introduced"] == introduced, f"Bill run changed result: {filename}")
        require(report["counts"]["before"]["references"] == coverage["included_reference_records"], "Bill reference count differs")
        observed[filename] = introduced
    return {"status": "passed", "projection": coverage, "introduced_missing_references": observed}


def run_tests():
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    (ROOT / "results/python-tests.log").write_text(stream.getvalue())
    hashes = {p.relative_to(ROOT).as_posix(): digest(p)
              for folder in ("canadalaw", "tests") for p in sorted((ROOT / folder).glob("*.py"))}
    receipt = {"status": "passed" if result.wasSuccessful() else "failed",
               "python": platform.python_version(), "tests_run": result.testsRun,
               "failures": len(result.failures), "errors": len(result.errors),
               "skipped": len(result.skipped), "source_sha256": hashes,
               "verified_at_utc": datetime.now(timezone.utc).isoformat()}
    (ROOT / "results/python-verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    require(result.wasSuccessful(), "Python regression tests failed; see results/python-tests.log")
    return {k: v for k, v in receipt.items() if k != "source_sha256"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/release-verification.json")
    args = parser.parse_args()
    receipt = {"schema": "canada-law-release-verification/v1", "status": "running",
               "verified_at_utc": datetime.now(timezone.utc).isoformat(), "checks": {}}
    try:
        for name, function in [("official_snapshot", check_sources), ("database", check_database),
                               ("source_evidence", check_source_evidence),
                               ("core_lean", check_core), ("full_corpus_lean", check_corpus),
                               ("supplemental_proofs", check_supplemental_proofs),
                               ("bill_demonstrations", check_bills), ("python_tests", run_tests)]:
            receipt["checks"][name] = function()
            print(json.dumps({"check": name, "status": "passed"}), flush=True)
        receipt["status"] = "passed"
    except Exception as error:
        receipt["status"] = "failed"
        receipt["error"] = str(error)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "receipt": str(args.output), "error": receipt.get("error")}), flush=True)
    return 0 if receipt["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
