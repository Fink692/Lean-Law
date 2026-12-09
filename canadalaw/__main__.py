from __future__ import annotations
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description="Reproducible Canadian federal-law structural analysis")
    commands = p.add_subparsers(dest="command", required=True)
    ingest = commands.add_parser("ingest", help="Import pinned official XML and constitutional HTML")
    ingest.add_argument("--source", type=Path, default=Path("data/source/justice"))
    ingest.add_argument("--database", type=Path, default=Path("data/canada.sqlite"))
    ingest.add_argument("--constitution", type=Path, default=Path("data/source/constitution"))
    audit = commands.add_parser("audit", help="Resolve references and create review candidates")
    audit.add_argument("--database", type=Path, default=Path("data/canada.sqlite"))
    audit.add_argument("--output", type=Path, default=Path("results"))
    audit.add_argument("--source", type=Path, default=Path("data/source/justice"))
    args = p.parse_args()
    if args.command == "ingest":
        from .corpus import ingest as run
        print(run(args.source, args.database, args.constitution))
    elif args.command == "audit":
        from .audit import audit as run
        print(json.dumps(run(args.database, args.output,args.source),ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
