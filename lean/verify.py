#!/usr/bin/env python3
"""Compile proofs, audit assumptions and retain reproducible verification receipts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
NAMESPACES = {
    'Logic.lean': 'CanadaLaw',
    'Intervals.lean': 'CanadaLaw',
    'Structures.lean': 'CanadaLaw',
    'Examples.lean': 'CanadaLaw.Synthetic',
    'Constitution.lean': 'CanadaLaw.Constitution',
    'JsonModel.lean': 'CanadaLaw',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--toolchain-bin', type=Path)
    args = parser.parse_args()
    env = os.environ.copy()
    if args.toolchain_bin:
        env['PATH'] = str(args.toolchain_bin.resolve()) + os.pathsep + env.get('PATH', '')
    out = ROOT / 'verification'
    out.mkdir(exist_ok=True)
    commands = []

    def run(command, filename, expected_failure=False):
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, capture_output=True, timeout=180)
        log = result.stdout + result.stderr
        (out / filename).write_text(log, encoding='utf-8')
        commands.append({'command': command, 'exit_code': result.returncode, 'log': 'verification/' + filename})
        if expected_failure:
            if result.returncode == 0 or "tactic 'decide'" not in log:
                raise RuntimeError('Expected proposition-specific proof rejection: ' + ' '.join(command) + '\n' + log)
        elif result.returncode != 0:
            raise RuntimeError('Command failed: ' + ' '.join(command) + '\n' + log)
        return result.stdout

    version = run(['lean', '--version'], 'lean-version.txt').strip()
    if not version.startswith('Lean (version 4.19.0,'):
        raise RuntimeError('Expected pinned Lean 4.19.0, got: ' + version)
    run(['lake', 'build'], 'build.log')
    demo = json.loads(run([str(ROOT / '.lake/build/bin/canada-law-check')], 'demo-results.json'))
    if not all(demo['synthetic'][k] for k in ['conflict_found', 'exception_respected', 'priority_respected', 'disjoint_contexts_consistent']):
        raise RuntimeError('A synthetic regression check failed')
    model = demo['selected_constitution_model']
    if not all(model[k] for k in ['ordinary_seven_year_term_flagged', 'exact_one_third_opposition_exception_preserved', 'more_than_one_third_opposition_blocks_exception', 'no_parliamentary_enactment_blocks_exception']):
        raise RuntimeError('A selected section-4 model check failed')

    executable = str(ROOT / '.lake/build/bin/canada-law-check')
    model_conflict = json.loads(run([executable, 'examples/synthetic-conflict-model.json'], 'json-model-conflict.json'))
    model_exception = json.loads(run([executable, 'examples/synthetic-exception-model.json'], 'json-model-exception.json'))
    if model_conflict['has_conflict'] is not True or len(model_conflict['witnesses']) != 1:
        raise RuntimeError('JSON input failed to preserve the expected synthetic conflict')
    if model_conflict['witnesses'][0]['world'] != [True, False]:
        raise RuntimeError('JSON input produced the wrong synthetic witness world')
    if model_exception['has_conflict'] is not False or model_exception['witnesses']:
        raise RuntimeError('JSON input failed to preserve the explicit exception')
    unsat_model = json.loads(run([executable, 'examples/synthetic-unsatisfiable-assumptions.json'], 'json-model-unsatisfiable.json'))
    if unsat_model['admitted_world_count'] != 0 or unsat_model['assumptions_satisfiable'] is not False or unsat_model['status'] != 'inconsistent_assumptions':
        raise RuntimeError('Unsatisfiable assumptions were not explicitly distinguished')
    invalid = subprocess.run([executable, 'negative/out-of-range-model.json'], cwd=ROOT, env=env, text=True, capture_output=True, timeout=30)
    (out / 'json-model-invalid.log').write_text(invalid.stdout + invalid.stderr, encoding='utf-8')
    if invalid.returncode == 0 or 'Atom index 99 is outside' not in invalid.stderr:
        raise RuntimeError('JSON adapter did not reject an out-of-range atom')
    commands.append({'command': [executable, 'negative/out-of-range-model.json'], 'exit_code': invalid.returncode, 'log': 'verification/json-model-invalid.log'})

    theorem_names = []
    source_hashes = {}
    for filename, ns in NAMESPACES.items():
        path = ROOT / 'CanadaLaw' / filename
        code = path.read_text(encoding='utf-8')
        theorem_names += [ns + '.' + name for name in re.findall(r'^theorem\s+([A-Za-z0-9_]+)', code, re.M)]
        source_hashes[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    for filename in ['CanadaLaw.lean', 'Main.lean', 'lean-toolchain', 'lakefile.toml', 'verify.py']:
        path = ROOT / filename
        source_hashes[filename] = hashlib.sha256(path.read_bytes()).hexdigest()
    audit = 'import CanadaLaw\n\n' + ''.join('#print axioms ' + name + '\n' for name in theorem_names)
    (ROOT / 'Audit.lean').write_text(audit, encoding='utf-8')
    audit_log = run(['lake', 'env', 'lean', 'Audit.lean'], 'axioms.log')
    audited_axioms = sorted(set(a.strip() for group in re.findall(r'depends on axioms:\s*\[([^\]]*)\]', audit_log) for a in group.split(',') if a.strip()))
    allowed_axioms = {'propext', 'Classical.choice', 'Quot.sound'}
    if set(audited_axioms) - allowed_axioms:
        raise RuntimeError('Unexpected axiom: ' + repr(audited_axioms))
    if 'sorryAx' in audit_log or 'Lean.ofReduceBool' in audit_log:
        raise RuntimeError('Untrusted placeholder or native-decision axiom')
    for fixture in ['FalseConsistency.lean', 'OutOfBoundsReference.lean']:
        run(['lake', 'env', 'lean', 'negative/' + fixture], 'negative-' + fixture + '.log', expected_failure=True)

    receipt = {
        'verified_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'passed',
        'toolchain': version,
        'dependency_policy': 'Lean 4.19.0 standard distribution only; no external packages',
        'named_theorems_and_regressions': len(theorem_names),
        'theorems': theorem_names,
        'axioms_found': audited_axioms,
        'axiom_policy': 'Standard Lean logical axioms only; no sorryAx, custom axioms, or native_decide assumptions',
        'negative_proof_checks_rejected': 2,
        'json_parser_invalid_index_rejected': True,
        'json_roundtrip_cases_checked': 3,
        'semantic_scope': 'Finite explicit obligation/prohibition models, integer interval constraints and one manually selected section-4 model',
        'full_canadian_law_semantics_formalized': False,
        'source_sha256': source_hashes,
        'commands': commands,
    }
    (out / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': receipt['status'], 'named_theorems_and_regressions': len(theorem_names), 'axioms_found': audited_axioms, 'negative_proof_checks_rejected': 2}, indent=2))


if __name__ == '__main__':
    main()
