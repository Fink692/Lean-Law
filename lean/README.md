# Canada Law: verified finite-model kernel

This directory is a **compiled Lean 4.19.0 project**. It supplies a proved
consistency checker for explicit finite models, structural reference types and
one narrowly selected constitutional example. It does not automatically turn
Canadian legislation into faithful formal semantics.

## What was verified

`verification/receipt.json` records the toolchain, source hashes, commands and
outcomes. The successful run checked **28 named declarations**:

- **16 correctness and structural theorems**, including finite-world enumeration,
  soundness and completeness of the conflict decision procedure, soundness of
  emitted diagnostic witnesses, exact integer-interval consistency, bounded
  reference endpoints, missing/duplicate-label witnesses and the selected
  constitutional-model conflict implication.
- **12 checked example/regression claims**: seven explicitly invented engine
  fixtures and five checks of the manually selected section-4 model.

These counts are proof declarations, **not numbers of Canadian laws formalized**.

The axiom audit found only Lean's ordinary logical foundations (`propext`,
`Quot.sound`, and, in arithmetic proofs, `Classical.choice`). It found no custom
axioms, placeholder proofs or native-decision trust axiom. Two deliberately
incorrect files were rejected: a false consistency claim and a reference outside
its node table. The JSON adapter was checked on a conflicting model, a model with
an applicable exception, unsatisfiable assumptions and an invalid atom index.

## Build and run

Install the official Lean toolchain identified by `lean-toolchain`, then run:

```sh
lake build
python3 verify.py
lake exe canada-law-check
lake exe canada-law-check examples/synthetic-conflict-model.json
lake exe canada-law-check examples/synthetic-exception-model.json
```

`verify.py --toolchain-bin /absolute/path/to/lean/bin` can select an existing
installation. No external Lean packages, mathlib downloads or Python packages
are required. `negative/*.lean` are intentional compilation failures and are not
part of the default build.

A JSON result reports the number of admitted worlds and whether the assumptions
are satisfiable. Zero admitted worlds is explicitly marked `inconsistent_assumptions`;
it must not be presented as a substantive consistency finding.

The executable with no arguments prints the synthetic and constitutional-model
demonstrations. With a JSON file it returns a decision and concrete witness
worlds, each identifying both opposing rule IDs and source URIs. These are runs
of the executable implementation of the proved checker. A runtime output is not
a separate kernel proof of the input's interpretation or provenance.

## Exact semantics

A world assigns a Boolean value to every explicitly declared atom. A rule has:

| Field | Meaning in this model |
|---|---|
| `scope` | Whether the rule applies in this world |
| `condition` | The rule's triggering condition |
| `exception` | If true, the rule is inactive |
| `action_index` | The particular modeled action |
| `effect` | The action is required, or it is forbidden |
| `priority` | A user-supplied nonnegative priority |
| `id`, `source_uri` | Evidence labels carried into diagnostics |

A rule is active when its scope and condition hold and its exception does not.
A strictly higher-priority active rule requiring the opposite effect for the
same action suppresses it. Equal-priority opposing rules remain conflicting.
No legal precedence or specificity is inferred automatically.

A compliant action assignment makes all effectively required actions true and
all effectively forbidden actions false. The theorem
`hasConflict_false_iff_compliant` proves that the checker returns false exactly
when every admitted world has such an assignment. The separate
`witnesses_sound` theorem proves that each reported witness is an admitted world
with an actual conflicting pair from the supplied rule list.

The `assumptions` formula restricts the worlds that can occur. This matters:
without relevant assumptions, the checker may inspect combinations that are
logically possible for independent Boolean atoms but factually or legally
impossible. The modeler must provide those relationships.

## JSON input

`examples/synthetic-conflict-model.json` is a complete input. All of its rules
are invented. The schema is:

```json
{
  "schema": "canada-law-model/v1",
  "atoms": ["triggering_condition", "explicit_exception"],
  "actions": ["synthetic_action"],
  "assumptions": {"op": "true"},
  "rules": [
    {
      "id": "SYNTHETIC-example",
      "source_uri": "synthetic://example/section-1",
      "action_index": 0,
      "effect": "obligatory",
      "scope": {"op": "true"},
      "condition": {"op": "atom", "index": 0},
      "exception": {"op": "atom", "index": 1},
      "priority": 0
    }
  ]
}
```

