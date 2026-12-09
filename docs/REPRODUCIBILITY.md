# Reproduction, schema and trust boundaries

This guide describes the executable pipeline and the meaning of its outputs.
Use the delivered manifests and receipts to distinguish an available artifact
from a successfully checked artifact. Generated counts describe the supplied
snapshot and parser version; they are not a claim of exhaustive legal coverage.

## 1. Inputs and environment

The main source is the official
[Justice Canada laws-lois-xml repository](https://github.com/justicecanada/laws-lois-xml)
at commit:

```text
855cdfc65207a6906c414e09a77d7f93267c5356
```

The source layout expected by the importer is:

| Relative directory | Input role |
|---|---|
| `data/source/justice/eng/acts/` | English consolidated Acts |
| `data/source/justice/eng/regulations/` | English consolidated regulations |
| `data/source/justice/fra/lois/` | French consolidated Acts |
| `data/source/justice/fra/reglements/` | French consolidated regulations |
| `data/source/justice/annual-statutes-lois-annuelles/` | Annual statutes used as historical evidence and a search index |
| `data/source/justice/lookup/` | Publisher identifiers, dates and relationships |
| `data/source/constitution/eng.html` and `fra.html` | Official constitutional collection pages |
| `data/source/bills/` | Exact historical bill publications and manifest |
| `data/source/review-evidence/` | Original Gazette documents and evidence-page manifest |

The constitutional inputs are the official
[English](https://laws.justice.gc.ca/eng/Const/FullText.html) and
[French](https://laws.justice.gc.ca/fra/Const/TexteComplet.html) full pages. They
are not part of the Justice Git repository. Their saved bytes, rather than a
fresh download from a changing URL, are required for reproduction of this run.
The same principle applies to the bill and Gazette evidence.

The recorded Python environment is Python 3.12.16, lxml 6.1.1 and libxml2 2.14.6.
The corpus modules use Python's standard library plus lxml. The Lean project
uses the official Lean 4.19.0 standard distribution, with no external Lean
packages. The optional rendered Gazette pages are supplied evidence artifacts;
PDF rendering is not required to run the corpus importer or checks.

From the project root:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install lxml==6.1.1
python -m unittest discover -s tests -v
```

If obtaining the Git source separately, the supplied fetcher retrieves and
checks the exact commit using a shallow checkout. It refuses an existing
destination:

```sh
python -m canadalaw.fetch --destination data/source/justice
```

The importer verifies a clean Git checkout before recording its revision.
For an archive without Git metadata, `canadalaw.snapshot` reads the sibling
`data/source/justice-snapshot.json`, checks every file's hash and the complete
file inventory, and then accepts the recorded revision. Missing or added files
and content changes reject that archive provenance. If neither Git metadata
nor this verified snapshot manifest exists, the revision is `UNRECORDED`.
Do not silently substitute a new repository revision or newly fetched
constitutional page and call the output a reproduction of the pinned run.

## 2. Pipeline stages

| Stage | Implementation | Result | What remains outside the check |
|---|---|---|---|
| Source identification | Publisher files, manifests and SHA-256 | A fixed set of input bytes and attributed URLs | Completeness of all Canadian law and independent authentication of the publisher |
| Structural import | `canadalaw.corpus`, `canadalaw.constitution` | SQLite document/provision/reference/history records | Faithful legal meaning and every possible XML structure |
| Scope and reference audit | `canadalaw.scopes`, `canadalaw.audit` | Classified resolutions and review candidates | General citation grammar, all temporal and interpretive rules |
| Numerical screening | `canadalaw.numeric` | Candidate paired-unit discrepancies with arithmetic evidence | The legal effect of approximate, nominal or parenthetical quantities |
| Source review | `results-reviewed/review.json` and review notes | Selected findings checked against original publications | Complete historical reconstruction or a court's interpretation |
| Lean export | `canadalaw.lean_export` | Typed records and stated structural certificates | Proof of the Python parser or semantic equivalence to the law |
| Lean verification | `lean/verify.py`, `scripts/verify_corpus.py` | Compiler results, axiom audits and receipts | Correctness of unstated legal assumptions |
| Bill dry run | `canadalaw.bills` | Initial/final registry comparison with clause provenance | Automatic parsing of every bill or legal validity of an amendment |

## 3. Rebuild the corpus and audit

Use a new database path. The importer rejects an existing path rather than
overwriting it. Ensure both constitutional HTML files are present if they are
part of the intended run; a missing constitutional input is not fetched
automatically.

```sh
python -m canadalaw ingest --source data/source/justice --constitution data/source/constitution --database data/rebuilt.sqlite
python -m canadalaw audit --source data/source/justice --database data/rebuilt.sqlite --output results-rebuilt
```

Importing parses local files with XML entity resolution and network access
disabled. It preserves contextual regions before resolving references.
The audit operates on the imported database, updates its reference resolution
columns, replaces its derived `findings` rows, and writes reports. It does not
edit the source XML or external laws.

The principal generated files are:

| Output | Content |
|---|---|
| `statistics.json` | Counts and category breakdowns, import metadata, source dates and audit summaries |
| `documents.csv` | Language/document inventory with source hashes and dates |
| `source_manifest.jsonl` | One source-file record per indexed file, including digest and parse status |
| `findings.jsonl` | Detailed machine candidates, source paths, target details and history evidence |
| `findings.csv` | Smaller tabular view of the same candidates |
| `numeric_screen.json` | Paired-unit observations and numerical screening classifications |

These outputs are derived mechanically. The manually reviewed case file is a
separate artifact. When `results-reviewed/review.json` is present next to the
chosen results directory, the audit checks each selected node's document ID,
extracted-text hash and source-file hash before attaching that existing review
to matching findings. A mismatch rejects reuse and requires a new review.
This carries forward recorded review evidence; rerunning the audit does not
perform the original independent review or promote a candidate to a confirmed
operative legal error.

### Comparing runs

Compare source hashes, parser version, document identities, provision context,
counts and resolved reference identities. Import timestamps, elapsed times and
verification timestamps are expected to differ. A byte-for-byte database hash
is not the only or generally the most useful reproduction criterion.

The integer `node_id` and `ref_id` values are deterministic for the same ordered
import implementation and inputs, but are not permanent legal identifiers.
Parser or source changes can change them. For cross-run evidence, use the
document ID, source SHA-256, XPath/anchor and quoted context together.

The run's retrieval date and date-sensitive status interpretation are pinned to
8 December 2026. Updating the project to a later snapshot requires reviewing
those assumptions and regenerating every downstream artifact; changing only
the source directory is not a complete currency update.

## 4. Database schema and field meanings

### `metadata` and `documents`

`metadata` stores schema version, source repository/revision, retrieval and
import timestamps, parse diagnostics and the project's claim boundary.

Each `documents` row is a **language-specific textual document**. Its key is
of the form `eng:act:C-46`, `fra:regulation:SOR-98-199`, or
`eng:constitution:constitution-1982`.

| Field | Meaning |
|---|---|
| `doc_id` | Language, document kind and normalized instrument identity |
| `instrument_id` | Identity without language; used to count underlying instrument pairs |
| `language` | `eng` or `fra`; no automatic semantic-equivalence assertion |
| `kind` | `act`, `regulation` or `constitution` |
| `title` | Extracted publisher title |
| `root_node` | Imported document-root node |
| `source_path`, `source_url` | Saved file location and attributed official URL |
| `source_sha256` | SHA-256 of the original file bytes |
| `status` | Imported document status; not a comprehensive legal applicability opinion |
| `current_date` | Publisher XML current-to date |
| `pit_date` | Publisher point-in-time metadata |
| `last_amended` | Publisher's recorded last amendment date |
| `lookup_current_date` | Separate currency value from the lookup index |
| `attributes_json` | Original attributes and additional publisher metadata |
| `enabling_json` | Extracted links to empowering instruments where supplied |

The date columns intentionally remain separate. Lookup currency can differ
from XML currency. Neither a source download date nor a last-amended date
proves when a particular phrase was introduced or became applicable.

### `nodes`

Nodes represent imported structural units. These include document roots,
sections, subsections, paragraphs, definitions, schedules and other structures.
A node count is therefore not a section count and not a rule count.

| Field | Meaning |
|---|---|
| `node_id`, `doc_id`, `parent_id` | Database identity and imported hierarchy |
| `kind` | Structural type, such as `Section`, `Paragraph`, `Definition`, `Schedule` |
| `label` | Original displayed designation, retained even when normalization is needed |
| `citation` | Derived hierarchical designation; French `a)` is normalized to `(a)` for lookup |
| `section_label` | Enclosing source section label, where available |
| `region` | Context such as body, schedule, quoted amendment or related provision |
| `status` | Imported/inherited source-status classification |
| `own_text` | Normalized text belonging to this node, excluding child provisions and editorial notes |
| `text_sha256` | SHA-256 of UTF-8 `own_text`, computed by Python |
| `source_xpath`, `source_line` | XML location; for constitutional HTML, the saved source anchor is used |
| `lims_id`, `lims_fid` | Publisher identifiers when present |
| `inforce_start`, `enacted_date`, `last_amended` | Separate source dates, retained without claiming causal completeness |
| `attributes_json` | Original attributes and extraction annotations |

`own_text` is not a verbatim serialized section. Whitespace is normalized;
subdivision text is stored on its own nodes; original ordering and presentation
are available in the raw source. In particular, concatenating every parent and
child string is not a reliable way to recreate a legally formatted section.
The stored text hashes identify extracted strings, while document hashes
identify the original bytes.

Regions include `body`, `schedule`, `enacting_order`, `quoted_amendment`,
`related_provision`, `not_in_force_material`, `editorial` and `document`.
These distinctions prevent a quoted amendment or explanatory item from being
silently treated as an ordinary current provision.

Common statuses are `present`, `repealed`, `not_in_force`,
`present_in_consolidation` and `constitutional_consolidation`. In particular,
`present` is a source/model classification, not proof of application to a given
person, place, date or dispute. Transitional operation and repeal savings can
remain relevant to apparently inactive text.

### `refs`

References retain the source words, contextual evidence and the resolver's
decision. The extractor recognizes publisher XML reference tags and a limited
lexical citation pattern. It does not claim complete enumeration of all legal
dependencies or every item in a compound citation range.

| Field | Meaning |
|---|---|
| `ref_id` | Import-local reference identity |
| `source_node`, `source_document`, `source_section` | Location of the reference |
| `tag`, `extraction` | Publisher markup or lexical candidate origin |
| `reference_text`, `context_text` | Observed citation and surrounding text |
| `target_kind`, `target_code`, `target_label` | Proposed target identity and designation |
| `scope` | Evidence for local/external/inferred scope, or a reason not to resolve |
| `source_xpath`, `source_line`, `attributes_json` | Source location and extraction metadata |
| `resolution` | Outcome of the supported resolution procedure |
| `target_document`, `target_node` | Chosen imported target when one was identified |
| `note` | Interpretation caveat, ambiguity detail or reason for qualification |

Important outcomes:

| Resolution | Interpretation |
|---|---|
| `resolved` | A target was identified by the supported procedure in this snapshot |
| `inferred_resolved` | Local scope was inferred from unqualified wording; it is weaker evidence |
| `missing_document_in_snapshot` | The linked instrument was not found in the imported document collection |
| `missing_provision_in_snapshot` | The supported body-provision index had no matching target |
| `ambiguous_target` | More than one imported target matched |
| `target_repealed`, `target_not_in_force`, `repealed_range_target` | Source status/range requires temporal and interpretive review |
| `unsupported_scope`, `unsupported_label_syntax` | The implemented resolver does not support the observed case |
| `not_resolved_context`, `source_inactive` | Context or source status prevents an ordinary resolution claim |
| `outside_document_types`, `unlinked_markup` | Unsupported target type or insufficient publisher linkage |
| `reserved_editorial_context` | A reserved-number marker, not an operative citation demand |

The `inferred_` prefix can qualify several outcomes. Inferred local targets
are kept apart from the explicitly supported reference candidates. Missing,
repealed and ambiguous targets are review items, not proofs that a reference
has no legal effect. The [Interpretation Act](https://laws-lois.justice.gc.ca/eng/acts/I-21/FullText.html),
including sections 43–44, is one reason historical references require care.

### `candidates`, `findings`, `history` and `annual_provisions`

`candidates` stores one row per selected node with a JSON list of lexical
categories, such as duty, prohibition, permission/power, definition, exception,
penalty or numerical text. Categories can overlap. `semantics_verified` is not
made true merely because a word such as “shall” occurs. A candidate count is
not a count of translated legal rules.

`findings` stores mechanical candidates and attached source-review annotations,
with kind, severity, evidence level, source IDs, description and detailed JSON.
An attached case is marked `source_confirmed_published_anomaly`.
`legal_error_confirmed` remains
false unless independently justified; this project's automatic audit confirms
no operative semantic contradictions. Its generated
`exact_error_introducing_amendments` count is distinct from the three
original-publication/insertion traces documented in the manual review.

`history` retains historical-note citations and publisher enactment identifiers.
It is evidence for research, not an executable amendment history.
`annual_provisions` indexes top-level annual-statute provisions and amendment
instructions without adding them to the consolidated-law document count.
Its extracted text does not replace the full annual XML: inspect the original
`AmendedText` and nested provisions when analyzing exact inserted wording.

`source_files` records source path, category, language, byte length, digest,
parse status, root tag and metadata. Bill and Gazette evidence have their own
separate manifests; they are not silently included in Justice-corpus totals.

## 5. Interpreting the counts

Use `results/statistics.json` and state the denominator:

- `documents` counts language-specific documents; `unique_instruments` removes
  the language distinction.
- `nodes` includes every imported structural type and context.
- `section_inventory` identifies actual `Section` nodes by language, kind,
  region and status. Filter this inventory when reporting body sections.
- `references_total` includes both markup references and lexical candidates.
  Use the extraction, scope and resolution breakdowns when reporting stronger
  resolved-target claims.
- `rule_candidate_nodes` counts selected source nodes, while category totals
  overlap. `formally_translated_corpus_semantic_rules` remains zero.
- `findings` counts mechanically generated records, including any selected
  source-review annotations. It is different from the five distinct
  source-confirmed cases in `results-reviewed/review.json`; one case can match
  more than one language-specific finding record.

The older `sections_raw` field is an empty compatibility placeholder. Use
`section_inventory` for section totals. No aggregate count proves coverage
of all legislation, faithful meaning, or correctness of all references.

## 6. Build and verify Lean

With the exact toolchain on `PATH`:

```sh
cd lean
lake build
python3 verify.py
cd ..
python scripts/verify_reviewed_arithmetic.py
```

Alternatively select an existing installation explicitly:

```sh
python3 lean/verify.py --toolchain-bin /absolute/path/to/lean/bin
```

The core receipt is `lean/verification/receipt.json`. It records toolchain,
source hashes, named declarations, commands, outcomes and the axiom audit.
The verification includes deliberate invalid proof and input examples; their
rejection is an expected successful check, not a failed project build.
The core receipt records 28 named declarations, comprising 16 theory,
structural or model theorems and 12 example/regression claims. The arithmetic
module contains four additional checked proofs. Its dedicated verifier uses
the pinned compiler and a fresh temporary build, records the proof and
dependency source hashes, requires all four expected axiom-free declarations,
and binds the compiler log and object hashes in
`lean/verification/reviewed-arithmetic-receipt.json`. The readable log is
`lean/verification/reviewed-arithmetic.log`. This verifier also accepts
`--toolchain-bin /absolute/path/to/lean/bin`.
The separately recorded arithmetic checks and corpus certificates must not be added to a
“laws formalized” count.

Generate and check the full imported corpus:

```sh
python -m canadalaw.lean_export --db data/rebuilt.sqlite --out lean/CanadaLaw/Generated --shard-size 1000
python scripts/verify_corpus.py --manifest lean/CanadaLaw/Generated/manifest.json --jobs 4
python scripts/verify_reviewed_structures.py --manifest lean/CanadaLaw/Generated/manifest.json
```

The corpus verifier also accepts `--toolchain-bin`. It uses the generated
manifest and emits per-module evidence plus
`lean/verification/corpus-receipt.json`. Inspect that receipt for completeness
and successful outcomes. The small default `lake build` does not substitute
for verification of all generated shards. Use a working copy if rerunning
generation would overwrite delivered artifacts you want to compare.

A complete receipt must have `status: "passed"`, the same manifest hash, all
planned modules checked, no failed modules, and verified row totals matching
the manifest. `--limit-groups` performs only a smoke check and deliberately
leaves a partial receipt. `--resume` reuses successful results for the identical
manifest; omit it for a fresh independent compilation. `--module-timeout`
controls the limit for one compiler invocation. Temporary compiled objects are
discarded after their dependency group is finished; receipts retain their
hashes and compiler outcomes, while all generated Lean sources are retained.

After the complete corpus run passes, `verify_reviewed_structures.py` checks
the reviewed duplicate-designation pairs against those actual imported node
constants. It requires the same database hash and a passed receipt for the
same corpus manifest. Each selected proof establishes distinct node IDs, the
same document and nonzero parent, the same structural type, raw label and
canonical citation, and different imported text. These are precise structural
collision witnesses, not contradictions between legal obligations. The
separate `lean/verification/reviewed-designations-receipt.json` records their
outcome and count; the bilingual Criminal Code case supplies one pair per
language. This script also accepts `--toolchain-bin`.

The kernel's axiom policy admits Lean's standard logical foundations
(`propext`, `Quot.sound`, and `Classical.choice` when used), and rejects custom
axioms, `sorryAx` and the native-decision trust axiom. This is a policy about
the formal declarations checked, not a proof that natural language was
translated correctly.

The exporter includes every document, node and reference row, including
inactive and non-body contexts. Its manifest separately counts certificates
for `resolved` and `inferred_resolved` references. Other reference rows remain
typed data without a resolved-target certificate. The text preserved is each
node's complete imported `own_text`, not a claim of verbatim section rendering.
Each node has one typed Lean constant, with global node ID, document index,
parent ID encoded as ID plus one (zero means absent), original label,
canonical citation, region, status, text, text hash and source location.
Per-shard arrays refer to these constants and have checked size claims.
Python checks contiguous node IDs, parent precedence, source bounds and text
digests before generation. The manifest records these checks as Python checks.

Reference certificates establish exact claims about selected imported target
records, including target document and canonical citation, against the actual
imported node values. A certificate for an inferred reference proves the same
structural identity while retaining its weaker scope annotation. A checked
endpoint or target identity does not establish that a
reference is valid at every time, that the publisher's markup is correct, or
that a legal obligation has been faithfully represented. Source and text hashes
are values computed outside Lean; including them in a checked record does not
prove the SHA-256 algorithm or the Python extraction process.

## 7. Run the amendment demonstrations

```sh
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repeal.json --output results-rebuilt/bill-repeal.json
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repaired_renumbering.json --output results-rebuilt/bill-repair.json
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_ambiguous_phrase.json --output results-rebuilt/bill-phrase.json
python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json --output results-rebuilt/c213-replay.json
```

Expected exit meanings are 0 for an accepted simulation without new unresolved
references, 1 for an accepted simulation with new review items, and 2 for
invalid input or a rejected operation. The synthetic repeal intentionally
produces a new finding; the ambiguous-phrase example intentionally rejects an
operation. These codes are not a legal-validity scale.

Operations run sequentially in one atomic private simulation. Invalid
operations discard the whole proposed state. Before/after comparison preserves
pre-existing findings and identifies new findings by reference ID and target.
Renaming a section does not implicitly rewrite incoming citations; an explicit
retarget operation is needed. Phrase replacements require exactly one exact
match. See [BILL_LINT.md](BILL_LINT.md) for the complete JSON contract.

C-213 is a real historical first-reading publication, manually normalized for
this demonstration. Its two-document registry contains only Canada Elections
Act section 3 in each language. It does not model every incoming reference,
reconstruct the 2016 baseline or prove the constitutional validity of a voting-
age change. The source stage date is 28 January 2016; the XML root's older
template timestamp is not its publication date. The
[example README](../examples/bills/c213_42_1_README.md) and provenance JSON
retain that distinction.

### Run a proposal against the full snapshot projection

`canadalaw.registry` constructs a section-level registry from the database and
then calls the same amendment engine:

```sh
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/full_snapshot_synthetic_repeal_proposal.json --output results-rebuilt/full-corpus-repeal.json
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/full_snapshot_synthetic_repaired_proposal.json --output results-rebuilt/full-corpus-repair.json
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/c213_42_1_proposal.json --output results-rebuilt/c213-full-corpus.json
```

The first proposal is an invented repeal of Access to Information Act section 3
in both languages. The second is an invented renumbering with explicit
corresponding incoming-citation changes. The third replays the normalized
historical C-213 replacement on the supported full-snapshot projection. None
of these commands edits the database or legislation.

The projection includes references whose resolution is exactly `resolved`,
whose source is in the body or enacting order, and whose target is the document
itself or a supported body section. It maps references to subprovisions to their
containing section. Lexically inferred references, unsupported contexts and
other resolutions are omitted and counted explicitly. Instrument-level links
use a `$document` sentinel; that sentinel is not an enacted section.
Ambiguous repeated section identifiers are reported in the coverage object and
excluded from the registry, together with references that cannot then be
projected to an unambiguous containing section.

The delivered projection contains **244,682 section identifiers**, **133,360
reference edges**, and **11,754 document sentinels**. Its omitted-reference
categories account for 306,539 records without a qualifying resolved target,
11,155 records outside the supported source contexts and 12 with unsupported
containing sections. These categories sum with the included edges to the
451,066 extracted reference records. The registry's generic `sections` count
includes sentinels; use `corpus_projection.section_identifiers` when reporting
enacted-section identifiers. The saved synthetic repeal introduces 19 missing
targets; the repaired and C-213 replays each introduce zero within this
projection.

Consequently the projection can detect dangling incoming citations after a
whole-section removal, but it cannot establish the effect of removing a
subsection inside a surviving section. It also cannot detect every semantic
change to a still-existing section. Exact phrase replacement requires complete
text, so this projection supplies text only for leaf sections whose imported
text is complete at that granularity.

Inspect `corpus_projection`, `introduced_findings`, `validation_errors` and
`analysis_gaps`. The registry wrapper follows the same exit convention as
`canadalaw.bills`: 0 for an accepted simulation without newly unresolved
references, 1 for introduced findings and 2 for a rejected proposal.
The repaired example's `corpus-ref-*` IDs refer to this pinned
import; they must be regenerated for a different source/parser snapshot.

## 8. Inspect one record and rebuild the report

This read-only query retrieves the reviewed photograph measurement directly
from the delivered database using Python's built-in SQLite support:

```sh
python - <<'PY'
from pathlib import Path
import json
import sqlite3

path = Path('data/canada-final.sqlite').resolve()
with sqlite3.connect(f'file:{path}?mode=ro', uri=True) as db:
    db.row_factory = sqlite3.Row
    rows = db.execute('''
        SELECT doc_id, citation, status, own_text, source_xpath
        FROM nodes
        WHERE doc_id = ? AND citation = ?
    ''', ('eng:regulation:SOR-98-199', '14(1)(b)'))
    for row in rows:
        print(json.dumps(dict(row), ensure_ascii=False, indent=2))
PY
```

After the final audit, source review and verification receipts are available:

```sh
python -m canadalaw.report --project .
```

The default outputs are `results/CANADA_LAW_REPORT.md` and
`results/CANADA_LAW_EXPLORER.html`. Regenerate them after corpus verification
finishes, so they report the final status. Preserve the original source
licence, manifests and evidence when redistributing the derived package.

## 9. Distributed archives and release integrity

The distribution consists of `canada-federal-law-project.zip` and
`canada-federal-law-data.zip`. Both contain a top-level `canada-law/` directory.
Extract both into the same parent so the code and data paths merge; do not
extract the second from inside the already-created `canada-law` directory.
The project ZIP carries code, tests, documentation, results, generated Lean
sources and verification evidence. The data ZIP carries `data/canada-final.sqlite`
and all saved source directories. Repository transport metadata and temporary
compiled objects are excluded.

From the merged project root:

```sh
python scripts/verify_release.py
```

The release verifier checks the source snapshot's complete file inventory and
hashes, every source file indexed by the database (including constitutional
HTML), selected reviewed-node evidence, original Gazette PDFs and bill-source
provenance. It checks the final database hash and counts against the export and
statistics, the core and complete-corpus proof receipts, all generated source
hashes and module coverage, the separate arithmetic/designation proof receipts,
the saved bill-demonstration coverage/results, and Python regression tests.
Its result is `results/release-verification.json`; Python
test evidence is refreshed in `results/python-verification.json` and
`results/python-tests.log`. Inspect the receipt's `checks` object for the
individual completed gates. A missing, partial or failed full-corpus receipt
prevents success.

This is an integrity check of retained results, not a new independent legal
review or a substitute for rerunning Lean. The proof-verification commands
above provide the fresh compilation path, including the separately recorded
arithmetic and reviewed-designation claims.

To rebuild the distribution after verification and report generation:

```sh
python scripts/package_release.py --part all --output ../deliverables
```

`--part project` and `--part data` build individual archives. Every payload file
is listed with its size and SHA-256 in the embedded `PROJECT_MANIFEST.json` or
`DATA_MANIFEST.json`. The packager CRC-checks the finished ZIP, then writes a
companion receipt named like `canada-federal-law-project.zip.json` with the
archive hash and byte/file totals. Packaging itself does not replace any of
the source, test or proof-verification steps.
