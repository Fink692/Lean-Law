#!/usr/bin/env python3
"""Capture sources for a bounded model of the acknowledged Crown lease gap.

This script reads the frozen v1 database and XML. It never modifies them.
The formal model is a reviewed interpretation, not an automatic translation.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from lxml import etree, html

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
OUT = HERE / "evidence"
OUT.mkdir(exist_ok=True)

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

connection = sqlite3.connect(f"file:{PROJECT / 'data/canada-final.sqlite'}?mode=ro", uri=True)
connection.row_factory = sqlite3.Row
records = []
for doc_id, sections in [
    ("eng:act:F-11", ["85", "99"]),
    ("eng:regulation:SOR-95-226", ["2.1", "4", "5", "6", "10"]),
]:
    document = dict(connection.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone())
    source = PROJECT / "data/source/justice" / document["source_path"]
    data = source.read_bytes()
    assert digest(data) == document["source_sha256"]
    saved = OUT / source.name
    shutil.copyfile(source, saved)
    nodes = [dict(row) for row in connection.execute(
        "SELECT * FROM nodes WHERE doc_id=? AND section_label IN (" + ",".join("?" for _ in sections) + ") ORDER BY node_id",
        (doc_id, *sections),
    )]
    records.append({"document": document, "source_copy": saved.name, "nodes": nodes})
connection.close()

annual = PROJECT / "data/source/justice/annual-statutes-lois-annuelles/en/2009/2009-c2_E.xml"
tree = etree.parse(str(annual))
matches = tree.xpath('.//Section[normalize-space(Label)="370."]')
assert len(matches) == 1
amendment = etree.tostring(matches[0], encoding="utf-8", pretty_print=True)
(OUT / "2009-c2-section-370.xml").write_bytes(amendment)
(OUT / "frozen-source-bindings.json").write_text(json.dumps({
    "schema": 1,
    "snapshot_commit": "855cdfc65207a6906c414e09a77d7f93267c5356",
    "documents": records,
    "introducing_amendment": {
        "citation": "S.C. 2009, c. 2, s. 370",
        "original_xml": str(annual.relative_to(PROJECT)),
        "original_sha256": digest(annual.read_bytes()),
        "xpath": tree.getpath(matches[0]),
        "extracted_xml": "2009-c2-section-370.xml",
        "extracted_sha256": digest(amendment),
    },
}, ensure_ascii=False, indent=2) + "\n")

urls = {
    "treasury-board-2026-plan.html": "https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html",
    "treasury-board-red-tape-review.html": "https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/red-tape-review-progress-report.html",
    "introducing-amendment-2009.html": "https://laws-lois.justice.gc.ca/eng/AnnualStatutes/2009_2/page-29.html",
    "crown-corporation-regulations-current.html": "https://laws-lois.justice.gc.ca/eng/regulations/SOR-95-226/FullText.html?wbdisable=true",
    "financial-administration-act-99-current.html": "https://laws-lois.justice.gc.ca/eng/acts/F-11/section-99.html?wbdisable=true",
}
manifest = []
for name, url in urls.items():
    try:
        with urlopen(Request(url, headers={"User-Agent": "CanadaLawResearch/0.2"}), timeout=45) as response:
            data = response.read()
            final_url = response.url
        (OUT / name).write_bytes(data)
        doc = html.fromstring(data)
        for element in doc.xpath('//script|//style'):
            element.drop_tree()
        text = "\n".join(line.strip() for line in doc.text_content().splitlines() if line.strip())
        (OUT / name.replace(".html", ".txt")).write_text(text + "\n")
        manifest.append({"name": name, "url": url, "final_url": final_url,
            "sha256": digest(data), "bytes": len(data),
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "status": "saved"})
    except Exception as error:
        manifest.append({"name": name, "url": url, "status": "failed", "error": str(error)})
(OUT / "web-sources.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({"frozen_documents": len(records), "nodes": sum(len(x["nodes"]) for x in records),
    "web_saved": sum(x["status"] == "saved" for x in manifest), "web_total": len(manifest)}))
