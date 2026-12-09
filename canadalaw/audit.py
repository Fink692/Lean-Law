"""Conservative reference resolution and structural review-candidate generation.

An unresolved index lookup is never promoted to a legal contradiction. References
with inferred scope are counted separately and cannot create hard findings.
"""
from __future__ import annotations
import collections
import csv
import hashlib
import json
import re
import sqlite3
from pathlib import Path

from .corpus import LABEL_RE, RANGE_RE, canonical_code

SUPPORTED_SCOPES = {"markup_internal", "markup_external", "markup_internal_explicit_external", "lexical_explicit_local", "lexical_explicit_external"}
RESOLVED = {"resolved", "target_repealed", "target_not_in_force", "repealed_range_target"}


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def canonical_designation(label):
    """A leading asterisk is the publisher's commencement footnote marker."""
    return re.sub(r"^\*(?=\d)", "", label)


def source_url(conn, node_id):
    row = conn.execute("SELECT n.*,d.source_url,d.language,d.kind AS document_kind,d.source_path FROM nodes n JOIN documents d USING(doc_id) WHERE node_id=?",(node_id,)).fetchone()
    if row is None:
        return ""
    if row["document_kind"] == "constitution":
        return json.loads(row["attributes_json"]).get("source_url",row["source_url"])
    if row["region"] == "body" and row["section_label"] and LABEL_RE.fullmatch(row["section_label"]):
        return row["source_url"].rsplit("/",1)[0]+f"/section-{row['section_label']}.html"
    return row["source_url"]


def history_for(conn, node_id):
    """Return section history as contextual evidence, NOT an error-introduction date."""
    current = node_id
    while current is not None:
        rows = conn.execute("SELECT citation_text,enact_id,item_type,attributes_json FROM history WHERE node_id=?",(current,)).fetchall()
        if rows:
            return [{**dict(r),"attributes":json.loads(r["attributes_json"])} for r in rows]
        row=conn.execute("SELECT parent_id FROM nodes WHERE node_id=?",(current,)).fetchone()
        current=row[0] if row else None
    return []


def insert_finding(conn,kind,doc_id,node_id,description,details,ref_id=None,severity="review",evidence="mechanical_structural_candidate"):
    identity=json.dumps([kind,doc_id,node_id,ref_id,details],sort_keys=True,ensure_ascii=False)
    fid="CA-"+hashlib.sha256(identity.encode()).hexdigest()[:16]
    conn.execute("INSERT OR REPLACE INTO findings VALUES(?,?,?,?,?,?,?,?,?,?)", (
        fid,kind,severity,evidence,doc_id,node_id,ref_id,description,json.dumps(details,ensure_ascii=False),0))
    return fid


