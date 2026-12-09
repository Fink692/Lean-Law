# Canada Law Lean

**AI-assisted structural formalisation and legislative linting of Canadian federal law.**

Inspired by [Alan Yahya and Lexifina's US project](https://lexifina.com/blog/logical-errors-in-us-law). This is an independent Canadian research prototype, not an official legal consolidation, a legal opinion, or a full semantic formalisation.

| Snapshot result | Count |
|---|---:|
| Federal instruments | 5,877 |
| Legislative structural records (English and French) | 1,622,594 |
| Extracted references | 451,066 |
| Automated review candidates (not confirmed errors) | 4,921 |
| Generated Lean modules previously compiled successfully | 4,794 |
| Python regression tests in original release | 114 |
| Additional bounded-model theorems checked in original follow-up | 75 |

## Findings and proofs

- [Substantive review](semantic_review/CANADA_SUBSTANTIVE_FINDINGS.md): the pension implementation gap (already acknowledged by Treasury Board), the traceable accessibility committee amendment, bilingual tax reference discrepancy, and tobacco consolidation discrepancy, with qualifications and official sources.
- [Original corpus report](results/CANADA_LAW_REPORT.md), [PDF](output/pdf/CANADA_FEDERAL_LAW_REPORT.pdf), and [offline explorer](results/CANADA_LAW_EXPLORER.html).
- [Formal model and corpus verification receipts](lean/verification/), [additional semantic-model receipt](semantic_review/VERIFICATION.json), and [Python test receipt](results/python-verification.json).
- [Bill linter specification](docs/BILL_LINT.md) and [reproducibility guide](docs/REPRODUCIBILITY.md).
- [Attribution and novelty limits](semantic_review/CREDITS.md).

## Quick start

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repaired_renumbering.json --output /tmp/canada-law-repair.json
```

With Lean 4.19.0 installed (see [lean/lean-toolchain](lean/lean-toolchain)):

```sh
cd lean
lake build
python verify.py
cd ..
python scripts/verify_public_models.py
```

The last command compiles all eight retained follow-up Lean modules in a temporary directory and audits their theorem axioms without claiming fresh source verification. The generated corpus is checked separately; see the original documentation below. Historical receipts in this repository describe the original runs, not an independent legal review or automatic CI success.

## Reproducing the original release

The complete original project and data archives are separate from this Git tree. The original source/evidence archives may be obtained from the project owner; their exact checksums and counts are preserved in [the original release record](docs/original-federal-release.json) and [follow-up release record](docs/original-substantive-release.json). For independent source retrieval use `python -m canadalaw.fetch` to download the pinned Justice Canada revision and the official links in [sources](docs/SOURCES.md). Exact original full verification requires the original frozen data and evidence archives; live downloads can change. This Git distribution omits large raw third-party web captures/scans and one bulk screening output; the retained/excluded inventory is in [public-evidence-inventory.json](docs/public-evidence-inventory.json). Restore original archives into a separate directory, not over the public README, to compare original manifests and rerun their verification scripts.

The original archive's `PROJECT_MANIFEST.json` and the review `BUNDLE_MANIFEST.json` record their original distributions. They are not manifests of the modified public layout. A separate `PUBLIC_SOURCE_MANIFEST.json` records this layout. No code licence has been selected by the owner; public visibility alone is not an open-source licence. Government material remains subject to its own terms ([notice](NOTICE.md), [Justice Canada licence](data/source/justice/LICENSE.md)).

---

## Original corpus project documentation

# Canadian federal law: a reproducible corpus, Lean model and legislative linter

This project imports a pinned collection of Canadian federal legislation in
English and French, preserves its source evidence, represents the imported
structure in Lean, and runs reviewable checks on provisions and references.
It also includes a proved finite-model checker and a structured amendment
simulator for checks before enactment.

The delivered work includes **five source-confirmed published anomalies**,
with **three traced to original publications or enacted insertion instructions**.
It reports **zero confirmed contradictions in operative Canadian legal
semantics**. The distinction is part of the result: typed legal text,
structural proofs, a reviewed mathematical model and a faithful interpretation
of all law are different achievements.

## Start here

- [Results report](results/CANADA_LAW_REPORT.md): methods, measured coverage,
  reviewed findings, demonstrations and verification status.
- [Offline explorer](results/CANADA_LAW_EXPLORER.html): open locally in a browser
  to inspect the generated report and findings.
- [Independent source review](docs/REVIEW_NOTES.md): the five confirmed
  anomalies, three original-source traces and rejected false positives.
- [Reproduction guide and schema](docs/REPRODUCIBILITY.md): exact commands,
  data definitions, checks and trust boundaries.
- [Sources and coverage](docs/SOURCES.md): official sources, dates, bilingual
  authority and historical limitations.
- [Bill-linter contract](docs/BILL_LINT.md) and
  [Lean kernel guide](lean/README.md): detailed component documentation.

Measured totals come from [statistics.json](results/statistics.json), not from
hand-maintained counts in this README. Its section inventory distinguishes
language, document kind, source region and status. English and French versions
must not be counted as distinct underlying enactments without saying so.

## What is included

| Component | Location | Purpose |
|---|---|---|
| Pinned Justice Canada XML | `data/source/justice/` | Consolidated Acts, regulations, annual statutes and supporting metadata |
| Constitutional HTML | `data/source/constitution/` | Three Acts from the official constitutional collection, in both languages |
| Historical bill publication | `data/source/bills/` | Exact first-reading C-213 publication, stage metadata and hashes |
| Original Gazette evidence | `data/source/review-evidence/` | Original pages supporting two reviewed findings |
| Final indexed corpus | `data/canada-final.sqlite` | Documents, provisions, references, history, candidates and findings |
| Audit outputs | `results/` | Statistics, source manifest, inventories and review candidates |
| Reviewed cases | `results-reviewed/review.json` | Evidence and bounded conclusions from source review |
| Python pipeline | `canadalaw/` | Import, scope resolution, structural audit, numerical screening and bill lint |
| Lean source and proofs | `lean/` | Finite-model kernel, selected examples, exact arithmetic and generated corpus |
| Generated Lean corpus | `lean/CanadaLaw/Generated/` | Typed imported records and reference certificates, with a manifest |
| Verification receipts | `lean/verification/` | Commands, hashes, outcomes and axiom audits |

## Download and extract

The release has two ZIP files:

- **`canada-federal-law-project.zip`** contains the code, tests, documentation,
  results, complete generated Lean sources and verification evidence.
- **`canada-federal-law-data.zip`** contains the final SQLite database and the
  pinned official XML, constitutional HTML, bill publications and Gazette
  evidence.

Both archives contain paths beginning with `canada-law/`. Extract both into
the **same parent directory**, allowing their `canada-law` directories to merge.
For example, from the directory containing the two downloaded ZIPs:

```sh
python3 -m zipfile -e canada-federal-law-project.zip .
python3 -m zipfile -e canada-federal-law-data.zip .
cd canada-law
```

The resulting directory should contain both `README.md` and
`data/canada-final.sqlite`. Avoid creating a nested `canada-law/canada-law`
directory by extracting the second archive from inside the first one. Run the
remaining commands from the merged project root unless `cd lean` is shown.

## Quick reproduction

The recorded Python run used **Python 3.12.16**, **lxml 6.1.1** and libxml2
2.14.6. The Lean toolchain is pinned to **Lean 4.19.0** in
`lean/lean-toolchain`. The Lean project uses the standard distribution and no
external Lean packages. The Python corpus pipeline needs lxml; its remaining
runtime dependencies are in the standard library.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install lxml==6.1.1
python -m unittest discover -s tests -v
```

Rebuild into a new database and result directory:

```sh
python -m canadalaw ingest --source data/source/justice --constitution data/source/constitution --database data/rebuilt.sqlite
python -m canadalaw audit --source data/source/justice --database data/rebuilt.sqlite --output results-rebuilt
```

The importer refuses to overwrite an existing database. The audit updates
derived reference resolutions and findings in its input database. The commands
above preserve the delivered database and reports.

With the pinned Lean toolchain on `PATH`, build and verify the small kernel:

```sh
cd lean
lake build
python3 verify.py
lake exe canada-law-check
lake exe canada-law-check examples/synthetic-conflict-model.json
cd ..
python scripts/verify_reviewed_arithmetic.py
```

The complete corpus has a separate, substantially larger verification step:

```sh
python -m canadalaw.lean_export --db data/rebuilt.sqlite --out lean/CanadaLaw/Generated --shard-size 1000
python scripts/verify_corpus.py --manifest lean/CanadaLaw/Generated/manifest.json --jobs 4
python scripts/verify_reviewed_structures.py --manifest lean/CanadaLaw/Generated/manifest.json
```

These commands regenerate generated Lean artifacts. Run them in a working copy
if you want to preserve the delivered manifest and verification receipts for
comparison. Use `--jobs 1` when lower concurrent memory use is preferable.
The verification scripts accept `--toolchain-bin /absolute/path/to/lean/bin`.
The reviewed-structures step requires the complete corpus verification to pass.

`lake build` alone is not the evidence that every generated corpus module has
been checked. The complete-corpus outcome is recorded separately in
`lean/verification/corpus-receipt.json`; the small-kernel outcome is in
`lean/verification/receipt.json`. The selected duplicate-record witnesses have
their own `lean/verification/reviewed-designations-receipt.json`.
The four arithmetic claims are bound to their source and log hashes in
`lean/verification/reviewed-arithmetic-receipt.json`.
A result counts as verified only when the
corresponding receipt records success for the relevant sources.

## Try a bill before enactment

The linter accepts a section/reference registry and a reviewed sequence of
amendment operations. It applies the operations to a private in-memory copy,
compares the initial and final reference graph, and attaches introduced findings
to the operation and clause that caused them.

```sh
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repeal.json --output results-rebuilt/bill-repeal.json
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repaired_renumbering.json --output results-rebuilt/bill-repair.json
python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json --output results-rebuilt/c213-replay.json
```

The first command is designed to produce a newly unresolved reference and exits
with code 1. Exit 0 means an accepted simulation without new unresolved
references; exit 2 means rejected input or an invalid operation. Inspect
`analysis_gaps` even when the exit code is 0.

The `synthetic_*` examples are invented. The C-213 example uses an actual
**28 January 2016 first-reading bill**, manually normalized into one replacement
operation per language, against the downloaded later consolidation. It uses a
small two-document registry for the command above. A successful
replay is not a finding that the bill was lawful, pending, enacted or correctly
applied to the law as it stood in 2016. Its
[example notes](examples/bills/c213_42_1_README.md) give the exact limitations.

You can also run normalized operations against the full snapshot's supported
reference projection:

```sh
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/full_snapshot_synthetic_repeal_proposal.json --output results-rebuilt/full-corpus-repeal.json
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/full_snapshot_synthetic_repaired_proposal.json --output results-rebuilt/full-corpus-repair.json
python -m canadalaw.registry --database data/canada-final.sqlite --proposal examples/bills/c213_42_1_proposal.json --output results-rebuilt/c213-full-corpus.json
```

This projection tracks whole sections and uniquely resolved present-target
references from supported contexts. The delivered projection contains
**244,682 section identifiers and 133,360 reference edges** across the 11,754
language documents, plus one bookkeeping `$document` sentinel per document.
Those sentinels are not additional enacted sections. The result's
`corpus_projection` reports included and omitted references and the ambiguous
section identifiers excluded from the registry. A valid
section number can survive an amendment that changes its meaning, so this is a
bounded structural check. Inspect the JSON result and finding counts; the
registry wrapper uses the same exit convention: 0 for an accepted simulation
without newly unresolved references, 1 for introduced findings, and 2 for a
rejected proposal.

## What the proofs establish

The small kernel proves properties of an explicitly supplied finite model of
obligations and prohibitions, including conditions, exceptions and supplied
priorities. Its checked constitutional example models selected constraints from
Constitution Act, 1982, section 4, and tests an explicitly invented seven-year
ordinary-term proposal. Exact arithmetic proofs address the reviewed
photograph-dimension mismatch.

The recorded core receipt covers 28 named declarations: 16 theory, structural
or model theorems and 12 example/regression claims. Four separate arithmetic
proofs establish the exact conversion, unequal thresholds, the 32 mm witness
and satisfiability of both lower bounds. These are counts of checked formal
claims, not counts of laws whose meaning has been proved.

The generated corpus represents imported text and structure. Its certificates
check stated properties of those imported records, including selected reference
identities. Explicitly resolved and lexically inferred reference certificates
are counted separately; unresolved references remain represented as data.
The certificates do not prove that the XML parser, source version, reference
resolution or natural-language interpretation is legally correct. The source
hashes make the input auditable; they do not eliminate that trust boundary.

The source review confirms repeated designations and an unequal unit pair.
The separate structural-witness step checks selected duplicate designations
against the actual imported node constants: distinct nodes share document,
parent, type, label and citation while containing different text. Those
record-level claims do not establish inconsistent legal duties.
The source review also rejects apparent missing references caused by wrong document scope,
commencement-note markers and reserved ranges. This is why the machine output
uses **review candidates**, not an automatically certified error count.

## Scope and attribution

The pinned bulk source is the official
[Justice Canada repository](https://github.com/justicecanada/laws-lois-xml)
at commit `855cdfc65207a6906c414e09a77d7f93267c5356`, with separate official
constitutional and bill publications. Each source retains its own currency
information. Retrieval on 8 December 2026 does not give every source that legal
effective date.

The collection covers the supplied federal consolidated instruments. It does
not encompass all provincial, territorial, municipal, Indigenous, case-law,
treaty or incorporated external material, or a complete constitutional and
historical reconstruction. The French 1867 constitutional text is explicitly
marked as a translation not enacted as law. See the
[source guide](docs/SOURCES.md) for the official publisher's coverage statements.

Justice Canada source material retains the
[Open Government Licence–Canada](data/source/justice/LICENSE.md) and Government
of Canada attribution. This is an independent derived project, not a publisher-
endorsed consolidation. Source review records and results remain linked to the
original instruments and exact downloaded bytes.

To rebuild the report from the completed analysis and verification receipts:

```sh
python -m canadalaw.report --project .
```

Run that command after the corpus verification finishes so the report reflects
the final receipt, rather than an earlier pending build.

## Verify and package a release

After merging the two archives and installing the Python dependency, run:

```sh
python scripts/verify_release.py
```

This checks the delivered source inventory, database/statistics consistency,
successful proof receipts and their source hashes, bill-demonstration records,
and Python regression tests. It writes `results/release-verification.json` and
returns a nonzero exit code if a required check fails. A pending or partial full
corpus compilation cannot pass this check. It verifies retained evidence; the
Lean commands above perform fresh proof compilation.

To produce the two mergeable archives from a verified working tree:

```sh
python scripts/package_release.py --part all --output ../deliverables
```

Use `--part project` or `--part data` to rebuild one part. Each archive includes
its payload inventory and SHA-256 hashes in `PROJECT_MANIFEST.json` or
`DATA_MANIFEST.json`. The packager checks the finished ZIP's CRCs and writes a
companion `.zip.json` receipt with the archive's SHA-256. Temporary compiled
objects are rebuildable and are excluded from distribution.
