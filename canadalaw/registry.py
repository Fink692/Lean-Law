"""Run normalized whole-section bill operations against the full corpus graph.

This explicit projection tracks incoming citations at the containing-section
level. It cannot establish that a changed subsection, definition, or phrase keeps
the same meaning. Only uniquely resolved, present targets are projected; the
full audit retains every other reference and reports the omissions here.
"""
from __future__ import annotations
import argparse,collections,json,sqlite3
from pathlib import Path
from .bills import lint_amendment
from .corpus import canonical_citation


def project_registry(database:Path):
    conn=sqlite3.connect(f"file:{Path(database).resolve()}?mode=ro",uri=True)
    conn.row_factory=sqlite3.Row
    documents={r['doc_id']:{'id':r['doc_id'],'title':r['title'],'sections':['$document'],'texts':{}}
        for r in conn.execute('SELECT doc_id,title FROM documents ORDER BY doc_id')}
    section_nodes={}
    duplicate_sections=[]
    for r in conn.execute("SELECT node_id,doc_id,citation,own_text FROM nodes WHERE kind='Section' AND region='body' ORDER BY node_id"):
        doc=documents[r['doc_id']]
        label=r['citation']
        if not label:continue
        if label in doc['sections']:
            duplicate_sections.append({'document':r['doc_id'],'section':label})
            continue
        doc['sections'].append(label)
        section_nodes[(r['doc_id'],label)]=r['node_id']
        # Exact phrase replacement requires an explicit complete section text.
        # A leaf section's own text is complete; parent-only fragments are not.
        if r['own_text']:
            child=conn.execute('SELECT 1 FROM nodes WHERE parent_id=? LIMIT 1',(r['node_id'],)).fetchone()
            if child is None:doc['texts'][label]=r['own_text']
    for duplicate in duplicate_sections:
        doc=documents[duplicate['document']]
        if duplicate['section'] in doc['sections']:doc['sections'].remove(duplicate['section'])
        doc['texts'].pop(duplicate['section'],None)
    refs=[];omitted=collections.Counter()
    query="""SELECT r.*,s.region AS source_region,s.section_label AS enclosing_source,
      t.kind AS target_node_kind,t.region AS target_region,t.section_label AS enclosing_target,
      d.source_url FROM refs r JOIN nodes s ON s.node_id=r.source_node
      LEFT JOIN nodes t ON t.node_id=r.target_node JOIN documents d ON d.doc_id=r.source_document ORDER BY r.ref_id"""
    for r in conn.execute(query):
        if r['resolution']!='resolved':
            omitted['reference_not_uniquely_resolved_to_present_target']+=1;continue
        if r['source_region'] not in {'body','enacting_order'}:
            omitted['source_outside_main_body_or_enacting_order']+=1;continue
        source=canonical_citation(r['enclosing_source']) or '$document'
        if r['target_node_kind']=='Document':target='$document'
        elif r['target_region']=='body':target=canonical_citation(r['enclosing_target'])
        else:omitted['target_outside_main_body']+=1;continue
        if source not in documents[r['source_document']]['sections'] or target not in documents[r['target_document']]['sections']:
            omitted['unsupported_containing_section']+=1;continue
        url=r['source_url'].rsplit('/',1)[0]+f"/section-{source}.html" if source!='$document' else r['source_url']
        refs.append({'id':f"corpus-ref-{r['ref_id']}",'source_document':r['source_document'],
            'source_section':source,'target_document':r['target_document'],'target_section':target,
            'quote':r['context_text'],'source_url':url,'exact_original_target':r['target_label'],
            'extraction':r['extraction'],'source_xpath':r['source_xpath']})
    metadata=dict(conn.execute('SELECT key,value FROM metadata'));conn.close()
    coverage={'source_revision':metadata['corpus_revision'],'documents':len(documents),
        'section_identifiers':sum(len(d['sections'])-1 for d in documents.values()),
        'document_sentinels':len(documents),'included_reference_records':len(refs),
        'omitted_reference_records':dict(omitted),'duplicate_section_identifiers':duplicate_sections,
        'granularity':'containing section, with explicit $document sentinels for instrument-level links',
        'limitations':['Does not lint paragraph/subsection removals inside a surviving section.',
          'Only uniquely resolved present-target references from supported contexts are projected.',
          'An incoming citation can retain a valid section number while its legal meaning changes.',
          'No arbitrary bill-prose parsing, historical baseline replay or legal validity conclusion.']}
    return {'documents':list(documents.values()),'references':refs,'projection_coverage':coverage}


def lint_corpus_proposal(database:Path,proposal:dict):
    base=project_registry(database)
    report=lint_amendment(base,proposal)
    report['corpus_projection']=base['projection_coverage']
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database',type=Path,default=Path('data/canada-final.sqlite'))
    p.add_argument('--proposal',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    report=lint_corpus_proposal(args.database,json.loads(args.proposal.read_text()))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':report.get('status'),'counts':report.get('counts'),'corpus_projection':report['corpus_projection']},ensure_ascii=False,indent=2))
    return 2 if report.get('status')!='ok' else 1 if report.get('counts',{}).get('introduced',0) else 0


if __name__=='__main__':raise SystemExit(main())