def resolve_references(conn):
    docs={r["doc_id"]:dict(r) for r in conn.execute("SELECT * FROM documents")}
    targets=collections.defaultdict(lambda:collections.defaultdict(list))
    ranges=collections.defaultdict(list)
    for n in conn.execute("SELECT node_id,doc_id,citation,kind,label,status FROM nodes WHERE region='body' AND kind IN ('Section','Subsection','Paragraph','Subparagraph','Clause','Subclause','Subsubclause')"):
        citation=canonical_designation(n["citation"])
        if LABEL_RE.fullmatch(citation):
            targets[n["doc_id"]][citation].append((n["node_id"],n["status"],n["kind"]))
        if n["kind"] == "Section" and n["status"] == "repealed":
            match=RANGE_RE.fullmatch(n["label"])
            if match and " et " not in n["label"]:
                ranges[n["doc_id"]].append((int(match[1]),int(match[2]),n["node_id"]))
    updates=[]
    query="SELECT r.*,n.status AS source_status,n.region AS source_region FROM refs r JOIN nodes n ON n.node_id=r.source_node ORDER BY r.ref_id"
    for row in conn.execute(query):
        r=dict(row)
        resolution,target_doc,target_node,note="",None,None,""
        scope=r["scope"]
        inferred=scope=="lexical_unqualified"
        if "/Reserved[" in r["source_xpath"]:
            resolution="reserved_editorial_context"
        elif scope not in SUPPORTED_SCOPES and not inferred:
            resolution="not_resolved_context" if scope.startswith(("nonoperative","nonbody")) else "unsupported_scope"
        elif r["source_status"] in {"repealed","not_in_force"}:
            resolution="source_inactive"
        elif r["target_kind"] not in {"act","regulation","constitution"}:
            resolution="outside_document_types"
        elif not r["target_code"]:
            resolution="unlinked_markup"
        else:
            language=r["source_document"].split(":")[0]
            code=canonical_code(r["target_code"])
            target_doc=f"{language}:{r['target_kind']}:{code}"
            if code.lower()=="const":
                if re.search(r"1867",r["reference_text"]):
                    target_doc=f"{language}:constitution:constitution-1867"
                elif re.search(r"Charter|Charte|constitution.*1982|constitutionnelle.*1982",r["reference_text"],re.I):
                    target_doc=f"{language}:constitution:constitution-1982"
                elif re.search(r"Canada.*1982|1982.*Canada",r["reference_text"],re.I):
                    target_doc=f"{language}:constitution:canada-act-1982"
                else:
                    resolution="constitutional_collection_reference"
            if not resolution:
                if target_doc not in docs:
                    resolution="missing_document_in_snapshot"
                elif not r["target_label"]:
                    target_node=docs[target_doc]["root_node"]
                    resolution={"repealed":"target_repealed","not_in_force":"target_not_in_force"}.get(docs[target_doc]["status"],"resolved")
                elif not LABEL_RE.fullmatch(r["target_label"]):
                    resolution="unsupported_label_syntax"
                else:
                    matches=targets[target_doc].get(r["target_label"],[])
                    if len(matches)==1:
                        target_node,status,_=matches[0]
                        resolution={"repealed":"target_repealed","not_in_force":"target_not_in_force"}.get(status,"resolved")
                    elif len(matches)>1:
                        resolution="ambiguous_target"
                        note=json.dumps({"matching_node_ids":[m[0] for m in matches]})
                    else:
                        label=r["target_label"]
                        hits=[n for lo,hi,n in ranges[target_doc] if label.isdigit() and lo<=int(label)<=hi]
                        if len(hits)==1:
                            target_node=hits[0]
                            resolution="repealed_range_target"
                        else:
                            resolution="missing_provision_in_snapshot"
                            # Some citations name a section range or another schedule; no claim of invalid law.
                            note="No unique matching body provision in the imported snapshot. Historical, replacement, scope and commencement rules need review."
        if inferred:
            resolution="inferred_"+resolution
            note="Local scope was inferred from unqualified words; this is not a verified legal citation target. "+note
        updates.append((resolution,target_doc,target_node,note,r["ref_id"]))
        if not inferred and resolution in {"missing_document_in_snapshot","missing_provision_in_snapshot","ambiguous_target","target_repealed","target_not_in_force","repealed_range_target"}:
            description={
                "missing_document_in_snapshot":"The linked instrument is not present in this imported consolidated corpus.",
                "missing_provision_in_snapshot":"The cited designation was not found in the target body's supported provision index.",
                "ambiguous_target":"The imported provision index contains multiple matches for the cited designation.",
                "target_repealed":"The referenced target is marked repealed in the imported source.",
                "target_not_in_force":"The referenced target is explicitly marked not in force in the imported source.",
                "repealed_range_target":"The cited section falls inside a range of repealed sections in the source.",
            }[resolution]
            insert_finding(conn,resolution,r["source_document"],r["source_node"],description,{
                "reference_text":r["reference_text"],"context":r["context_text"],"target_document":target_doc,
                "target_label":r["target_label"],"target_node":target_node,"scope":scope,"extraction":r["extraction"],
                "source_xpath":r["source_xpath"],"interpretation_note":"Interpretation Act ss.43–44, preserved historical operation, incorporated instruments, quoted text and bilingual context can make this legally effective. Review required.",
                "causal_amendment":"NOT_ESTABLISHED"},ref_id=r["ref_id"])
        if len(updates)>=5000:
            conn.executemany("UPDATE refs SET resolution=?,target_document=?,target_node=?,note=? WHERE ref_id=?",updates)
            updates=[]
    if updates:
        conn.executemany("UPDATE refs SET resolution=?,target_document=?,target_node=?,note=? WHERE ref_id=?",updates)


