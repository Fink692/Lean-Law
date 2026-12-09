"""Census all frozen nodes. Lexical candidates are not semantic translations."""
import argparse,collections,gzip,hashlib,json,re,sqlite3
from pathlib import Path
PATTERNS={
'obligation':r'\b(?:shall|must|required to|doit|doivent|est tenu|sont tenus)\b',
'prohibition':r'\b(?:shall not|must not|may not|no person shall|no person may|interdit|ne peut|ne peuvent|ne doit)\b',
'permission_or_power':r'\b(?:may|peut|peuvent|is authorized|autorisé)\b',
'entitlement':r'\b(?:entitled to|right to|has the right|a droit|ont droit|a le droit)\b',
'definition_or_status':r'\b(?:means|includes|deemed|qualified|s\u2019entend|est réputé|comprend|désigne|a qualité)\b',
'condition':r'\b(?:if|where|when|provided that|in the event|si|lorsque|quand|dans le cas)\b',
'exception_or_priority':r'\b(?:unless|except|subject to|despite|notwithstanding|sauf|malgré|sous réserve|à moins)\b',
'time':r'\b(?:before|after|within|until|no later than|days?|months?|years?|avant|après|dans les|jusqu\u2019|jours?|mois|ans?)\b',
'quantity':r'\d+(?:[.,]\d+)?\s*(?:%|per cent|pour cent|dollars?|kg|mm|days?|jours?)\b|\$\s*\d',
'sanction':r'\b(?:guilty|liable|penalty|offence|imprisonment|fine|coupable|infraction|amende|emprisonnement)\b',
'quantifier':r'\b(?:every|each|any|no person|all|tout|toute|tous|toutes|nul|quiconque|chaque)\b',
'reference':r'\b(?:section|subsection|paragraph|article|paragraphe|alinéa)\s+\d',
'calculation':r'\b(?:calculated|determined|formula|amount|sum|calculé|déterminé|formule|montant)\b'}
COMPILED={k:re.compile(v,re.I) for k,v in PATTERNS.items()}

def classify(region,status,kind,txt):
    if region not in {'body','schedule'}:return 'excluded_context',[]
    if status not in {'present','present_in_consolidation'}:return 'excluded_status',[]
    if not txt.strip():return 'structural_container',[]
    roles=[k for k,p in COMPILED.items() if p.search(txt)]
    if kind in {'Definition','FormulaDefinition'} and 'definition_or_status' not in roles:roles.append('definition_or_status')
    return ('candidate' if roles else 'unclassified_text'),roles

def run(db,output=None):
    c=sqlite3.connect(f'file:{Path(db).resolve()}?mode=ro',uri=True);c.execute('pragma temp_store=FILE')
    revision=c.execute("SELECT value FROM metadata WHERE key='corpus_revision'").fetchone()
    if revision!=('855cdfc65207a6906c414e09a77d7f93267c5356',):
        c.close();raise ValueError('unexpected corpus revision; revalidate snapshot before running this release')
    counts=collections.Counter();langs=collections.Counter();tags=collections.Counter();sections=collections.Counter()
    writer=gzip.open(output,'wt',encoding='utf-8',compresslevel=3) if output else None
    digest=hashlib.sha256();total=0
    try:
        for nid,did,lang,kind,region,status,citation,txt,h,parent in c.execute('SELECT n.node_id,n.doc_id,d.language,n.kind,n.region,n.status,n.citation,n.own_text,n.text_sha256,n.parent_id FROM nodes n JOIN documents d ON d.doc_id=n.doc_id ORDER BY n.node_id'):
            disposition,roles=classify(region,status,kind,txt or '');total+=1;counts[disposition]+=1;langs[(lang,disposition)]+=1;tags.update(roles)
            if kind=='Section':sections[(lang,disposition)]+=1
            line=json.dumps([nid,did,lang,kind,region,status,citation,parent,h,disposition,roles],ensure_ascii=False,separators=(',',':'))+'\n';digest.update(line.encode())
            if writer:writer.write(line)
    finally:
        if writer:writer.close()
    groups,paired,ambiguous,missing=c.execute('''SELECT COUNT(*),COALESCE(SUM(CASE WHEN en=1 AND fr=1 THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN en>1 OR fr>1 THEN 1 ELSE 0 END),0),COALESCE(SUM(CASE WHEN en=0 OR fr=0 THEN 1 ELSE 0 END),0) FROM (SELECT d.instrument_id,n.citation,n.region,n.kind,SUM(d.language='eng') en,SUM(d.language='fra') fr FROM nodes n JOIN documents d ON d.doc_id=n.doc_id WHERE n.region IN ('body','schedule') AND n.status IN ('present','present_in_consolidation') AND n.citation IS NOT NULL AND n.citation<>'' AND n.citation NOT LIKE '%{%' GROUP BY d.instrument_id,n.citation,n.region,n.kind)''').fetchone();c.close()
    return {'schema':'lean-law.semantic-inventory.v2','snapshot_revision':'855cdfc65207a6906c414e09a77d7f93267c5356','records':total,'disposition':dict(counts),'by_language':{l:{s:v for (k,s),v in langs.items() if k==l} for l in sorted({k for k,s in langs})},'section_disposition':{l:{s:v for (k,s),v in sections.items() if k==l} for l in sorted({k for k,s in sections})},'roles_nonexclusive':dict(tags),'bilingual_citation_alignment':{'key_groups':groups,'unique_en_fr_pairs':paired,'ambiguous_key_groups':ambiguous,'one_language_absent_key_groups':missing,'note':'Ambiguous and absent counts can overlap. Exact structural alignment only, not equivalent meaning.'},'inventory_schema':['node_id','doc_id','language','kind','region','status','citation','parent_id','text_sha256','disposition','candidate_roles'],'inventory_uncompressed_sha256':digest.hexdigest(),'semantic_verified_by_this_pass':0,'limitations':['Lexical roles are not interpretations.','Present is a snapshot status, not enforceability.','No bilingual equivalence or historical commencement inferred.']}

def main():
    p=argparse.ArgumentParser();p.add_argument('database');p.add_argument('--inventory');p.add_argument('--report',required=True);a=p.parse_args();r=run(a.database,a.inventory);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
