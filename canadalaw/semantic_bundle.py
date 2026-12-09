"""JSON exchange for bounded semantic drafts, with explicit evidence validation.
Loading a model is not certification. A digest match checks identity of text, not
whether the formula faithfully represents it. Do not run unreviewed machine
proposals as law without adjudicating their assumptions and interpretations.
"""
from dataclasses import asdict
from datetime import date
import argparse,json,sqlite3,hashlib
from pathlib import Path
from .semantic_v2 import *
from .semantic_cases import case_models

SCHEMA='lean-law.grounded-semantic-draft.v2'

def atom_to_json(a):return {'sort':a.sort.value,'subject':a.subject,'predicate':a.predicate,'object':a.object,'time':a.time}
def atom_from_json(a):return Atom(Sort(a['sort']),a['subject'],a['predicate'],a.get('object',''),a.get('time',''))
def formula_to_json(f):
    return {'op':f.op,'atom':atom_to_json(f.args[0])} if f.op=='atom' else {'op':f.op,'args':[formula_to_json(x) for x in f.args]}
def formula_from_json(f):
    if f['op']=='atom':return prop(atom_from_json(f['atom']))
    return Formula(f['op'],tuple(formula_from_json(x) for x in f.get('args',[])))

def to_json(m):
    return {'schema':SCHEMA,'review_status':'bounded_draft_unreviewed','at':m.at.isoformat(),'scope_note':m.scope_note,
            'assumptions':[formula_to_json(x) for x in m.assumptions],
            'rules':[{'id':r.id,'effect':r.effect.value,'outcome':atom_to_json(r.outcome),'sources':[asdict(s) for s in r.sources],
                      'when':formula_to_json(r.when),'scope':formula_to_json(r.scope),'exception':formula_to_json(r.exception),
                      'start':r.start.isoformat() if r.start else None,'end':r.end.isoformat() if r.end else None,
                      'defeats':list(r.defeats),'notes':r.notes} for r in m.rules]}

def from_json(d):
    if d['schema']!=SCHEMA or d['review_status']!='bounded_draft_unreviewed':raise ValueError('unsupported schema or review status')
    def day(s):return date.fromisoformat(s) if s else None
    rules=[]
    for r in d['rules']:
        rules.append(Rule(r['id'],Effect(r['effect']),atom_from_json(r['outcome']),tuple(Source(**s) for s in r['sources']),formula_from_json(r['when']),formula_from_json(r['scope']),formula_from_json(r['exception']),day(r.get('start')),day(r.get('end')),tuple(r.get('defeats',[])),r.get('notes','')))
    if not d['scope_note'].strip():raise ValueError('explicit scope note required')
    return Model(tuple(rules),day(d['at']),tuple(formula_from_json(f) for f in d['assumptions']),d['scope_note'])

def validate_sources(models,db):
    """Reject stale, ambiguous or changed node identifiers, including source bytes."""
    c=sqlite3.connect(f'file:{Path(db).resolve()}?mode=ro',uri=True);seen=set()
    try:
        for m in models:
            for r in m.rules:
                for s in r.sources:
                    if s in seen:continue
                    row=c.execute('SELECT n.doc_id,n.citation,d.language,n.text_sha256,n.own_text,n.region,n.status FROM nodes n JOIN documents d ON n.doc_id=d.doc_id WHERE n.node_id=?',(s.node_id,)).fetchone()
                    if row is None or row[:4]!=(s.document,s.citation,s.language,s.text_sha256) or hashlib.sha256(row[4].encode()).hexdigest()!=s.text_sha256 or row[5]!='body' or row[6]!='present':raise ValueError(f'source mismatch {s.document} {s.citation}')
                    seen.add(s)
    finally:c.close()
    return len(seen)

def build(registry):
    tests,_=case_models(registry);models=[];keys=[];cases=[]
    for name,m,p,extra,expected in tests:
        key=json.dumps(to_json(m),sort_keys=True)
        if key not in keys:keys.append(key);models.append(to_json(m))
        cases.append({'name':name,'model_index':keys.index(key),'query':formula_to_json(p),'assumptions':[formula_to_json(f) for f in extra],'expected':expected})
    return {'schema':'lean-law.semantic-model-bundle.v2','models':models,'cases':cases,'note':'Draft bounded interpretations; source hashes establish identity only.'}

def replay(bundle,db=None):
    if bundle['schema']!='lean-law.semantic-model-bundle.v2':raise ValueError('unsupported bundle')
    models=[from_json(d) for d in bundle['models']];sources=validate_sources(models,db) if db else None
    out=[]
    for c in bundle['cases']:
        observed=query(models[c['model_index']],formula_from_json(c['query']),tuple(formula_from_json(x) for x in c['assumptions']))
        out.append({'name':c['name'],'expected':c['expected'],'observed':observed,'pass':observed==c['expected']})
    return {'models':len(models),'cases':len(out),'passed':sum(x['pass'] for x in out),'source_units_validated':sources,'results':out}

def main():
    p=argparse.ArgumentParser();p.add_argument('--bundle',required=True);p.add_argument('--sources');p.add_argument('--database');p.add_argument('--report',required=True);a=p.parse_args()
    if a.sources:Path(a.bundle).write_text(json.dumps(build(json.loads(Path(a.sources).read_text())),indent=2)+'\n')
    r=replay(json.loads(Path(a.bundle).read_text()),a.database);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(f"{r['passed']}/{r['cases']} JSON case checks; {r['models']} models; {r['source_units_validated']} source units validated")
    if r['passed']!=r['cases']:raise SystemExit(1)
if __name__=='__main__':main()
