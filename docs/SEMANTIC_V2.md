# Semantic formalisation v2 — bounded research release

**Status:** implemented and tested source-linked semantic infrastructure plus a complete structural census of the original federal snapshot. This is **not** a complete semantic formalisation, independent legal opinion, or proof that Canadian law is consistent. Original inspiration: [Alan Yahya and Lexifina](https://lexifina.com/blog/logical-errors-in-us-law).

## What changed

- `canadalaw/semantic_v2.py`: grounded, typed propositions distinguishing facts, conduct, legal statuses, rights and powers; explicit scope, trigger, exception, effective date interval, and acyclic opposing-rule defeat. No inferred authority hierarchy, historical replay, or automatic choice between English and French.
- `canadalaw/semantic_bundle.py`: JSON import/export of draft rules and case facts, source-identity validation against the pinned database, and replay of consequence queries. Each draft has a scope note and an unreviewed status. No machine translation can mark itself legally certified.
- `canadalaw/semantic_inventory.py`: complete ledger of all imported structural nodes, retaining language, citation, parent ID, source-text digest, disposition and nonexclusive lexical role candidates. Blank structural containers, excluded contexts and non-present statuses are separately accounted for. The full 77 MiB compressed ledger is a generated artifact, not committed; rebuild it from the original database.
- `canadalaw/semantic_cases.py`: explicit bounded interpretations, arithmetic and date functions for selected provisions of the Canada Elections Act, Criminal Code, Interpretation Act, Income Tax Act, Public Service Superannuation Act and Public Service Superannuation Regulations.
- `lean/CanadaLaw/SemanticV2.lean`: separate draft Lean module for a small semantic kernel and selected examples. It has not been compiled in this environment; the old compilation receipts do not apply to this file. No new theorem-check count is claimed.

## Measured coverage (8 December 2026 frozen source snapshot)

Pinned Justice Canada repository revision: `855cdfc65207a6906c414e09a77d7f93267c5356`.

| Disposition | Records |
|---|---:|
| Lexical semantic candidates (at least one role) | 844,085 |
| Present body/schedule text without a matched role | 545,150 |
| Present structural containers without own text | 95,046 |
| Other contexts excluded from this review scope | 75,878 |
| Repealed/non-present status in body/schedule | 62,435 |
| **All records** | **1,622,594** |

These categories are exhaustive and mutually exclusive. The 1,389,235 text-bearing present body/schedule nodes are the starting translation queue, not a denominator for all legally operative provisions. A current consolidated status is not a judgment of legal force. Related provisions, orders, amendments, and historical material need separate semantic passes; schedules can contain tables and formulas, and constitutional language authority requires dedicated treatment. The lexical roles have different sensitivity in English and French.

The alignment pass found **484,906** unique exact English–French structural key pairs, 15,466 ambiguous key groups, and 305,244 groups absent in one language. Ambiguous and absent groups can overlap. Blank keys and definition-like citations containing braces were excluded from this alignment pass. An aligned citation is not a semantic equivalence certificate.

The executable examples and arithmetic/date models link **36 source nodes** (18 paired source provisions); six JSON models directly use 24 of those nodes, with the other 12 providing provenance for the Interpretation Act and tax-calculation functions. No node is marked fully semantically verified. The corpus ledger covers every record, but a complete legal translation does not yet exist.

## Results and verification boundaries

The Python semantic core compiles grounded formulas to Tseitin CNF and checks them with bounded DPLL, instead of constructing a list of all Boolean worlds. This does not make national-scale SAT tractable by itself. It returns `unknown` on resource limits; SAT witnesses are re-evaluated against the original formula. UNSAT is a computational result, not a proof-producing solver or Lean certificate. `check_model` tests one satisfiability question, `query` distinguishes forced/excluded/undetermined/inconsistent/unknown, and `pair_conflicts` is only a pairwise duty/rights/powers diagnostic under modeled constitutive assumptions. It does not prove global consistency across possible fact patterns or detect every higher-order conflict. Explicit defeat is permitted only between opposing consequences for the identical grounded atom, not guessed from hierarchy or date.

The case checks reproduce the already acknowledged pension procedure gap and a hypothetical voting-age change. The latter shows a 16–17-year-old qualifying under the proposed sufficient condition but not triggering the original condition; the baseline model leaves their status undetermined rather than silently inferring the converse. The Criminal Code examples encode specified bars, not a conclusion of guilt. Income tax amounts, holiday definitions, other statutory conditions and legal fact-classification are inputs, not silently determined. The model supports date intervals but historical in-force dates are not automatically reconstructed.

The 18 direct consequence checks and 18 serialized replays agree; these are replays of the same cases, not 36 independent findings. The regression suite includes a deterministic comparison of 500 generated Boolean formula sets against exhaustive enumeration. The complete ledger was decompressed and its record count and SHA-256 checked; all 36 selected source nodes were matched to their stored digests. Source hash checks certify text identity, not interpretation. New Lean compilation is pending. No new substantive anomaly or novel legal contradiction is claimed.

## Reproduce

From the repository root, with Python >=3.11, use the original frozen `canada-final.sqlite` as described in the original reproducibility documentation. A reconstructed database must have the pinned revision and matching source-node IDs and digests for this release. Commands:

```sh
python -m canadalaw.semantic_inventory /path/to/canada-final.sqlite --inventory semantic-inventory.jsonl.gz --report results/semantic-inventory.json
python -m canadalaw.semantic_cases --database /path/to/canada-final.sqlite --sources results/semantic-v2-sources.json --report results/semantic-v2-cases.json
python -m canadalaw.semantic_bundle --sources results/semantic-v2-sources.json --bundle results/semantic-v2-models.json --database /path/to/canada-final.sqlite --report results/semantic-v2-bundle-replay.json
python -m unittest discover -s tests -p test_semantic_v2.py -v
# Optional separate Lean compilation in an environment with the pinned toolchain:
cd lean
lake env lean CanadaLaw/SemanticV2.lean
```

## Completion criteria for a genuine full semantic formalisation

Each source unit must be translated into a typed, scoped rule or a justified non-normative construct, with reference/definition expansion, factual predicates, quantifiers and legal powers, conditions/exceptions and temporal authority explicit. Independent English/French interpretations and documented reconciliation are required; no silent assumption that all constitutional language versions have equal authority. Rule graphs need explicit precedence and jurisdiction, incorporated materials, enactment-by-enactment historical replay, scalable proof-producing SAT/SMT with independently checked certificates, representative fact-pattern tests, and legal review. Report unresolved ambiguity and missing material rather than replacing them with arbitrary atoms. Legal review and translation coverage are distinct from kernel correctness. All of this is still outstanding at corpus scale.
