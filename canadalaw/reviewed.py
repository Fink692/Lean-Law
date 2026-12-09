"""Attach selected source reviews only when their pinned evidence still matches."""
from __future__ import annotations
import json
from pathlib import Path


def attach_reviews(conn,path:Path):
    if not path.exists():
        return {"published_anomaly_cases":0,"verified_original_source_traces":0,"matched_finding_records":0}
    review=json.loads(path.read_text())
    matched=0
    verified=0
    for case in review.get("cases",[]):
        ids=[]
        for n in case.get("evidence_nodes",[]):
            actual=conn.execute("SELECT n.doc_id,n.text_sha256,d.source_sha256 FROM nodes n JOIN documents d USING(doc_id) WHERE node_id=?",(n["node_id"],)).fetchone()
            if actual is None or actual["doc_id"]!=n["doc_id"] or actual["text_sha256"]!=n["text_sha256"] or actual["source_sha256"]!=n["source_sha256"]:
                raise ValueError(f"Review evidence mismatch: {case['review_id']} node {n['node_id']}. Re-review before reuse.")
            ids.append(n["node_id"])
        origin=case.get("origin",{})
        verified+=origin.get("status") in {"INTRODUCING_TEXT_VERIFIED","ORIGINAL_PUBLICATION_VERIFIED"}
        for node_id in ids:
            for row in conn.execute("SELECT finding_id,kind,details_json FROM findings WHERE node_id=?",(node_id,)).fetchall():
                if row["kind"] not in {"duplicate_sibling_designation","numeric_pair_discrepancy"}:
                    continue
                details=json.loads(row["details_json"])
                details["source_review"]={"id":case["review_id"],"classification":case["classification"],
                    "status":case["review_status"],"observation":case["observation"],
                    "interpretation_limit":case["interpretation_limit"],"origin":origin}
                details["causal_amendment"]=origin if origin.get("status")!="NOT_ESTABLISHED" else "NOT_ESTABLISHED"
                conn.execute("UPDATE findings SET evidence_level='source_confirmed_published_anomaly',details_json=? WHERE finding_id=?",(json.dumps(details,ensure_ascii=False),row["finding_id"]))
                matched+=1
    return {"published_anomaly_cases":len(review.get("cases",[])),"verified_original_source_traces":verified,
        "matched_finding_records":matched,"confirmed_operative_legal_contradictions":0,
        "review_sample_is_representative":False,"evidence_integrity":"all selected node-text and source-file hashes matched"}
