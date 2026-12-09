#!/usr/bin/env python3
"""Package the reproducible project and its pinned data as two mergeable ZIPs.

Both archives extract into canada-law/. The data archive preserves the exact
official inputs without repository transport metadata. Every member is hashed
in the embedded manifest, and the complete archive is CRC-checked after writing.
Rebuildable compiler objects and development intermediates are not distributed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
EXCLUDED_PARTS = {".git", ".lake", "__pycache__", ".pytest_cache"}
PROJECT_DIRS = ("canadalaw", "docs", "tests", "scripts", "examples", "results", "results-reviewed", "lean", "output")
PROJECT_FILES = ("README.md", "NOTICE.md", "pyproject.toml", "requirements.txt", "requirements-report.txt")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def members(part: str) -> list[Path]:
    if part == "data":
        paths = [ROOT / "data/canada-final.sqlite"]
        paths.extend((ROOT / "data/source").rglob("*"))
    else:
        paths = [ROOT / name for name in PROJECT_FILES]
        for name in PROJECT_DIRS:
            paths.extend((ROOT / name).rglob("*"))
    return sorted(
        (p for p in paths if p.is_file()
         and not EXCLUDED_PARTS.intersection(p.relative_to(ROOT).parts)
         and p.suffix not in {".pyc", ".olean", ".ilean", ".tmp"}),
        key=lambda p: p.relative_to(ROOT).as_posix(),
    )


def package(part: str, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    target = output / f"canada-federal-law-{part}.zip"
    temporary = target.with_suffix(".zip.partial")
    inventory = members(part)
    records = []
    timestamp = datetime.now(timezone.utc)
    zip_date = timestamp.timetuple()[:6]
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=6, allowZip64=True) as archive:
        for index, path in enumerate(inventory, 1):
            relative = path.relative_to(ROOT).as_posix()
            info = zipfile.ZipInfo("canada-law/" + relative, date_time=zip_date)
            info.compress_type = zipfile.ZIP_DEFLATED
            info._compresslevel = 6
            info.external_attr = (0o100644 << 16)
            digest = hashlib.sha256()
            size = 0
            with path.open("rb") as source, archive.open(info, "w", force_zip64=True) as destination:
                for block in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(block)
                    destination.write(block)
                    size += len(block)
            records.append({"path": relative, "bytes": size, "sha256": digest.hexdigest()})
            if index % 1000 == 0:
                print(json.dumps({"part": part, "packaged_files": index, "total_files": len(inventory)}), flush=True)
        manifest = {
            "schema": "canada-law-distribution/v1",
            "part": part,
            "created_at_utc": timestamp.isoformat(),
            "extract_directory": "canada-law",
            "merge_instructions": "Extract both the project and data archives into the same parent directory.",
            "source_revision": "855cdfc65207a6906c414e09a77d7f93267c5356",
            "files": records,
        }
        archive.writestr("canada-law/" + part.upper() + "_MANIFEST.json",
                         json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    with zipfile.ZipFile(temporary) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise RuntimeError(f"Archive CRC validation failed: {bad}")
        if len(archive.namelist()) != len(records) + 1:
            raise RuntimeError("Archive member inventory mismatch")
    temporary.replace(target)
    receipt = {
        "schema": "canada-law-archive-receipt/v1", "status": "passed",
        "archive": target.name, "sha256": sha256_file(target),
        "archive_bytes": target.stat().st_size,
        "files": len(records), "uncompressed_bytes": sum(r["bytes"] for r in records),
        "crc_check": "passed", "embedded_manifest": part.upper() + "_MANIFEST.json",
    }
    target.with_suffix(".zip.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt), flush=True)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["data", "project", "all"], default="all")
    parser.add_argument("--output", type=Path, default=ROOT.parent / "deliverables")
    args = parser.parse_args()
    for part in (["data", "project"] if args.part == "all" else [args.part]):
        package(part, args.output.resolve())


if __name__ == "__main__":
    main()
