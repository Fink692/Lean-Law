# Lean-Law

**AI-assisted structural formalisation and legislative linting of Canadian federal law in Lean 4.**

Inspired by [Alan Yahya and Lexifina's US research](https://lexifina.com/blog/logical-errors-in-us-law). This independent Canadian project is not an official consolidation, legal advice, or a complete semantic formalisation of law.

## Results from the frozen December 8, 2026 corpus

| Measure | Count |
|---|---:|
| Federal Acts, regulatory instruments and constitutional texts | 5,877 |
| English/French structural records | 1,622,594 |
| Extracted legal references | 451,066 |
| Automated review candidates (not confirmed legal errors) | 4,921 |
| Explicit and inferred reference-target certificates | 283,441 |
| Generated Lean modules compiled in the original run | 4,794 |
| Python regression tests | 114 |
| Additional bounded-model theorem checks | 75 |

The source is pinned to Justice Canada's [laws-lois-xml revision 855cdfc65207a6906c414e09a77d7f93267c5356](https://github.com/justicecanada/laws-lois-xml/tree/855cdfc65207a6906c414e09a77d7f93267c5356).

## What we found

1. **Pension implementation gap:** a qualifying common-law survivor-benefit election took effect in 2012, but the regulations still require marriage evidence. Treasury Board previously acknowledged the implementation gap.
2. **Traceable bill drafting error:** an English-only committee amendment changed an Accessible Canada Act reference from 51(1) to 5(1), passed 5–0, and survived enactment; French retains 51(1).
3. **Bilingual tax discrepancy:** Income Tax Act 112(2.4)(b)(i) references different provisions in the English and French enactments.
4. **Tenfold printed-rate discrepancy:** the English and French consolidated tobacco charges differ by a factor of ten; the original Gazette rates agree, establishing a consolidation error rather than two conflicting original rates.

Read the [substantive findings and official evidence links](semantic_review/CANADA_SUBSTANTIVE_FINDINGS.md), [original structural audit report](results/CANADA_LAW_REPORT.md), and [credits and novelty limitations](semantic_review/CREDITS.md). We do not claim newly discovered contradictions between operative legal duties. A successful Lean proof establishes a property of a stated model, not correctness of every legal interpretation.

## Repository contents

- [canadalaw/](canadalaw/) — original Python corpus importer, structural audit, reference resolution, numerical screening, amendment simulator, and Lean exporter.
- [lean/](lean/) — original Lean 4 logic kernel, structural schema, arithmetic and constitutional models.
- [semantic_review/](semantic_review/) — eight follow-up Lean modules, review notes, source-binding code and original theorem verification receipts.
- [tests/](tests/) — 114 Python regression tests, with frozen bilingual constitutional fixtures.
- [examples/bills/](examples/bills/) — synthetic and historical bill lint demonstrations.
- [results/statistics.json](results/statistics.json) — original measured counts.
- [results/findings.csv.gz](results/findings.csv.gz) — original 4,921-candidate review table (gzip-compressed CSV).
- [lean/verification/corpus-receipt.json.gz](lean/verification/corpus-receipt.json.gz) — complete original 4,794-module receipt (gzip-compressed JSON).
- [semantic_review/VERIFICATION.json](semantic_review/VERIFICATION.json) — original 75-check receipt.
- [docs/justice-snapshot.json.gz](docs/justice-snapshot.json.gz) — compressed inventory of the official pinned source.
- [docs/original-federal-release.json](docs/original-federal-release.json) and [docs/original-substantive-release.json](docs/original-substantive-release.json) — original archive checksums and verification evidence.

## Run the source and tests

```sh
git clone https://github.com/Fink692/Lean-Law.git
cd Lean-Law
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Try the original amendment linter on a self-contained demonstration:

```sh
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repaired_renumbering.json --output repaired.json
```

The repaired example introduces zero unresolved references. The synthetic repeal example introduces two and intentionally exits with code 1. These are structural checks, not a determination of legislative validity.

With Lean 4.19.0 installed through elan:

```sh
cd lean
lake build
python verify.py
cd ..
python scripts/verify_public_models.py
```

These commands check the small kernel and follow-up models; they do not recompile the entire generated corpus.

## Rebuild the larger corpus

The Git repository excludes the large generated modules, frozen SQLite database, bulk official XML checkout and raw third-party evidence captures. They are available in the original archives from the project owner. Rebuild the structural corpus using the pinned source and included constitutional fixtures:

```sh
python -m canadalaw.fetch --destination data/source/justice-pinned
python -m canadalaw ingest --source data/source/justice-pinned --constitution data/source/constitution --database data/rebuilt.sqlite
python -m canadalaw audit --source data/source/justice-pinned --database data/rebuilt.sqlite --output results-rebuilt
python -m canadalaw.lean_export --db data/rebuilt.sqlite --out lean/CanadaLaw/Generated --shard-size 1000
python scripts/verify_corpus.py --manifest lean/CanadaLaw/Generated/manifest.json --jobs 4
```

The explicit destination matters: the small `data/source/justice/` directory contains the source licence, and the fetcher refuses to overwrite existing directories. Exact archival reproduction, including original timestamps and full source-evidence verification, requires the original archives. See [the original reproduction guide](docs/REPRODUCIBILITY.md) for the larger archival layout.

## Verification scope

- The original research reported 4,794 generated Lean modules compiled, 114 Python tests passed, and 75 additional theorem checks.
- On December 9, 2026, the transferred original source was reconstructed and checked against its file hashes; the local regression suite ran 114 tests with no failures or skips (Python 3.13.5, lxml 6.1.1). The synthetic bill demonstrations were also rerun.
- The full Lean compilation was not rerun during this GitHub publication. The compressed historical receipt preserves the original run's module-level hashes and status.
- Automated candidates are not established legal errors. Prior government findings are credited; the project does not claim novelty without evidence.

## Attribution and reuse

Full credit to [Alan Yahya and Lexifina](https://lexifina.com/blog/logical-errors-in-us-law) for inspiring the approach. The Canadian corpus is attributed to the Department of Justice Canada. See [NOTICE.md](NOTICE.md). No licence for the project's original code has yet been selected by the owner; public visibility alone is not an open-source licence.

## Semantic formalisation v2

The new semantic draft engine, source-linked case models and complete corpus inventory are described in [the v2 technical report](docs/SEMANTIC_V2.md). The census accounts for 1,622,594 structural records, including 844,085 lexical candidates and 484,906 unique bilingual structural matches. All 154 Python regression tests passed locally; 18 bounded case checks passed. This is **not** a complete semantic formalisation or a new Lean compilation. The new Lean module is uncompiled; original verification receipts remain unchanged.
