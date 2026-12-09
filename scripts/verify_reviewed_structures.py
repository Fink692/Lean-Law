#!/usr/bin/env python3
"""Prove reviewed duplicate designations against actual imported corpus constants.

This separate receipt is intentionally independent of the immutable bulk corpus
manifest. It proves structural collisions, not inconsistent legal obligations.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from canadalaw.lean_export import sha256_file


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=ROOT/'lean/CanadaLaw/Generated/manifest.json')
    parser.add_argument('--toolchain-bin',type=Path)
    args=parser.parse_args()
    manifest_path=args.manifest.resolve();manifest=json.loads(manifest_path.read_text())
    # Resolve the delivered project, not an absolute path from its producer.
    lean_root=manifest_path.parents[2]
    database=ROOT/'data'/Path(manifest['database']).name
    if sha256_file(database)!=manifest['database_sha256']:
        raise RuntimeError('Reviewed database differs from exported snapshot')
    corpus_receipt=json.loads((lean_root/'verification/corpus-receipt.json').read_text())
    if corpus_receipt.get('status')!='passed' or corpus_receipt.get('manifest_sha256')!=sha256_file(manifest_path):
        raise RuntimeError('Run the complete corpus verification before reviewed structural witnesses')
    env=os.environ.copy()
    if args.toolchain_bin:env['PATH']=str(args.toolchain_bin.resolve())+os.pathsep+env.get('PATH','')
    lean=shutil.which('lean',path=env.get('PATH'))
    if not lean:raise RuntimeError('Pinned Lean 4.19.0 is required')
    version=subprocess.check_output([lean,'--version'],env=env,text=True).strip()
    if not version.startswith('Lean (version 4.19.0,'):raise RuntimeError(version)
    build=lean_root/'.lake/reviewed-corpus-build';build.mkdir(parents=True,exist_ok=True)
    env['LEAN_PATH']=str(build)
    source_dir=lean_root/'reviewed';source_dir.mkdir(exist_ok=True)
    out=lean_root/'verification';receipt_path=out/'reviewed-designations-receipt.json'
    receipt={'schema':'canada-law-reviewed-structures/v1','status':'running','toolchain':version,
             'database_sha256':manifest['database_sha256'],'corpus_manifest_sha256':sha256_file(manifest_path),
             'schema_source_sha256':manifest['schema_sha256'],'duplicate_record_witnesses':0,'proof_count':0,'named_declarations':[],'source_sha256':{},
             'claims':'Distinct imported nodes share document, nonzero parent, kind, raw label and canonical citation, with distinct imported text. No legal contradiction is asserted.',
             'proofs':[],'dependency_compilations':[]}
    receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')

    def compile_file(path:Path,module:str):
        output=build/Path(*module.split('.')).with_suffix('.olean');output.parent.mkdir(parents=True,exist_ok=True)
        start=time.monotonic();proc=subprocess.run([lean,'-o',str(output),str(path)],env=env,cwd=lean_root,text=True,capture_output=True,timeout=180)
        item={'module':module,'source':str(path.relative_to(lean_root)),'source_sha256':sha256_file(path),
              'status':'passed' if proc.returncode==0 else 'failed','exit_code':proc.returncode,'seconds':round(time.monotonic()-start,3)}
        if proc.returncode:
            item['compiler_output']=proc.stdout+proc.stderr
            receipt['status']='failed';receipt['failure']=item
            receipt_path.write_text(json.dumps(receipt,indent=2)+'\n')
            raise RuntimeError(item['compiler_output'])
        item['olean_sha256']=sha256_file(output)
        return item

    schema=lean_root/manifest['schema_source']
    if sha256_file(schema)!=manifest['schema_sha256']:raise RuntimeError('Schema changed')
    receipt['dependency_compilations'].append(compile_file(schema,'CanadaLaw.CorpusSchema'))
    con=sqlite3.connect(database.as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    candidates=con.execute("SELECT * FROM findings WHERE kind='duplicate_sibling_designation' ORDER BY finding_id").fetchall()
    modules={m['module']:m for m in manifest['modules']}
    compiled=set();proof_names=[]
    for row in candidates:
        details=json.loads(row['details_json']);review=details.get('source_review',{})
        if review.get('status')!='SOURCE_CONFIRMED':continue
        ids=details['node_ids']
        if len(ids)!=2:raise ValueError('This witness template requires exactly two nodes')
        a,b=ids
        metadata=[]
        for ident in ids:
            node=con.execute('''SELECT n.*,d.source_url,d.source_path,d.source_sha256,d.title
                FROM nodes n JOIN documents d USING(doc_id) WHERE node_id=?''',(ident,)).fetchone()
            if node is None:raise ValueError('Missing reviewed node')
            metadata.append({k:node[k] for k in ['node_id','doc_id','parent_id','kind','label','citation','text_sha256','source_xpath','source_line','source_url','source_path','source_sha256','title']})
        if a==b or metadata[0]['parent_id'] is None:raise ValueError('Not a distinct sibling pair')
        imports=[]
        for shard in sorted({ident//manifest['node_shard_size'] for ident in ids}):
            module=f'CanadaLaw.Generated.Nodes{shard:05d}';entry=modules[module]
            source=lean_root/entry['source']
            if sha256_file(source)!=entry['source_sha256']:raise RuntimeError('Generated dependency changed')
            if module not in compiled:
                receipt['dependency_compilations'].append(compile_file(source,module));compiled.add(module)
            imports.append(module)
        suffix=re.sub('[^a-zA-Z0-9_]','_',row['finding_id'])
        name='duplicate_'+suffix;proof_names.append('CanadaLaw.Corpus.Reviewed.'+name)
        n1=f'node{a:07d}';n2=f'node{b:07d}'
        code='\n'.join('import '+module for module in imports)+'\nopen CanadaLaw.Corpus.Generated\nnamespace CanadaLaw.Corpus.Reviewed\n'
        code+='-- '+review['id']+': structural source witness, not a legal contradiction.\n'
        code+=f'''theorem {name} :
    {n1}.id ≠ {n2}.id ∧
    {n1}.documentIndex = {n2}.documentIndex ∧
    {n1}.parentPlusOne = {n2}.parentPlusOne ∧
    {n1}.parentPlusOne ≠ 0 ∧
    {n1}.kind = {n2}.kind ∧
    {n1}.label = {n2}.label ∧
    {n1}.citation = {n2}.citation ∧
    {n1}.text ≠ {n2}.text := by decide
end CanadaLaw.Corpus.Reviewed
'''
        source=source_dir/(suffix+'.lean');source.write_text(code)
        item=compile_file(source,'reviewed.'+suffix)
        item.update(finding_id=row['finding_id'],source_review_id=review['id'],node_ids=ids,nodes=metadata,theorem=proof_names[-1])
        receipt['proofs'].append(item);receipt['duplicate_record_witnesses']+=1
        receipt['proof_count']+=1;receipt['named_declarations'].append(item['theorem'])
        receipt['source_sha256'][item['source']]=item['source_sha256']
        receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    if not receipt['proofs']:raise RuntimeError('No source-confirmed duplicate findings')
    audit=out/'ReviewedStructuresAxioms.lean'
    audit.write_text('\n'.join('import '+item['module'] for item in receipt['proofs'])+'\n'+''.join('#print axioms '+name+'\n' for name in proof_names))
    p=subprocess.run([lean,str(audit)],env=env,cwd=lean_root,text=True,capture_output=True,timeout=60)
    log=p.stdout+p.stderr;(out/'reviewed-structures-axioms.log').write_text(log)
    axioms=sorted(set(x.strip() for s in re.findall(r'depends on axioms:\s*\[([^\]]*)\]',log) for x in s.split(',') if x.strip()))
    if p.returncode or set(axioms)-{'propext','Quot.sound','Classical.choice'} or 'sorryAx' in log or 'Lean.ofReduceBool' in log:
        raise RuntimeError('Reviewed witness axiom audit failed: '+log)
    receipt.update(status='passed',axioms_found=axioms,completed_at_utc=datetime.now(timezone.utc).isoformat())
    receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'passed','duplicate_record_witnesses':receipt['duplicate_record_witnesses'],'axioms_found':axioms}))

if __name__=='__main__':main()