def structural_findings(conn):
    # A numbering collision requires SAME parent, type and operative region.
    # Equal labels in different sections/schedules/definitions are not collisions.
    rows=conn.execute("""SELECT doc_id,parent_id,kind,label,group_concat(node_id) AS ids,count(*) AS n
      FROM nodes WHERE region='body' AND label!='' AND kind IN ('Section','Subsection','Paragraph','Subparagraph','Clause','Subclause')
      GROUP BY doc_id,parent_id,kind,label HAVING count(*)>1""").fetchall()
    for row in rows:
        ids=[int(n) for n in row["ids"].split(",")]
        insert_finding(conn,"duplicate_sibling_designation",row["doc_id"],ids[0],
            "Two imported sibling provisions of the same kind have the same designation.",
            {"parent_node":row["parent_id"],"kind":row["kind"],"label":row["label"],"node_ids":ids,
             "causal_amendment":"NOT_ESTABLISHED","qualification":"Structural source/model anomaly; alternative versions and drafting context need review."})
    docs={r["doc_id"]:dict(r) for r in conn.execute("SELECT * FROM documents WHERE kind IN ('act','regulation')")}
    inventories=collections.defaultdict(set)
    for r in conn.execute("SELECT doc_id,label FROM nodes WHERE kind='Section' AND region='body'"):
        label=r["label"]
        m=RANGE_RE.fullmatch(label)
        if m:
            label=m[1]+".."+m[2]
        else:
            label=re.sub(r"\s+(?:and|et)\s+", " & ", label)
        inventories[r["doc_id"]].add(label)
    for doc_id,doc in docs.items():
        if doc["language"]!="eng":
            continue
        other="fra:"+doc_id.split(":",1)[1]
        if other not in docs:
            insert_finding(conn,"missing_language_document",doc_id,doc["root_node"],
                "No French counterpart with the normalized instrument identifier is present in this snapshot.",{"expected":other})
        elif inventories[doc_id]!=inventories[other]:
            insert_finding(conn,"bilingual_section_inventory_difference",doc_id,doc["root_node"],
                "The English and French body section designations differ after normalizing simple ranges.",
                {"french_document":other,"english_only":sorted(inventories[doc_id]-inventories[other]),
                 "french_only":sorted(inventories[other]-inventories[doc_id]),
                 "qualification":"This compares numbering only. It neither proves a conflict of meaning nor assumes identical paragraph organization."})


def statistics(conn):
    def count(table):return conn.execute("SELECT count(*) FROM "+table).fetchone()[0]
    def grouped(table,col,where="1=1"):
        return {str(r[0]):r[1] for r in conn.execute(f'SELECT "{col}",count(*) FROM {table} WHERE {where} GROUP BY "{col}"')}
    metadata=dict(conn.execute("SELECT key,value FROM metadata"))
    out={"metadata":metadata,"documents":count("documents"),
         "unique_instruments":conn.execute("SELECT count(DISTINCT instrument_id) FROM documents").fetchone()[0],
         "documents_by_language":grouped("documents","language"),
         "documents_by_kind":grouped("documents","kind"),"document_status":grouped("documents","status"),
         "document_language_kind":[dict(r) for r in conn.execute("SELECT language,kind,count(*) AS count FROM documents GROUP BY language,kind")],
         "nodes":count("nodes"),"node_kinds":grouped("nodes","kind"),"node_regions":grouped("nodes","region"),
         "node_status":grouped("nodes","status"),"sections_raw":grouped("nodes","doc_id", "0=1"),
         "section_inventory":[dict(r) for r in conn.execute("SELECT d.language,d.kind,n.region,n.status,count(*) AS count FROM nodes n JOIN documents d USING(doc_id) WHERE n.kind='Section' GROUP BY d.language,d.kind,n.region,n.status")],
         "references_total":count("refs"),"references_by_extraction":grouped("refs","extraction"),
         "references_by_scope":grouped("refs","scope"),"reference_resolution":grouped("refs","resolution"),
         "rule_candidate_nodes":count("candidates"),"formally_translated_corpus_semantic_rules":0,
         "history_items":count("history"),"source_files":count("source_files"),
         "source_files_by_category":grouped("source_files","category"),"source_parse_status":grouped("source_files","parse_status"),
         "annual_provisions":count("annual_provisions"),"findings":count("findings"),"findings_by_kind":grouped("findings","kind"),
         "confirmed_legal_errors":0,"exact_error_introducing_amendments":0,
         "lookup_current_dates":grouped("documents","lookup_current_date"),
         "xml_current_dates":grouped("documents","current_date")}
    cats=collections.Counter()
    for r in conn.execute("SELECT categories_json FROM candidates"):
        cats.update(json.loads(r[0]))
    out["rule_candidate_categories"]=dict(cats)
    return out


