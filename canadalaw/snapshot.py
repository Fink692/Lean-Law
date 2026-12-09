"""Recover a pinned source revision from Git or a fully checked source archive."""
from __future__ import annotations
import hashlib,json,re,subprocess
from pathlib import Path


def source_revision(source:Path) -> str:
    source=Path(source).resolve()
    if (source/".git").exists():
        revision=subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()
        dirty=subprocess.check_output(["git","-C",str(source),"status","--porcelain"],text=True)
        if dirty.strip():
            raise ValueError("Official source checkout has changes. Use a clean pinned checkout or a separately recorded snapshot.")
        return revision
    manifest_path=source.parent/(source.name+"-snapshot.json")
    if not manifest_path.exists():
        return "UNRECORDED"
    manifest=json.loads(manifest_path.read_text())
    revision=manifest.get("revision","")
    if not re.fullmatch(r"[0-9a-f]{40}",revision):
        raise ValueError("Archive source manifest has no valid revision.")
    expected=set()
    for record in manifest["files"]:
        path=(source/record["path"]).resolve()
        if not path.is_relative_to(source):raise ValueError("Unsafe source manifest path")
        expected.add(path.relative_to(source).as_posix())
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=record["sha256"]:
            raise ValueError(f"Source archive mismatch: {record['path']}")
    actual={p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file() and ".git" not in p.parts}
    # The original repository includes one tiny non-XML regs.txt file that is
    # outside the law importer. It is included in the archive manifest too.
    if actual!=expected:
        raise ValueError("The source archive file inventory differs from its recorded snapshot.")
    return revision
