"""Export every imported record as typed Lean data and certify resolved targets.

The XML/HTML -> SQLite translation and SHA-256 recomputation remain outside
Lean. This exporter does not turn natural-language text into legal propositions.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import time

KINDS = {k: k[0].lower()+k[1:] for k in (
    'Clause','Continuation','Definition','Document','FormulaDefinition','Heading','Item','ListItem',
    'Paragraph','Preamble','Provision','Schedule','Section','Subclause','Subparagraph','Subsection',
    'Subsubclause','Table','TableRow')}
REGIONS = dict(body='body', document='document', editorial='editorial', enacting_order='enactingOrder',
    not_in_force_material='notInForceMaterial', quoted_amendment='quotedAmendment',
    related_provision='relatedProvision', schedule='schedule')
STATUSES = dict(constitutional_consolidation='constitutionalConsolidation', not_in_force='notInForce',
    present='present', present_in_consolidation='presentInConsolidation', repealed='repealed')
CERTIFIED_STATUSES = ('resolved', 'inferred_resolved')
HEADER = 'set_option maxRecDepth 1000000\nset_option maxHeartbeats 0\nnamespace CanadaLaw.Corpus.Generated\n'
FOOTER = '\nend CanadaLaw.Corpus.Generated\n'


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def quote(value: str | None) -> str:
    value = value or ''
    # XML forbids the other C0 controls; reject rather than silently change bytes.
    if any(ord(ch) < 32 and ch not in '\n\r\t' for ch in value):
        raise ValueError('Unsupported control character in a source string')
    return json.dumps(value, ensure_ascii=False)


def tree(values: list[str]) -> str:
    if not values:
        return '.empty'
    if len(values) == 1:
        return '(.leaf ' + values[0] + ')'
    mid = len(values) // 2
    return ('(.branch (leftSize := ' + str(mid) + ') (rightSize := ' + str(len(values)-mid) + ') '
            + tree(values[:mid]) + '\n' + tree(values[mid:]) + ')')


def export_corpus(db: Path, out: Path, shard_size: int = 1000, ref_shard_size: int = 128) -> dict:
    if shard_size < 1 or ref_shard_size < 1:
        raise ValueError('Shard sizes must be positive')
    started = time.monotonic()
    db, out = db.resolve(), out.resolve()
    lean_root = out.parents[1]
    schema_path = lean_root / 'CanadaLaw' / 'CorpusSchema.lean'
    if not schema_path.exists():
        raise FileNotFoundError(schema_path)
    out.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute('BEGIN')
    db_digest = sha256_file(db)
    documents = conn.execute('SELECT * FROM documents ORDER BY doc_id').fetchall()
    document_indices = {r['doc_id']: i for i, r in enumerate(documents)}
    node_count = conn.execute('SELECT COUNT(*) FROM nodes').fetchone()[0]
    reference_count = conn.execute('SELECT COUNT(*) FROM refs').fetchone()[0]
    metadata = dict(conn.execute('SELECT key,value FROM metadata'))
    counts = {'documents': len(documents), 'nodes': node_count, 'references': reference_count,
              'certified_explicit_references': 0, 'certified_inferred_references': 0,
              'noncertified_references': 0, 'sections': conn.execute("SELECT COUNT(*) FROM nodes WHERE kind='Section'").fetchone()[0]}
    modules, groups = [], []
    node_groups = {}
    resolution_counts = Counter()
    source_row_digest = hashlib.sha256()
    text_chars = 0
    ref_seen = set()

    def record_rows(kind: str, values):
        for value in values:
            source_row_digest.update((kind + '\t' + json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n').encode())

    def write_module(stem: str, kind: str, body: str, rows: int, group: dict, imports=(), extra=None):
        path = out / (stem + '.lean')
        code = '\n'.join('import ' + module for module in ('CanadaLaw.CorpusSchema',) + tuple(imports))
        code += '\n' + HEADER + body + FOOTER
        path.write_text(code, encoding='utf-8')
        entry = {'module': 'CanadaLaw.Generated.' + stem, 'kind': kind, 'rows': rows,
                 'source': str(path.relative_to(lean_root)), 'source_sha256': sha256_file(path),
                 'source_bytes': path.stat().st_size, 'dependencies': list(imports)}
        if extra:
            entry.update(extra)
        modules.append(entry)
        group['modules'].append(entry['module'])
        return entry

    def array_body(name: str, row_type: str, values: list[str]) -> str:
        return ('def ' + name + ' : Array ' + row_type + ' := #[\n' + ',\n'.join(values)
                + '\n]\ntheorem ' + name + '_count : ' + name + '.size = ' + str(len(values)) + ' := by decide\n')

    for first in range(0, len(documents), shard_size):
        batch = documents[first:first+shard_size]
        values, raw = [], []
        for r in batch:
            fields = [r[k] or '' for k in ['doc_id','language','kind','title','source_path','source_url','source_sha256','current_date','last_amended']]
            values.append('⟨' + ','.join(quote(x) for x in fields) + '⟩')
            raw.append(fields)
        record_rows('document', raw)
        stem = f'Documents{first//shard_size:05d}'
        group = {'id': stem, 'modules': []}; groups.append(group)
        write_module(stem, 'documents', array_body('documents'+f'{first//shard_size:05d}', 'Document', values), len(batch), group,
                     extra={'first_document_index': first})

    cursor = conn.execute('''SELECT node_id,doc_id,parent_id,kind,region,status,label,citation,own_text,
                            text_sha256,source_xpath,source_line FROM nodes ORDER BY node_id''')
    next_id = 0
    while batch := cursor.fetchmany(shard_size):
        first = next_id; values, raw, definitions = [], [], []
        for r in batch:
            if r['node_id'] != next_id:
                raise ValueError(f'Node IDs are not contiguous at {next_id}')
            if r['parent_id'] is not None and not 0 <= r['parent_id'] < r['node_id']:
                raise ValueError(f'Invalid or nonpreceding parent at node {next_id}')
            text = r['own_text'] or ''
            if hashlib.sha256(text.encode()).hexdigest() != r['text_sha256']:
                raise ValueError(f'Text digest mismatch at node {next_id}')
            text_chars += len(text)
            fields = [document_indices[r['doc_id']], 0 if r['parent_id'] is None else r['parent_id']+1,
                      r['kind'], r['region'], r['status'], r['label'] or '', r['citation'] or '', text,
                      r['text_sha256'], r['source_xpath'] or '', r['source_line'] or 0]
            lean_fields = [str(next_id),str(fields[0]),str(fields[1]),'.'+KINDS[fields[2]],'.'+REGIONS[fields[3]],'.'+STATUSES[fields[4]]]
            lean_fields += [quote(x) for x in fields[5:10]] + [str(fields[10])]
            name = f'node{next_id:07d}'
            definitions.append('def ' + name + ' : Node := ⟨' + ','.join(lean_fields) + '⟩\n')
            values.append(name); raw.append([next_id]+fields)
            next_id += 1
        record_rows('node', raw)
        shard = first // shard_size; stem = f'Nodes{shard:05d}'
        group = {'id': stem, 'modules': []}; groups.append(group); node_groups[shard] = group
        write_module(stem, 'nodes', ''.join(definitions)+array_body(f'nodes{shard:05d}', 'Node', values), len(batch), group,
                     extra={'first_node_id': first, 'last_node_id': next_id-1})
        if shard % 100 == 0:
            print(json.dumps({'stage':'export_nodes','exported':next_id,'total':node_count}), flush=True)
    if next_id != node_count:
        raise ValueError('Node coverage mismatch')

    def reference_value(r) -> str:
        if r['ref_id'] in ref_seen:
            raise ValueError(f'Duplicate reference export {r["ref_id"]}')
        ref_seen.add(r['ref_id'])
        if r['source_node'] is None or not 0 <= r['source_node'] < node_count:
            raise ValueError(f'Invalid reference source {r["ref_id"]}')
        target = 0 if r['target_node'] is None else r['target_node'] + 1
        if target < 0 or target > node_count:
            raise ValueError(f'Invalid reference target {r["ref_id"]}')
        doc = document_indices[r['target_document']] + 1 if r['target_document'] in document_indices else 0
        text = r['reference_text'] or ''
        fields = [r['ref_id'],r['source_node'],document_indices[r['source_document']],r['extraction'] or '',
                  r['scope'] or '',r['resolution'] or '',doc,target,r['target_label'] or '',text,
                  hashlib.sha256(text.encode()).hexdigest(),r['source_xpath'] or '',r['source_line'] or 0,r['target_document'] or '']
        record_rows('reference', [fields]); resolution_counts[r['resolution'] or 'NULL'] += 1
        vals = [str(x) for x in fields[:3]] + [quote(x) for x in fields[3:6]]
        vals += [str(fields[6]),str(fields[7])] + [quote(x) for x in fields[8:12]] + [str(fields[12]),quote(fields[13])]
        return '⟨' + ','.join(vals) + '⟩'

    cert_cursor = conn.execute('''SELECT r.*, n.doc_id AS actual_document, n.citation AS actual_citation
        FROM refs r LEFT JOIN nodes n ON n.node_id=r.target_node
        WHERE r.resolution IN ('resolved','inferred_resolved') ORDER BY r.target_node,r.ref_id''')
    bucket, bucket_rows, current_shard, part = [], [], None, 0
    def flush_certificates():
        nonlocal bucket,bucket_rows,part
        if not bucket:
            return
        shard = current_shard; start = shard*shard_size
        stem = f'Targets{shard:05d}_{part:03d}'
        name = f'targets{shard:05d}_{part:03d}'
        links = ['⟨' + value + ',node' + f'{row["target_node"]:07d}' + '⟩' for value,row in zip(bucket,bucket_rows)]
        body = 'def '+name+' : SizedTree LinkedReference '+str(len(bucket))+' :=\n'+tree(links)+'\n'
        body += ('theorem '+name+'_match : '+name+'.all (linkedReferenceMatches '
                 +str(node_count)+' '+str(len(documents))+') = true := by decide\n')
        split_counts = Counter(r['resolution'] for r in bucket_rows)
        write_module(stem, 'target_certificates', body, len(bucket), node_groups[shard],
                     imports=('CanadaLaw.Generated.'+f'Nodes{shard:05d}',),
                     extra={'first_reference_id':min(r['ref_id'] for r in bucket_rows),
                            'reference_ids':[r['ref_id'] for r in bucket_rows],
                            'explicit':split_counts['resolved'],'inferred':split_counts['inferred_resolved'],
                            'target_node_shard':shard})
        bucket,bucket_rows = [],[];part += 1

    for r in cert_cursor:
        if r['target_node'] is None or r['actual_document'] != r['target_document'] or r['actual_citation'] != (r['target_label'] or ''):
            raise ValueError(f'Resolved reference {r["ref_id"]} does not exactly match the imported target identity')
        shard = r['target_node']//shard_size
        if current_shard != shard:
            flush_certificates(); current_shard,part = shard,0
        bucket.append(reference_value(r));bucket_rows.append(r)
        counts['certified_explicit_references' if r['resolution']=='resolved' else 'certified_inferred_references'] += 1
        if len(bucket) >= ref_shard_size:
            flush_certificates()
    flush_certificates()

    cursor = conn.execute("SELECT * FROM refs WHERE resolution IS NULL OR resolution NOT IN ('resolved','inferred_resolved') ORDER BY ref_id")
    i = 0
    while batch := cursor.fetchmany(shard_size):
        values = [reference_value(r) for r in batch]
        stem = f'References{i:05d}';group={'id':stem,'modules':[]};groups.append(group)
        write_module(stem, 'references', array_body(f'references{i:05d}', 'Reference', values), len(batch), group,
                     extra={'reference_ids':[r['ref_id'] for r in batch]})
        counts['noncertified_references'] += len(batch);i += 1
    if len(ref_seen) != reference_count or sum(resolution_counts.values()) != reference_count:
        raise ValueError('Reference coverage mismatch')
    conn.rollback();conn.close()
    if sha256_file(db) != db_digest:
        raise RuntimeError('Input database changed during export; output is not an accepted snapshot')
    manifest = {
        'schema':'canada-law-lean-corpus/v1','status':'exported_not_yet_compiler_verified',
        'created_at_utc':datetime.now(timezone.utc).isoformat(),
        'database':str(db),'database_sha256':db_digest,'database_metadata':metadata,
        'lean_root':str(lean_root),'schema_source':'CanadaLaw/CorpusSchema.lean','schema_sha256':sha256_file(schema_path),
        'toolchain':'leanprover/lean4:v4.19.0','counts':counts,'resolution_counts':dict(resolution_counts),
        'node_shard_size':shard_size,'reference_certificate_shard_size':ref_shard_size,
        'own_text_characters_preserved':text_chars,'canonical_export_rows_sha256':source_row_digest.hexdigest(),
        'coverage':{'all_document_rows':True,'all_node_rows':True,'all_reference_rows':True,
                    'node_ids_contiguous':True,'text_sha256_recomputed_in_python':True,
                    'parent_precedence_checked_in_python':True,'source_parser_correctness_proved_in_lean':False,
                    'natural_language_legal_semantics_formalized':False},
        'formal_guarantees':[
            'Every generated record is checked against its declared Lean structural type.',
            'Each typed array count is kernel-checked; reference-tree counts are in their types.',
            'Every certificate batch checks endpoint bounds and target document/citation against the actual imported target node values.',
            'Explicit and lexically inferred reference certificates remain separately counted; exact matching is not proof of legal interpretation.'
        ],
        'modules':modules,'groups':groups,'export_seconds':round(time.monotonic()-started,3),
    }
    path=out/'manifest.json';path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'stage':'export_complete','counts':counts,'modules':len(modules),'seconds':manifest['export_seconds']}),flush=True)
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path('lean/CanadaLaw/Generated'))
    parser.add_argument('--shard-size',type=int,default=1000)
    parser.add_argument('--ref-shard-size',type=int,default=128)
    args=parser.parse_args();export_corpus(args.db,args.out,args.shard_size,args.ref_shard_size)

if __name__=='__main__': main()
