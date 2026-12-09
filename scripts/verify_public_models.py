#!/usr/bin/env python3
"""Compile the retained semantic Lean models without raw evidence archives.
This does NOT check source provenance or legal interpretation. Original receipts
are preserved because compilation runs in a disposable temporary directory.
"""
import argparse, importlib.util, json, os, shutil, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lean", default=shutil.which("lean"))
    args = p.parse_args()
    if not args.lean:
        p.error("Install Lean 4.19.0 or pass --lean /path/to/lean")
    lean = Path(os.path.abspath(args.lean))
    os.environ.setdefault("ELAN_TOOLCHAIN", "leanprover/lean4:v4.19.0")
    version = subprocess.check_output([str(lean), "--version"], text=True, cwd=ROOT / "lean").strip()
    if "version 4.19.0" not in version:
        raise SystemExit(f"Expected Lean 4.19.0; found {version}")
    source = ROOT / "semantic_review"
    with tempfile.TemporaryDirectory(prefix="canada-law-models-") as tmp:
        copy = Path(tmp) / "semantic_review"
        copy.mkdir()
        for path in [source / "verify_review.py", *source.rglob("*.lean")]:
            target = copy / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
        spec = importlib.util.spec_from_file_location("review_verifier", copy / "verify_review.py")
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        result = verifier.compile_models(lean, copy / ".verification")
        assert result["module_count"] == 8 and result["theorem_count"] == 75
        print(json.dumps({"status": "passed", "scope": "model compilation only", "lean_version": version, **result}, indent=2))

if __name__ == "__main__":
    main()
