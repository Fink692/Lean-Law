#!/usr/bin/env python3
"""Bind selected inputs to frozen source data, then compile with the Lean kernel.

The source extraction/selection and manual legal interpretation remain outside
the kernel; the receipt is explicit about that boundary. No v1 file is written.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SELECTED_IDS=[216677,216678,216679,216680,216681,216682,216683,216694,
  236837,236839,236841,236842,236858,236860,236861,
  1025638,1025639,1025640,1025641,1025642,1025643,1025644,1025653,
  1045425,1045427,1045429,1045430,1045446,1045448,1045449]

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        while b:=f.read(1024*1024):h.update(b)
    return h.hexdigest()

def literal(s):
    return json.dumps(s,ensure_ascii=False)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--lean',default='/tmp/canada-law-lean-toolchain/lean-4.19.0-linux/bin/lean')
    ap.add_argument('--db',type=Path,default=ROOT/'data/canada-final.sqlite')
    args=ap.parse_args();started=time.monotonic()
    receipt_path=HERE/'verification_receipt.json'
    if receipt_path.exists():receipt_path.unlink()
    manifest=json.loads((ROOT/'lean/CanadaLaw/Generated/manifest.json').read_text())
    database_sha=sha(args.db)
    if database_sha!=manifest['database_sha256']:raise RuntimeError('Frozen database hash mismatch')
    c=sqlite3.connect(f'file:{args.db}?mode=ro',uri=True);c.row_factory=sqlite3.Row
    nodes=[];documents={}
    for node_id in SELECTED_IDS:
        r=dict(c.execute('SELECT * FROM nodes WHERE node_id=?',(node_id,)).fetchone())
        if hashlib.sha256(r['own_text'].encode()).hexdigest()!=r['text_sha256']:raise RuntimeError('Node text hash mismatch')
        nodes.append(r)
        if r['doc_id'] not in documents:
            d=dict(c.execute('SELECT * FROM documents WHERE doc_id=?',(r['doc_id'],)).fetchone())
            source=ROOT/'data/source/justice'/d['source_path']
            if sha(source)!=d['source_sha256']:raise RuntimeError('XML file hash mismatch')
            documents[r['doc_id']]=d
    c.close()
    binding={'schema':'canada-law-tax112-selected-sources/v1','database_sha256':database_sha,
      'documents':documents,'nodes':nodes,
      'trust_boundary':'Python verifies selected normalized own_text hashes and original XML identity; Lean does not prove parsing fidelity, source authenticity, or completeness of legal interpretation.'}
    (HERE/'source_binding.json').write_text(json.dumps(binding,ensure_ascii=False,indent=2)+'\n')
    lean_dir=HERE/'lean';lean_dir.mkdir(exist_ok=True)
    out=['-- Generated exclusively from the frozen read-only SQLite snapshot.',
      'namespace Tax112Sources',
      'structure RawNode where\n  nodeId : Nat\n  documentId : String\n  citation : String\n  ownText : String\n  textSha256 : String',
      f'def databaseSha256 : String := {literal(database_sha)}']
    for r in nodes:
        fields=[str(r['node_id'])]+[literal(r[k]) for k in ['doc_id','citation','own_text','text_sha256']]
        out.append(f'def node{r["node_id"]} : RawNode := ⟨'+', '.join(fields)+'⟩')
    out.append('end Tax112Sources')
    (lean_dir/'Tax112Sources.lean').write_text('\n\n'.join(out)+'\n')
    model=lean_dir/'Tax112Model.lean'
    for file in [lean_dir/'Tax112Sources.lean',model]:
        # Not a proof by itself, but avoid explicitly disallowed trust shortcuts.
        code=re.sub(r'/\-.*?\-/','',file.read_text(),flags=re.S)
        code=re.sub(r'--[^\n]*','',code)
        if re.search(r'\b(?:sorry|admit|axiom|native_decide|implemented_by)\b',code):
            raise RuntimeError('Disallowed proof shortcut')
    printed=re.findall(r'^#print axioms (\S+)',model.read_text(),re.M)
    declared=re.findall(r'^theorem (\w+)',model.read_text(),re.M)
    if len(printed)!=len(declared):raise RuntimeError('Every named theorem needs an axiom audit')
    env=dict(os.environ);env['LEAN_PATH']=str(lean_dir)
    logs=[];modules=[]
    for name in ['Tax112Sources','Tax112Model']:
        command=[args.lean,'-o',str(lean_dir/(name+'.olean')),str(lean_dir/(name+'.lean'))]
        proc=subprocess.run(command,cwd=lean_dir,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=180)
        logs.append(proc.stdout);modules.append({'module':name,'exit_code':proc.returncode,'source_sha256':sha(lean_dir/(name+'.lean'))})
        if proc.returncode:
            (HERE/'compiler.log').write_text('\n'.join(logs));raise RuntimeError(f'Lean rejected {name}: {proc.stdout}')
    log='\n'.join(logs);(HERE/'compiler.log').write_text(log)
    axiom_lines=[line for line in log.splitlines() if 'depends on axioms:' in line or 'does not depend on any axioms' in line]
    if len(axiom_lines)!=len(printed):raise RuntimeError('Missing axiom audit outputs')
    names=set()
    for line in axiom_lines:
        if 'depends on axioms:' in line:
            names.update(x.strip() for x in line.split('[',1)[1].split(']',1)[0].split(',') if x.strip())
    if names-{'propext','Quot.sound','Classical.choice'}:raise RuntimeError(f'Unexpected axioms: {names}')
    downloads=json.loads((HERE/'evidence/downloads.json').read_text())
    for row in downloads:
        if sha(ROOT/row['file'])!=row['sha256']:raise RuntimeError('Evidence file changed')
    receipt={'schema':'canada-law-tax112-model-verification/v1','status':'passed',
      'verified_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
      'lean_version':subprocess.check_output([args.lean,'--version'],text=True).strip(),
      'proof_count':len(printed),'named_declarations':printed,'axioms_found':sorted(names),
      'module_count':len(modules),'modules':modules,'selected_node_count':len(nodes),
      'database_sha256':database_sha,'corpus_manifest_sha256':sha(ROOT/'lean/CanadaLaw/Generated/manifest.json'),
      'source_binding_sha256':sha(HERE/'source_binding.json'),
      'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in [lean_dir/'Tax112Sources.lean',model,HERE/'verify_models.py']},
      'official_evidence_sha256':{row['file']:row['sha256'] for row in downloads},
      'compiler_log_sha256':sha(HERE/'compiler.log'),'elapsed_seconds':round(time.monotonic()-started,3),
      'classification':'source_confirmed_enacted_bilingual_cross_reference_discrepancy_with_conditional_literal_model',
      'case_sha256':sha(HERE/'case.json'),'review_sha256':sha(HERE/'REVIEW.md'),
      'source_defect_confirmed':True,'legal_tax_liability_determined':False,
      'limitations':['The 15 declarations concern a manually selected model, not the entire Income Tax Act.',
        'The two language versions have equal legal authority and must be interpreted together.',
        'The option witness is constructed; no actual taxpayer, tax saving or available loophole is asserted.',
        'The 112(2.5) comparison and absence of a 112(2.9) avoidance-purpose finding are explicit assumptions.',
        'No opinion is given on general anti-avoidance, other deduction limitations, or judicial resolution.',
        'The earliest enacted occurrence verified here is 1991; first-ever introduction is not established.']}
    receipt_path.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':'passed','proof_count':len(printed),'axioms_found':sorted(names),'receipt':str(receipt_path),'seconds':receipt['elapsed_seconds']}))

if __name__=='__main__':main()
