#!/usr/bin/env python3
"""Compile the four reviewed unit-arithmetic claims and bind their source hashes.

Uses a temporary build directory, the pinned Lean 4.19.0 toolchain and only the
standard distribution. Does not rely on a stale project object file or log.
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
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DECLARATIONS = [
    "CanadaLaw.ReviewedArithmetic.exact_conversion",
    "CanadaLaw.ReviewedArithmetic.printed_thresholds_unequal",
    "CanadaLaw.ReviewedArithmetic.distinguishing_32mm_example",
    "CanadaLaw.ReviewedArithmetic.both_lower_bounds_are_satisfiable",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path: Path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=ROOT)
    parser.add_argument("--toolchain-bin", type=Path)
    args = parser.parse_args(argv)
    project = args.project.resolve()
    lean_root = project / "lean"
    out = lean_root / "verification"
    out.mkdir(parents=True, exist_ok=True)
    receipt_path = out / "reviewed-arithmetic-receipt.json"
    log_path = out / "reviewed-arithmetic.log"
    sources = ["CanadaLaw/Structures.lean", "CanadaLaw/ReviewedArithmetic.lean"]
    receipt = {"schema": "canada-law-reviewed-arithmetic-verification/v1", "status": "running",
               "started_at_utc": datetime.now(timezone.utc).isoformat(), "commands": [],
               "proof_count": 0, "named_declarations": [], "axiom_free_declarations": [],
               "legal_interpretation_proved": False, "semantic_scope": "Exact integer arithmetic for the manually reviewed printed unit thresholds."}
    atomic_json(receipt_path, receipt)
    env = os.environ.copy()
    if args.toolchain_bin:
        env["PATH"] = str(args.toolchain_bin.resolve()) + os.pathsep + env.get("PATH", "")
    output_parts = []
    try:
        lean = shutil.which("lean", path=env.get("PATH"))
        if not lean:
            raise RuntimeError("Pinned Lean 4.19.0 is not on PATH; supply --toolchain-bin.")
        hashes = {relative: digest(lean_root / relative) for relative in sources}
        receipt["source_sha256"] = hashes
        receipt["proof_source"] = sources[-1]
        receipt["proof_source_sha256"] = hashes[sources[-1]]

        def run(command):
            result = subprocess.run(command, cwd=lean_root, env=env, text=True, capture_output=True, timeout=60)
            log = result.stdout + result.stderr
            receipt["commands"].append({"command": command, "cwd": str(lean_root), "exit_code": result.returncode})
            output_parts.append(log)
            if result.returncode != 0:
                raise RuntimeError("Compiler command failed: " + log)
            return result.stdout, log

        version, _ = run([lean, "--version"])
        version = version.strip()
        receipt["toolchain"] = version
        if not version.startswith("Lean (version 4.19.0,"):
            raise RuntimeError("Expected the pinned Lean 4.19.0 toolchain; received " + version)
        with tempfile.TemporaryDirectory(prefix="canada-law-arithmetic-") as directory:
            build = Path(directory)
            (build / "CanadaLaw").mkdir()
            env["LEAN_PATH"] = str(build)
            dependency = build / "CanadaLaw/Structures.olean"
            run([lean, "-o", str(dependency), str(lean_root / sources[0])])
            object_path = build / "CanadaLaw/ReviewedArithmetic.olean"
            _, proof_log = run([lean, "-o", str(object_path), str(lean_root / sources[1])])
            checked = re.findall(r"'([^']+)' does not depend on any axioms", proof_log)
            if sorted(checked) != sorted(DECLARATIONS) or "error:" in proof_log or "sorryAx" in proof_log or "Lean.ofReduceBool" in proof_log:
                raise RuntimeError("The log does not show exactly the four expected axiom-free declarations.")
            if any(digest(lean_root / name) != expected for name, expected in hashes.items()):
                raise RuntimeError("A proof source changed during verification.")
            receipt.update(status="passed", proof_count=len(checked), named_declarations=checked,
                           axiom_free_declarations=checked, axioms_found=[], compiler_exit_code=0,
                           olean_sha256=digest(object_path), dependency_olean_sha256=digest(dependency))
    except Exception as exc:
        receipt.update(status="failed", error=str(exc))
    log_path.write_text("".join(output_parts), encoding="utf-8")
    receipt.update(completed_at_utc=datetime.now(timezone.utc).isoformat(), log="verification/reviewed-arithmetic.log", log_sha256=digest(log_path))
    atomic_json(receipt_path, receipt)
    print(json.dumps({"status": receipt["status"], "proof_count": receipt["proof_count"], "receipt": str(receipt_path),
                      **({"error": receipt["error"]} if "error" in receipt else {})}, indent=2))
    return 0 if receipt["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
