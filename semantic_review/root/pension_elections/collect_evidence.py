#!/usr/bin/env python3
"""Read-only extraction and official-source capture for the OSB implementation gap."""
import hashlib
import json
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from lxml import html

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
OUT = HERE / "evidence"
OUT.mkdir(exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()

c = sqlite3.connect(f"file:{PROJECT / 'data/canada-final.sqlite'}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
bindings = []
for doc_id, sections in [
    ("eng:act:P-36", ["13.1", "25", "26", "42.1"]),
    ("fra:act:P-36", ["13.1", "25", "26", "42.1"]),
    ("eng:regulation:C.R.C.,_c._1358", [str(i) for i in range(59, 80)]),
    ("fra:regulation:C.R.C.,_c._1358", [str(i) for i in range(59, 80)]),
]:
    doc = dict(c.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone())
    source = PROJECT / "data/source/justice" / doc["source_path"]
    data = source.read_bytes()
    assert sha(data) == doc["source_sha256"]
    target = OUT / (doc["language"] + "-" + source.name)
    shutil.copyfile(source, target)
    nodes = [dict(x) for x in c.execute(
        "SELECT * FROM nodes WHERE doc_id=? AND section_label IN (" + ",".join("?" for _ in sections) + ") ORDER BY node_id",
        (doc_id, *sections),
    )]
    bindings.append({"document": doc, "source_copy": target.name, "nodes": nodes})
c.close()
(OUT / "frozen-source-bindings.json").write_text(json.dumps({
    "snapshot_commit": "855cdfc65207a6906c414e09a77d7f93267c5356",
    "documents": bindings,
}, ensure_ascii=False, indent=2) + "\n")

urls = {
    "enacting-law-2000-c12.pdf": "https://www.parl.ca/Content/Bills/362/Government/C-23/C-23_4/C-23_4.pdf",
    "commencement-gazette-2012-01-04.pdf": "https://gazette.gc.ca/rp-pr/p2/2012/2012-01-04/pdf/g2-14601.pdf",
    "commencement-order-SI-2011-118.html": "https://gazette.gc.ca/rp-pr/p2/2012/2012-01-04/html/si-tr118-eng.html",
    "pssa-section13-1-current.html": "https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1.html",
    "pssa-section13-1-before-expansion.html": "https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1-20050401.html",
    "pssr-current.html": "https://laws-lois.justice.gc.ca/eng/regulations/C.R.C.,_c._1358/FullText.html?wbdisable=true",
    "official-retirement-examples.html": "https://www.canada.ca/en/public-services-procurement/services/pay-pension/public-service-pension-plan/retired/entitlement-information-packages/2-more-years-pensionable-service.html",
}
manifest = []
for name, url in urls.items():
    try:
        with urlopen(Request(url, headers={"User-Agent": "CanadaLawResearch/0.2"}), timeout=45) as response:
            data = response.read()
            final_url = response.url
        if name.endswith(".pdf") and not data.startswith(b"%PDF"):
            raise ValueError("Response is not a PDF")
        (OUT / name).write_bytes(data)
        if name.endswith(".html"):
            doc = html.fromstring(data)
            for element in doc.xpath('//script|//style'):
                element.drop_tree()
            txt = "\n".join(x.strip() for x in doc.text_content().splitlines() if x.strip())
            (OUT / name.replace(".html", ".txt")).write_text(txt + "\n")
        manifest.append({"name": name, "url": url, "final_url": final_url,
            "sha256": sha(data), "bytes": len(data),
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "status": "saved"})
    except Exception as error:
        manifest.append({"name": name, "url": url, "status": "failed", "error": str(error)})

# Reuse the exact official administrative admissions already captured for
# the Crown lease case, retaining their original retrieval metadata.
other = HERE.parent / "crown_leases/evidence"
for record in json.loads((other / "web-sources.json").read_text()):
    if record["name"].startswith("treasury-board-") and record["status"] == "saved":
        for ext in ["html", "txt"]:
            name = record["name"].replace(".html", "." + ext)
            shutil.copyfile(other / name, OUT / name)
        manifest.append({**record, "reused_capture": True})
(OUT / "web-sources.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({"documents": len(bindings), "nodes": sum(len(b["nodes"]) for b in bindings),
    "web_saved": sum(x["status"] == "saved" for x in manifest), "web_total": len(manifest)}))
