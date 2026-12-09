# Structured amendment and bill lint

This component runs a reproducible **structural dry run** against a supplied
section and cross-reference registry. It demonstrates a check that can be run
before enactment. It does not infer an amendment reliably from arbitrary bill
prose, determine whether a bill is in force, or decide the legal meaning of a
section.

The `synthetic_*` files in `examples/bills/` are deliberately synthetic. Their
titles, section numbers, and rules do not purport to describe Canadian
legislation. The `c213_42_1_*` files are the explicitly labelled historical
Bill C-213 replay; see its [example README](../examples/bills/c213_42_1_README.md)
for the publication version, reduced registry and temporal-baseline limits.

## Run the demonstrations

From the project root:

```sh
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repeal.json --output reports/bill_repeal_demo.json
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_repaired_renumbering.json --output reports/bill_repaired_demo.json
python -m canadalaw.bills examples/bills/synthetic_registry.json examples/bills/synthetic_ambiguous_phrase.json --output reports/bill_phrase_demo.json
python -m unittest discover -s tests -p test_bills.py -v
```

Exit codes are 0 for an accepted simulation with no newly unresolved references,
1 for an accepted simulation with new review items, and 2 for rejected input or
an invalid operation. An exit code of 0 does **not** prove legal correctness.
Inspect `analysis_gaps`, including any changed text whose reference inventory
was not supplied or reviewed.

## Registry contract

```json
{
  "documents": [
    {
      "id": "DEMO-A",
      "title": "Synthetic Act A",
      "sections": ["1", "2"],
      "texts": {"1": "File a report within 30 days.", "2": "See section 1."}
    }
  ],
  "references": [
    {
      "id": "r1",
      "source_document": "DEMO-A",
      "source_section": "2",
      "target_document": "DEMO-A",
      "target_section": "1",
      "quote": "See section 1.",
      "source_url": "https://example.invalid/demo-a#s-2"
    }
  ]
}
```

Section identifiers are exact, document-local strings. Their order is preserved.
Document and reference identifiers must be unique. Source sections must exist;
missing target documents or sections are permitted and become **baseline review
items**, since a registry can have incomplete external coverage. `texts` is
optional and can cover only selected sections. It must contain the exact text
against which phrase changes should be matched; the module does not normalize
whitespace, punctuation, case, or bilingual variants.

Reference IDs are optional in the base. If omitted, deterministic IDs such as
`base:00000001` are assigned in input order. For a stable published result,
prefer IDs derived from the pinned source rather than changing input order.
Optional evidence fields (`quote`, `source_url`, `source_file`, `source_line`,
`xml_path`, `evidence`, `source_provision_id`) are retained in findings.

Only edges whose sources are known to exist should be exported into this
registry. Namespace document IDs by language and document type when needed.
Language variants are distinct textual sources; the module does not assume
English and French equivalence or infer that a cross-language mismatch is an
error in law.

## Amendment contract

Every proposal has a unique descriptive `id`, an explicit boolean `synthetic`,
and an ordered `operations` array. Optional `title`, `source_url`, and
`review_status` record its origin. Use `synthetic: false` only when the operation
list is a faithful, reviewed representation of a real identified proposal. That
flag is a label supplied by the caller, not independently established evidence.

Operations support `id`, `clause`, `source_url`, `quote`, and `notes` to record
which proposed clause introduced a change. Unsupported fields are rejected so
misspelled instructions do not silently disappear.

| Operation | Required fields beyond `op` | Effect |
| --- | --- | --- |
| `add` | `document`, `section` | Add an absent section. Optional `text` and complete `references` (default empty). |
| `remove` | `document`, `section` | Remove an existing section and all its outgoing edges. Incoming references remain written as before. |
| `replace` | `document`, `section`, `references` | Replace an existing section's complete outgoing inventory. Optional `text` supplies the replacement body; otherwise old text is discarded. |
| `rename` | `document`, `section`, `new_section` | Renumber to an absent identifier, moving its text and outgoing edges. Incoming citations are **not** implicitly amended. |
| `set_references` | `document`, `section`, `references` | Supply a complete outgoing inventory without replacing text. |
| `retarget` | `reference`, `target_document`, `target_section` | Explicitly amend one known citation. |
| `replace_text` | `document`, `section`, `old_text`, `new_text` | Require exactly one occurrence of `old_text`, then replace it. Matches are exact and overlapping matches count as ambiguous. |

New outgoing references in `add`, `replace`, `set_references`, or `replace_text`
contain `target_document` and `target_section`, plus optional IDs and evidence.
Their sources are inferred from the amended section. Conflicting explicit
sources are rejected. Targets may be absent: finding those is the linter's job.

For `replace_text`, supply a complete new `references` array when the amendment
changes citations, or `references_unchanged: true` after reviewing the outgoing
inventory. If neither is provided, phrase validation still runs, but the result
contains an explicit `analysis_gaps` entry. It preserves the inherited edges for
comparison and does not claim they were re-extracted. Text changes retain the
matched character offset and SHA-256 hashes of the exact before and after text.

All changes are **one atomic in-memory transaction**. Any invalid input, missing
amendment target, duplicate section, occupied renumbering destination, absent
phrase, ambiguous phrase, or duplicate reference rejects the complete proposal.
Earlier provisional changes are discarded. Caller inputs are never modified.
Operations are sequential, but introduced/resolved findings compare only the
initial and final state, avoiding false alarms for intermediate clause ordering.

## Results and interpretation

The Python API is:

```python
from canadalaw.bills import lint_amendment
report = lint_amendment(base, proposal, include_state=False)
```

`applied: true` means the dry run was successfully applied to a private in-memory
state. No external document, repository, or law is changed. `include_state=True`
adds `proposed_state` for demonstrations and smaller registries; leaving it false
avoids duplicating an entire corpus in a report.

The report separates:

- `existing_findings`: absent targets already present in the supplied base;
- `introduced_findings`: newly absent targets, each tied to the responsible
  operation(s) and source citation;
- `resolved_findings`: baseline review items no longer present, distinguished
  as `target_now_present`, `reference_retargeted`, or `reference_removed`;
- `remaining_findings`: all absent targets in the final proposed state;
- `validation_errors`: rejected input or the first invalid sequential operation;
- `changes`: accepted operation provenance;
- `analysis_gaps`: explicit limits in analysis of text changes;
- `counts`: before/after documents, sections, edges, and finding totals.

A finding is keyed by stable reference ID, target, and missing-target reason.
Moving a reference's source by renumbering alone does not create a new finding.
Deleting a source can clear a finding without repairing its old target; the
result preserves that distinction. Every absent target has severity `review`.

This checker does not evaluate commencement, retroactivity, judicial
interpretation, implied amendment, repeal savings, delegated authority,
constitutional validity, bilingual interpretation, permissions or obligations,
or numeric policy contradictions. Those require separately justified models
and source review. A working cross-reference graph and exact phrase match are
useful checks, not a full semantic formalization of a bill or Canadian law.
