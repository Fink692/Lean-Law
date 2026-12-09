"""Recheck pinned evidence and compile the limited literal-rate arithmetic model.

This does not authenticate the original Gazette scan, automate its visual reading,
or determine the currently payable legal rate. See TOBACCO_RATE.md.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess

from lxml import etree

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
NAMESPACE = "CanadaLaw.SemanticReview.TobaccoRates."
THEOREMS = [
    "dollar_cent_conversion", "english_rate_conversion", "french_rate_conversion",
    "tenfold_rate", "tenfold_total", "every_positive_quantity_differs",
    "thousand_pounds_english_is_25_dollars", "thousand_pounds_french_is_250_cents",
    "zero_quantity_equal_negative_control", "original_rates_equal_negative_control",
    "original_totals_equal_negative_control",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain-bin", type=Path)
    args = parser.parse_args()
    lean = str(args.toolchain_bin / "lean") if args.toolchain_bin else shutil.which("lean")
    if not lean:
        raise SystemExit("Lean not found; pass --toolchain-bin or put Lean 4.19.0 on PATH")
    case_path = HERE / "tobacco-evidence.json"
    case = json.loads(case_path.read_text())
    validated = []
    connection = sqlite3.connect((PROJECT / "data/canada-final.sqlite").as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    for evidence in case["frozen_evidence"]:
        doc, node = evidence["document"], evidence["node"]
        source = PROJECT / evidence["source_file"]
        check(digest(source) == doc["source_sha256"], f"Raw source hash changed: {source}")
        actual = connection.execute("SELECT * FROM nodes WHERE node_id=?", (node["node_id"],)).fetchone()
        check(actual is not None, "Pinned node missing")
        for key in ("doc_id", "citation", "source_xpath", "own_text", "text_sha256"):
            check(actual[key] == node[key], f"Pinned node field changed: {node['node_id']} {key}")
        check(hashlib.sha256(node["own_text"].encode()).hexdigest() == node["text_sha256"], "Text digest mismatch")
        elements = etree.parse(str(source)).xpath(node["source_xpath"])
        check(len(elements) == 1, "Pinned XPath not unique")
        raw_text = " ".join("".join(elements[0].find("Text").itertext()).split())
        check(raw_text == node["own_text"], "Raw XML text differs from pinned extracted text")
        token = "2.5¢" if doc["language"] == "eng" else "0,0025 $"
        check(token in raw_text, f"Expected rate token absent: {token}")
        validated.append({"node_id": node["node_id"], "doc_id": doc["doc_id"],
                          "source_sha256": doc["source_sha256"], "text_sha256": node["text_sha256"]})
    connection.close()
    for name, record in case["files"].items():
        check(digest(HERE / name) == record["sha256"], f"Evidence hash mismatch: {name}")
        check((HERE / name).stat().st_size == record["bytes"], f"Evidence size mismatch: {name}")
    source = HERE / "TobaccoRates.lean"
    source_text = source.read_text()
    for name, value in {"unitsPerDollar": 10000, "unitsPerCent": 100, "englishRate": 250,
                        "frenchRate": 25, "originalFrenchRate": 250}.items():
        check(re.search(rf"^def {name} : Nat := {value}$", source_text, re.M) is not None,
              f"Manually reviewed model constant changed: {name}")
    obj = HERE / "TobaccoRates.olean"
    if obj.exists():
        obj.unlink()
    command = [lean, "-o", str(obj), str(source)]
    version = subprocess.run([lean, "--version"], capture_output=True, text=True, check=True).stdout.strip()
    result = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True)
    log = result.stdout + result.stderr
    log_path = HERE / "tobacco-lean.log"
    log_path.write_text(log)
    declarations = []
    for theorem in THEOREMS:
        name = NAMESPACE + theorem
        if f"'{name}' does not depend on any axioms" in log:
            axioms = []
        else:
            match = re.search(re.escape(f"'{name}' depends on axioms: [") + r"([^\]]*)\]", log)
            check(match is not None, f"Missing axiom report for {name}")
            axioms = [item.strip() for item in match.group(1).split(",") if item.strip()]
        check(set(axioms) <= {"propext", "Quot.sound", "Classical.choice"}, f"Unexpected axiom: {name}")
        declarations.append({"name": name, "axioms": axioms})
    receipt = {
        "status": "passed" if result.returncode == 0 and obj.is_file() else "failed",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "compiler": version, "command": command, "exit_code": result.returncode,
        "source_sha256": digest(source), "verifier_sha256": digest(Path(__file__)),
        "evidence_manifest_sha256": digest(case_path), "evidence_files_checked": len(case["files"]),
        "validated_frozen_nodes": validated, "declarations": declarations,
        "log_sha256": digest(log_path), "object_sha256": digest(obj) if obj.is_file() else None,
        "trust_boundary": "Numeric normalization and original-scan visual interpretation are manual; kernel checks arithmetic only. No current payable-rate or actual-loss conclusion.",
    }
    (HERE / "tobacco-lean-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "theorems": len(declarations),
                      "frozen_nodes_checked": len(validated), "evidence_files_checked": len(case["files"])}))
    return 0 if receipt["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