def export_results(conn,output:Path,stats):
    output.mkdir(parents=True,exist_ok=True)
    (output/"statistics.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2)+"\n")
    metadata=dict(conn.execute("SELECT key,value FROM metadata"))
    source_commit=metadata["corpus_revision"]
    with (output/"findings.jsonl").open("w") as f,(output/"findings.csv").open("w",newline="") as csvfile:
        writer=csv.DictWriter(csvfile,fieldnames=["finding_id","kind","evidence_level","document","source_section","source_url","description","target","legal_error_confirmed","causal_amendment"])
        writer.writeheader()
        for row in conn.execute("SELECT f.*,n.section_label,n.source_xpath,d.title,d.source_path,d.source_sha256 FROM findings f JOIN nodes n USING(node_id) JOIN documents d ON d.doc_id=f.doc_id ORDER BY f.kind,f.doc_id,f.node_id"):
            r=dict(row)
            r["details"]=json.loads(r.pop("details_json"))
            r["source_url"]=source_url(conn,r["node_id"])
            r["source_revision"]=source_commit
            r["pinned_source_url"]=f"https://github.com/justicecanada/laws-lois-xml/blob/{source_commit}/{r['source_path']}"
            r["provision_history"]=history_for(conn,r["node_id"])
            origin=r["details"].get("source_review",{}).get("origin",{})
            r["provenance_confidence"]="SOURCE_LOCATION_EXACT; "+origin.get("status","CAUSAL_AMENDMENT_NOT_ESTABLISHED")
            f.write(json.dumps(r,ensure_ascii=False)+"\n")
            writer.writerow({"finding_id":r["finding_id"],"kind":r["kind"],"evidence_level":r["evidence_level"],
                "document":r["title"],"source_section":r["section_label"],"source_url":r["source_url"],"description":r["description"],
                "target":str(r["details"].get("target_document",""))+" "+str(r["details"].get("target_label","")),
                "legal_error_confirmed":False,"causal_amendment":origin.get("instrument","NOT_ESTABLISHED")})
    with (output/"documents.csv").open("w",newline="") as f:
        rows=conn.execute('SELECT doc_id,instrument_id,language,kind,title,status,lookup_current_date,"current_date",last_amended,source_path,source_url,source_sha256 FROM documents ORDER BY doc_id')
        writer=csv.writer(f);writer.writerow([d[0] for d in rows.description]);writer.writerows(rows)
    with (output/"source_manifest.jsonl").open("w") as f:
        for r in conn.execute("SELECT * FROM source_files ORDER BY path"):
            f.write(json.dumps(dict(r),ensure_ascii=False)+"\n")


def audit(database:Path,output:Path,source:Path|None=None):
    conn=connect(database)
    conn.execute("DELETE FROM findings")
    from .scopes import preprocess_explicit_scopes
    from .numeric import screen_corpus
    from .reviewed import attach_reviews
    source=Path(source) if source else Path(database).resolve().parent/"source"/"justice"
    scope_summary=preprocess_explicit_scopes(conn,source)
    resolve_references(conn)
    structural_findings(conn)
    numeric_summary=screen_corpus(conn,Path(output))
    review_summary=attach_reviews(conn,Path(output).resolve().parent/"results-reviewed"/"review.json")
    conn.commit()
    stats=statistics(conn)
    stats["explicit_scope_preprocessing"]=scope_summary
    stats["numeric_screen"]=numeric_summary
    stats["source_review"]=review_summary
    export_results(conn,Path(output),stats)
    conn.close()
    return stats
