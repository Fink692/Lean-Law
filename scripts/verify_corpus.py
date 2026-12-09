#!/usr/bin/env python3
"""Fail-closed compilation of every module in a pinned corpus-export manifest.

Dependency groups are compiled together and rebuildable object files discarded
once no further certificate needs them. Receipts retain source/object hashes and
actual compiler exit statuses. No native_decide or placeholder proofs are used.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from canadalaw.lean_export import sha256_file


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    temporary.replace(path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest',type=Path,default=ROOT/'lean/CanadaLaw/Generated/manifest.json')
    parser.add_argument('--jobs',type=int,default=4)
    parser.add_argument('--toolchain-bin',type=Path)
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--module-timeout',type=int,default=180)
    parser.add_argument('--limit-groups',type=int,help='For a smoke check only; receipt remains partial')
    args=parser.parse_args()
    manifest_path=args.manifest.resolve();manifest=json.loads(manifest_path.read_text())
    manifest_digest=sha256_file(manifest_path)
    # Resolve the delivered project, not an absolute path from its producer.
    lean_root=manifest_path.parents[2]
    out=lean_root/'verification';out.mkdir(exist_ok=True)
    receipt_path=out/'corpus-receipt.json'
    build_root=lean_root/'.lake/corpus-build';build_root.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    if args.toolchain_bin:
        env['PATH']=str(args.toolchain_bin.resolve())+os.pathsep+env.get('PATH','')
    lean=shutil.which('lean',path=env.get('PATH'))
    if not lean: raise RuntimeError('Lean not installed; install the pinned official 4.19.0 toolchain')
    version=subprocess.check_output([lean,'--version'],text=True,env=env).strip()
    if not version.startswith('Lean (version 4.19.0,'):
        raise RuntimeError('Wrong toolchain: '+version)
    env['LEAN_PATH']=str(build_root)
    schema=lean_root/manifest['schema_source']
    if sha256_file(schema)!=manifest['schema_sha256']:
        raise RuntimeError('Corpus schema changed after export')
    modules={entry['module']:entry for entry in manifest['modules']}
    if len(modules)!=len(manifest['modules']):raise RuntimeError('Duplicate module in manifest')
    expected=set(modules)
    planned=[name for group in manifest['groups'] for name in group['modules']]
    if len(planned)!=len(set(planned)) or set(planned)!=expected:
        raise RuntimeError('Group plan does not cover every module exactly once')
    for entry in modules.values():
        if sha256_file(lean_root/entry['source'])!=entry['source_sha256']:
            raise RuntimeError('Generated source changed after manifest: '+entry['source'])
    results={}
    if args.resume and receipt_path.exists():
        previous=json.loads(receipt_path.read_text())
        if previous.get('manifest_sha256')!=manifest_digest:
            raise RuntimeError('Cannot resume a different manifest')
        results={r['module']:r for r in previous.get('module_results',[]) if r['status']=='passed'}
    started=time.monotonic()
    receipt={'schema':'canada-law-corpus-verification/v1','status':'running',
             'started_at_utc':datetime.now(timezone.utc).isoformat(),'toolchain':version,
             'manifest_sha256':manifest_digest,'database_sha256':manifest['database_sha256'],
             'schema_source_sha256':manifest['schema_sha256'],'counts':manifest['counts'],
             'total_modules':len(modules),'checked_modules':len(results),'failed_modules':[],
             'module_results':list(results.values()),'formal_guarantees':manifest['formal_guarantees'],
             'semantic_translation_proved':False,'source_parser_proved':False}
    atomic_json(receipt_path,receipt)

    def compile_source(source:Path, module:str, expected_failure=False):
        object_path=build_root/Path(*module.split('.')).with_suffix('.olean')
        object_path.parent.mkdir(parents=True,exist_ok=True)
        t=time.monotonic()
        proc=subprocess.run([lean,'-o',str(object_path),str(source)],cwd=lean_root,env=env,
                            text=True,capture_output=True,timeout=args.module_timeout)
        log=proc.stdout+proc.stderr
        if expected_failure:
            if proc.returncode==0 or "tactic 'decide' proved that the proposition" not in log or log.count("error:") != 1:
                raise RuntimeError('Expected target-identity proof rejection did not occur:\n'+log)
            return {'exit_code':proc.returncode,'diagnostic':log}
        entry={'module':module,'status':'passed' if proc.returncode==0 else 'failed',
               'exit_code':proc.returncode,'elapsed_seconds':round(time.monotonic()-t,3),
               'source_sha256':sha256_file(source)}
        if proc.returncode==0:
            entry['olean_sha256']=sha256_file(object_path);entry['olean_bytes']=object_path.stat().st_size
        else:
            entry['compiler_output']=log
        if log:
            (out/(module.replace('.','_')+'.log')).write_text(log)
        return entry

    schema_result=compile_source(schema,'CanadaLaw.CorpusSchema')
    if schema_result['status']!='passed':
        receipt.update(status='failed',schema_result=schema_result);atomic_json(receipt_path,receipt)
        raise RuntimeError(schema_result.get('compiler_output','Schema failed'))
    receipt['schema_result']=schema_result
    audit=out/'CorpusAxiomAudit.lean'
    audit.write_text('import CanadaLaw.CorpusSchema\n#print axioms CanadaLaw.Corpus.SizedTree.all_sound\n#print axioms CanadaLaw.Corpus.linkedReferenceMatches_sound\n#print axioms CanadaLaw.Corpus.linked_reference_certificate_sound\n')
    proc=subprocess.run([lean,str(audit)],cwd=lean_root,env=env,text=True,capture_output=True,timeout=60)
    log=proc.stdout+proc.stderr;(out/'corpus-axioms.log').write_text(log)
    if proc.returncode!=0:raise RuntimeError('Axiom audit failed: '+log)
    axioms=sorted(set(a.strip() for group in re.findall(r'depends on axioms:\s*\[([^\]]*)\]',log) for a in group.split(',') if a.strip()))
    if set(axioms)-{'propext','Quot.sound','Classical.choice'} or 'sorryAx' in log or 'Lean.ofReduceBool' in log:
        raise RuntimeError('Unexpected axiom: '+log)
    receipt['axioms_found']=axioms
    negative=out/'CorpusNegativeTarget.lean'
    negative.write_text('''import CanadaLaw.CorpusSchema
open CanadaLaw.Corpus
def fixtureNode : Node := ⟨0,0,0,.section,.body,.present,"1","1","synthetic","synthetic","synthetic",1⟩
def fixtureReference : Reference := ⟨0,0,0,"synthetic","synthetic","resolved",1,1,"2","synthetic","synthetic","synthetic",1,"synthetic"⟩
def wrongIdentity : LinkedReference := ⟨fixtureReference,fixtureNode⟩
theorem incorrectlyClaimedMatch : linkedReferenceMatches 1 1 wrongIdentity = true := by decide
''')
    rejection=compile_source(negative,'CorpusNegativeTarget',expected_failure=True)
    (out/'corpus-negative-target.log').write_text(rejection['diagnostic'])
    receipt['wrong_target_identity_rejected']=True

    stop=threading.Event()
    def run_group(group):
        if all(name in results for name in group['modules']):return []
        completed=[]
        try:
            for name in group['modules']:
                if stop.is_set():break
                item=compile_source(lean_root/modules[name]['source'],name)
                item.update({k:modules[name][k] for k in ['kind','rows']})
                completed.append(item)
                if item['status']!='passed':stop.set();break
        except Exception as exc:
            stop.set();completed.append({'module':name,'status':'failed','error':str(exc)})
        finally:
            for name in group['modules']:
                path=build_root/Path(*name.split('.')).with_suffix('.olean')
                if path.exists():path.unlink()
        return completed

    groups=manifest['groups'][:args.limit_groups] if args.limit_groups else manifest['groups']
    last_update=0.0
    with ThreadPoolExecutor(max_workers=max(1,args.jobs)) as pool:
        futures={pool.submit(run_group,g):g for g in groups}
        for future in as_completed(futures):
            for item in future.result():results[item['module']]=item
            now=time.monotonic()
            if now-last_update>=15 or stop.is_set():
                passed=sum(r['status']=='passed' for r in results.values())
                receipt.update(checked_modules=passed,module_results=sorted(results.values(),key=lambda r:r['module']),
                               failed_modules=[r['module'] for r in results.values() if r['status']!='passed'],
                               elapsed_seconds=round(now-started,3))
                atomic_json(receipt_path,receipt)
                print(json.dumps({'stage':'compiling','passed':passed,'total':len(modules),'failed':len(receipt['failed_modules']),'seconds':receipt['elapsed_seconds']}),flush=True)
                last_update=now
    passed=sum(r['status']=='passed' for r in results.values())
    failed=[r['module'] for r in results.values() if r['status']!='passed']
    status='passed' if not failed and passed==len(modules) else ('failed' if failed else 'partial')
    receipt.update(status=status,checked_modules=passed,failed_modules=failed,
                   module_results=sorted(results.values(),key=lambda r:r['module']),
                   completed_at_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=round(time.monotonic()-started,3))
    receipt['verified_counts']={
      'nodes':sum(r.get('rows',0) for r in results.values() if r['status']=='passed' and r.get('kind')=='nodes'),
      'documents':sum(r.get('rows',0) for r in results.values() if r['status']=='passed' and r.get('kind')=='documents'),
      'references':sum(r.get('rows',0) for r in results.values() if r['status']=='passed' and r.get('kind') in ('references','target_certificates')),
      'certified_explicit_references':sum(modules[n].get('explicit',0) for n,r in results.items() if r['status']=='passed'),
      'certified_inferred_references':sum(modules[n].get('inferred',0) for n,r in results.items() if r['status']=='passed')}
    if status=='passed' and any(receipt['verified_counts'][k]!=manifest['counts'][k] for k in receipt['verified_counts']):
        receipt['status']='failed';receipt['coverage_error']='Verified row counts differ from export manifest';status='failed'
    atomic_json(receipt_path,receipt)
    print(json.dumps({'stage':'verification_complete','status':status,'checked_modules':passed,'total_modules':len(modules),'verified_counts':receipt['verified_counts'],'seconds':receipt['elapsed_seconds']}),flush=True)
    if status=='failed':sys.exit(1)

if __name__=='__main__':main()