Formula operators are `true`, `false`, `atom`, `not`, `and`, and `or`. `not`
uses `arg`; `and`/`or` use `left` and `right`. Atom and action indices start at
zero. Names and rule IDs must be unique. Indices are checked before construction
of Lean's bounded `Fin` type. Formula nesting is capped at 64. The adapter rejects
more than 20 atoms, more than 1,000 rules or an estimated exhaustive-search cost
above 10,000,000 steps. The practical limit is usually far lower than 1,000 rules.
It is intended for small reviewed models, not a brute-force whole-country
semantic search.

## The Canadian constitutional example

`CanadaLaw/Constitution.lean` manually models selected parts of **Constitution
Act, 1982, section 4**, for the House of Commons:

- Ordinary maximum duration: five years, starting on the date fixed for return
  of general-election writs.
- The selected exception concerns real or apprehended war, invasion or
  insurrection, continuation enacted by Parliament, and opposing votes not
  exceeding one-third of House members.
- The denominator is all House members, not votes cast. Exactly one-third
  opposition is allowed by this selected exception; more than one-third is not.

Sources:

- English: <https://laws.justice.gc.ca/eng/Const/page-12.html#s-4>
- French: <https://laws.justice.gc.ca/fra/Const/page-12.html#s-4>

The **synthetic** demonstration bill stipulates a seven-year term in an ordinary
context. It is an invented plain-statute proposal, not an actual Canadian bill
or a constitutional amendment. Lean proves that it violates the selected
constraint. The emergency examples use an illustrative 300-member House; that
number is a fixture, not a statement about the current House.

The duration variable denotes integer complete years. No year-to-days conversion
is attempted. This does not implement a legal calendar, all possible
continuation provisions, constitutional amendment powers, judicial review,
section 1 analysis or all constitutional interpretation. Whether a real bill is
lawful is a broader question. The model has not received independent legal
validation.

## Structural corpus integration

`CanadaLaw/Structures.lean` supplies small generic demonstration types and checks:

- `LegalNode`: document/label/status, text SHA-256, stable ID and source URI.
- `NodeTable n`: an array plus a checked proof that its length is `n`.
- `ResolvedRef n`: two `Fin n` indices and an evidence ID.
- `missingLabel`, `duplicateLabel`: exact checks against a supplied label table.

A generated reference such as `⟨42, by decide⟩` gives a kernel-checked bound.
Use `NodeTable n` to connect the stated size to the actual array. A bound proof
alone does not establish that the parser chose the right document, provision,
version, language or target. Missing-label proofs establish absence in the
provided table; they do not establish an error in the law.

### Full corpus export

The bulk export uses **`CanadaLaw/CorpusSchema.lean`**, separately from the small
`Structures.lean` demonstration types above. Every imported node is a typed
`Node` constant containing its ID, document/parent indices, enumerated kind,
region/status, raw label, canonical citation, full imported `own_text`, text
SHA-256 and source coordinates. Shard arrays refer to these constants and have
kernel-checked size theorems.

A `LinkedReference` carries a typed reference annotation and the actual imported
target constant. The batch proof checks endpoint bounds and equality of the
requested target ID, document index and canonical citation against that constant.
Explicit and inferred reference matches remain separately counted. All other
reference records are retained as typed data. This proves properties of the
imported records, not that XML parsing or legal target interpretation is correct.

Full compilation has its own receipt at `verification/corpus-receipt.json`.
Only `status: passed` with matching source hashes and complete module counts
supports a completed corpus-compilation claim. Source-confirmed duplicate-record
witnesses have a further separate receipt at
`verification/reviewed-designations-receipt.json`; they establish structural
collisions, not contradictory legal duties.

See [the reproducibility guide](../docs/REPRODUCIBILITY.md) for the export/build
commands and trust boundaries. Source text here means the imported node's
`own_text`; archival XML, complete surrounding text and metadata remain in the
database/source snapshot. Parent chronology and text-hash agreement are checked
in Python, rather than claimed as Lean theorems.

## Coverage boundaries

The checker does not model permissions, rights as distinct legal entities,
continuous time, evolving facts, procedural remedies, discretion, judicial
precedent, language equivalence, implicit exceptions or all Canadian rules of
interpretation. Obligations and prohibitions are evaluated at one supplied
world and apply to explicitly identified actions. Integer intervals require
consistent units. Valid source interpretation and a complete rule set remain
separate obligations for the people building any legal model.
