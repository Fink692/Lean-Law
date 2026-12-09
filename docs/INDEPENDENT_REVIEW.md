# Independent implementation review

Review date: 2026-12-08. This review was performed by a separate implementation
agent within the project. It is not an independent legal opinion or external
academic review.

## Scope

Reviewed the XML importer, structural resolver, explicit citation-scope pass,
structured amendment linter, arithmetic screen, and Lean finite-model core.
The core files reviewed were `Logic.lean`, `Intervals.lean`, `Constitution.lean`,
`JsonModel.lean`, `Structures.lean`, and `verify.py`. Review of the generated
corpus encoding is recorded separately below when its final exporter and receipt
are available.

## Parser and reference checks

The review found concrete false-positive and provenance risks in the initial
implementation. Fixes and regression tests now cover:

- Nested schedules preserving inherited quoted, related, or uncommenced context.
- Repeated labels being scoped by parent, schedule, or definition.
- Partial repeal not incorrectly changing the whole parent provision's status.
- Historical notes without `HistoricalNoteSubItem` retaining their provenance.
- Citations inside external markup avoiding a second, wrongly local extraction.
- French `et` not being expanded as a continuous section range.
- Reserved numbering and label footnote markers avoiding bogus absent targets.
- Explicit external scope overriding misleading `XRefInternal` rendering tags.
- Ambiguous references remaining unsupported instead of selecting a convenient
  local target.
- English and French source documents sharing a normalized instrument identity.

The scope correction was also checked against real source passages in C-22,
section 13; T-2, section 18.29; and SOR-2001-286, section 1.4. These were errors
in the initial extraction model, not discovered errors in Canadian law.

The implementation review added 58 parser/resolver/scope tests, all passing at
that review checkpoint, in addition to 29 passing amendment-linter tests.
Source hashes, precise XML paths, blocked external entity expansion, malformed
input, and transaction rollback have direct regression coverage.

## Lean core conclusions

The logical proofs match the declared finite model:

- `allWorlds` covers every assignment of the declared finite Boolean atoms.
- A rule is active precisely when its explicit scope and condition hold and its
  explicit exception does not.
- A strictly higher-priority **active** opposing rule for the same action
  suppresses a rule. This is the chosen model semantics; the code does not infer
  legal precedence.
- The conflict decision procedure is sound and complete for the existence of a
  simultaneously effective obligation and prohibition on the same modeled
  action, in an admitted world.
- In this restricted model, absence of such a pair permits a compliant action
  assignment in each admitted world.
- Emitted witnesses identify an admitted world and a conflicting pair that are
  members of the supplied rule list.
- Integer-interval emptiness and intersection use exact integer reasoning.

No placeholder or custom axiom was found in the reviewed source. The existing
verification receipt audits the named core declarations against Lean's stated
ordinary logical foundations and records negative proof checks. Runtime JSON
results execute the implementation of the proved checker; they are not separate
proofs that the input faithfully represents the original legal text.

The separate `ReviewedArithmetic.lean` source and recorded compiler/axiom log
also contain four exact checks for the source-reviewed photograph thresholds:
the conversion to 34.925 mm, inequality with 30 mm, the distinguishing 32 mm
example, and a witness satisfying both lower bounds. Their conclusion is an
arithmetic discrepancy, not an inconsistent pair of legal duties.

### Unsatisfiable-assumption diagnostic, corrected

At the initial core review checkpoint, a JSON model with
`"assumptions": {"op": "false"}` returned `has_conflict: false`, no witnesses,
and the count of all enumerated worlds. No worlds were admitted. This is
mathematically correct but vacuous: the result does not establish that the
assumptions can occur. The final adapter now reports `admitted_world_count`,
`assumptions_satisfiable`, and the distinct `inconsistent_assumptions` status.
The updated verification receipt includes a regression with zero admitted
worlds. The reviewer inspected that implementation and its recorded result.

### Constitutional example boundaries

The selected constitutional example establishes a one-way conflict implication
for its explicit whole-year model and proves the stated seven-year synthetic
example. It does not prove that every unflagged input satisfies the selected
constraint, implement fractional calendar durations, validate facts about a
House, or prove the legal validity of an actual bill. The model's own source
comments and README identify these limits.

## Arithmetic screen issue, corrected

The initial scalar-pair regular expression accepted the beginning of a compound
imperial quantity. For example, `0.6 m (1 ft 11 in)` was treated as
`0.6 m (1 ft`, producing a 49.2% discrepancy. The full imperial quantity is
584.2 mm, about 2.6% below 600 mm. A scalar-only screen must reject compound
quantities or parse the whole parenthetical expression before calculating.
The primary implementer changed the matcher to require the complete scalar
parenthesis. The reviewer reran the concrete example: the compound quantity is
now skipped, while a simple scalar pair is still recognized.

The initial approximation/nominal-word detector also used the entire source
node's text. A nominal quantity elsewhere in that text can suppress a separate
pair. That affects candidate recall; it cannot justify claiming the screen is
complete.

## Trust and coverage boundaries

The XML-to-database and database-to-Lean conversion remains trusted code.
Compiler acceptance can check generated structure, index bounds, and explicit
certificate claims. It does not establish that all source text, legal scope,
language, commencement, or legal meaning was translated faithfully. Corpus
coverage counts must be backed by the pinned source manifest and converter
receipt and kept separate from counts of proved semantic propositions.

The core verification receipt originally covers 28 declarations. A generated
corpus or additional schema is not covered by that receipt merely because it
is placed in the same directory; its build and proof-audit evidence must be
reported separately or explicitly added to verification.

The separate reviewed-arithmetic run compiles the dependency and proof source
afresh in an isolated temporary directory using Lean 4.19.0. Its receipt records
both source hashes, compiler commands and exit statuses, object hashes, and the
four expected declarations with no axiom dependencies. The report checks the
receipt against the current proof sources and saved log. This proves the exact
unit arithmetic, including a 32 mm distinguishing witness and a witness that
both lower bounds are jointly satisfiable. It does not determine which printed
threshold governs a legal application.

## Generated corpus review

The final `canadalaw/lean_export.py`, `scripts/verify_corpus.py`, and
`lean/CanadaLaw/CorpusSchema.lean` were reviewed against the final immutable
database. The exporter's field ordering matches the Lean records. It checks
complete document/node/reference coverage, contiguous node IDs, parent
precedence, and recomputed text hashes in Python. It hashes the database before
and after export and rejects a changing input. Unknown external document names
are preserved without inventing a document index.

The generated Lean modules hold actual imported node constants. Reference
certificates point to those constants and check endpoint bounds plus the target
document and canonical citation. Explicit and inferred references are counted
separately. The certificates do not prove that inferred scope is legally right,
that the source-document index matches a separately inspected source node, or
that the legal text has become a faithful proposition.

The verifier checks the pinned toolchain, schema and generated-source hashes,
the manifest's complete module plan, compiler exit statuses, verified row totals,
and a deliberately false target-identity proof. Compilation results retain
source/object hashes. A partial run is not marked passed. The reviewer found no
further concrete correctness defect in this final implementation.

The final compilation outcome is reported by the separate
`lean/verification/corpus-receipt.json` and the regenerated report/explorer.
This independent implementation review does not replace that complete run or
assert completion before its receipt passes.
