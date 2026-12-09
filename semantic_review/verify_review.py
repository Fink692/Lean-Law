#!/usr/bin/env python3
"""Verify the bounded semantic-review models and their retained inputs.

Default: recheck the frozen corpus bindings with the case-specific verifiers,
then freshly compile every Lean source in this addendum and audit its axioms.
--models-only: compile retained models without needing the separate v1 corpus.
Neither mode proves natural-language translation or complete legal meaning.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()

def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)

def root_bindings(check_database: bool) -> dict:
    connection = None
    if check_database:
        connection = sqlite3.connect(f"file:{PROJECT / 'data/canada-final.sqlite'}?mode=ro", uri=True)
        connection.row_factory = sqlite3.Row
    node_count = 0
    files = {}
    for name in ["crown_leases", "pension_elections"]:
        base = HERE / "root" / name / "evidence"
        bindings = json.loads((base / "frozen-source-bindings.json").read_text())
        for entry in bindings["documents"]:
            document = entry["document"]
            source = base / entry["source_copy"]
            require(digest(source) == document["source_sha256"], f"Retained XML changed: {source}")
            files[str(source.relative_to(HERE))] = digest(source)
            for node in entry["nodes"]:
                require(hashlib.sha256(node["own_text"].encode()).hexdigest() == node["text_sha256"],
                    f"Normalized text digest mismatch: {node['node_id']}")
                if connection:
                    actual = connection.execute("SELECT * FROM nodes WHERE node_id=?", (node["node_id"],)).fetchone()
                    require(actual is not None, f"Pinned node absent: {node['node_id']}")
                    for field in ["doc_id", "citation", "source_xpath", "own_text", "text_sha256"]:
                        require(actual[field] == node[field], f"Node mismatch: {node['node_id']} {field}")
                node_count += 1
        if "introducing_amendment" in bindings:
            amendment = bindings["introducing_amendment"]
            require(digest(base / amendment["extracted_xml"]) == amendment["extracted_sha256"],
                "Amendment excerpt hash mismatch")
            if check_database:
                require(digest(PROJECT / amendment["original_xml"]) == amendment["original_sha256"],
                    "Original annual statute hash mismatch")
        for source in json.loads((base / "web-sources.json").read_text()):
            if source["status"] == "saved":
                path = base / source["name"]
                require(digest(path) == source["sha256"], f"Captured official source changed: {path}")
                require(path.stat().st_size == source["bytes"], f"Source size mismatch: {path}")
                files[str(path.relative_to(HERE))] = digest(path)
    if connection:
        connection.close()
    return {"selected_node_records": node_count, "database_comparison": check_database,
        "retained_files_checked": len(files), "files_sha256": files}

def compile_models(lean: Path, output: Path) -> dict:
    sources = sorted(p for p in HERE.rglob("*.lean") if ".verification" not in p.parts)
    require(bool(sources), "No Lean sources found")
    # Current addendum imports use sibling modules. Resolve those first and
    # keep all compiled outputs outside the evidence/source directories.
    by_name = {p.stem: p for p in sources}
    require(len(by_name) == len(sources), "Ambiguous local Lean module names")
    dependencies = {}
    for path in sources:
        imports = re.findall(r"^import\s+(\S+)", path.read_text(), re.M)
        dependencies[path] = {by_name[x] for x in imports if x in by_name}
    order, remaining = [], set(sources)
    while remaining:
        ready = sorted(p for p in remaining if dependencies[p].issubset(set(order)))
        require(bool(ready), "Local Lean import cycle")
        order.extend(ready)
        remaining.difference_update(ready)
    objects = {p: output / "build" / p.relative_to(HERE).with_suffix(".olean") for p in sources}
    for target in objects.values():
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            target.unlink()
    environment = dict(os.environ)
    environment["LEAN_PATH"] = os.pathsep.join(str(p) for p in sorted({x.parent for x in objects.values()}))
    modules, all_axioms, all_declarations = [], set(), []
    for path in order:
        source = path.read_text()
        # This is an auxiliary audit. The actual assurance is fresh kernel
        # checking plus the complete theorem axiom inventories below.
        code = re.sub(r"/\-.*?\-/", "", source, flags=re.S)
        code = re.sub(r"--[^\n]*", "", code)
        require(not re.search(r"\b(?:sorry|admit|axiom|native_decide|implemented_by)\b", code),
            f"Unreviewed proof shortcut: {path}")
        names = re.findall(r"^theorem\s+(\w+)", code, re.M)
        audits = re.findall(r"^#print\s+axioms\s+(\S+)", code, re.M)
        require(len(names) == len(audits), f"Every named theorem needs an axiom audit: {path}")
        command = [str(lean), "-o", str(objects[path]), str(path)]
        result = subprocess.run(command, cwd=path.parent, env=environment,
            capture_output=True, text=True, timeout=180)
        log = result.stdout + result.stderr
        logfile = output / "logs" / path.relative_to(HERE).with_suffix(".log")
        logfile.parent.mkdir(parents=True, exist_ok=True)
        logfile.write_text(log)
        require(result.returncode == 0, f"Lean rejected {path}: {log}")
        reports = re.findall(r"'([^']+)' (does not depend on any axioms|depends on axioms: \[[^\]]*\])", log)
        require(len(reports) == len(names), f"Missing theorem audit output: {path}")
        declarations = []
        for name, report in reports:
            axioms = [] if report.startswith("does not") else [x.strip() for x in report.split("[", 1)[1][:-1].split(",") if x.strip()]
            require(set(axioms) <= {"Quot.sound", "propext", "Classical.choice"}, f"Unexpected axioms: {name}: {axioms}")
            declarations.append({"name": name, "axioms": axioms})
            all_axioms.update(axioms)
        all_declarations.extend(declarations)
        module = {"source": str(path.relative_to(HERE)), "source_sha256": digest(path),
            "exit_code": result.returncode, "theorem_count": len(names),
            "log": str(logfile.relative_to(HERE)), "log_sha256": digest(logfile),
            "declarations": declarations}
        modules.append(module)
        if path.parent.name in {"crown_leases", "pension_elections"}:
            (path.parent / "lean-verification.log").write_text(log)
            (path.parent / "lean-verification.json").write_text(json.dumps({
                **module, "status": "passed", "version": subprocess.check_output([str(lean), "--version"], text=True).strip(),
                "command": f"lean {path.name}", "output": log.splitlines(),
            }, indent=2) + "\n")
    return {"module_count": len(modules), "theorem_count": len(all_declarations),
        "axiom_free_theorem_count": sum(not d["axioms"] for d in all_declarations),
        "axioms_found": sorted(all_axioms), "modules": modules}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", type=Path)
    parser.add_argument("--models-only", action="store_true")
    args = parser.parse_args()
    found = str(args.lean) if args.lean else shutil.which("lean")
    require(bool(found), "Pass --lean /path/to/lean-4.19.0-linux/bin/lean or put it on PATH")
    lean = Path(found).resolve()
    version = subprocess.check_output([str(lean), "--version"], text=True).strip()
    require("version 4.19.0" in version, f"This release pins Lean4.19.0, found {version}")
    output = HERE / ".verification"
    output.mkdir(exist_ok=True)
    receipt_path = HERE / "VERIFICATION.json"
    if receipt_path.exists():
        receipt_path.unlink()
    case_checks = []
    if not args.models_only:
        commands = [
            [sys.executable, str(HERE / "numeric/verify_models.py"), "--lean", str(lean)],
            [sys.executable, str(HERE / "numeric/tax112/verify_models.py"), "--lean", str(lean)],
            [sys.executable, str(HERE / "bilingual/verify_tobacco.py"), "--toolchain-bin", str(lean.parent)],
        ]
        accessible = HERE / "bilingual/verify_accessible.py"
        if accessible.exists():
            commands.append([sys.executable, str(accessible), "--toolchain-bin", str(lean.parent)])
        for command in commands:
            result = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True, timeout=180)
            require(result.returncode == 0, f"Source verifier failed: {command[1]}\n{result.stdout}\n{result.stderr}")
            case_checks.append({"verifier": str(Path(command[1]).relative_to(HERE)),
                "exit_code": result.returncode, "output": result.stdout.strip()})
    bindings = root_bindings(not args.models_only)
    compiled = compile_models(lean, output)
    receipt = {"schema": "canada-law-substantive-review-verification/v1", "status": "passed",
        "review_date": "2026-12-08", "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "models-only" if args.models_only else "corpus-and-models",
        "lean_version": version, "verifier_sha256": digest(Path(__file__)),
        "source_verifiers": case_checks, "root_source_bindings": bindings, **compiled,
        "trust_boundary": "Formal consequences of manually reviewed bounded models. Source authenticity, faithful legal interpretation, completeness of exceptions, adjudicative facts, and novelty are not proved by Lean.",
        "proves_complete_canadian_law": False,
        "proves_novel_operative_legal_contradiction": False}
    receipt_path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ["status", "mode", "module_count", "theorem_count", "axiom_free_theorem_count", "axioms_found"]}))

if __name__ == "__main__":
    main()
