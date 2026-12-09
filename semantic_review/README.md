# Canadian federal law — substantive review addendum

Review date: **8 December 2026**.

Start with `CANADA_SUBSTANTIVE_FINDINGS.md`. It explains the findings, original
legislative traces, qualifications, rejected candidates and source links.
`CANADA_LAW_POST.md` is an unpublished draft. Attribution is in `CREDITS.md`.

This addendum contains selected semantic models, source evidence and an
independent challenge review. It supplements the previously saved v1 federal
corpus project; it does not replace its database or generated structural Lean
modules. It is not a semantic formalisation of all Canadian law.

## Contents

| Location | Contents |
| --- | --- |
| `root/pension_elections/` | Common-law optional survivor benefit, original amendment and commencement order, evidence rules, bounded model. |
| `root/crown_leases/` | Known Crown leasing approval gap, 2009 amendment, bounded authorization model. |
| `bilingual/` | Accessible Canada Act committee amendment, tobacco consolidation discrepancy, original sources, scan and verification scripts. |
| `numeric/tax112/` | Enacted bilingual tax reference discrepancy, original printed Acts and a conditional model with statutory overrides. |
| `numeric/` | Corrected historical EV formula, suspended trailer standards, unresolved OBPS arithmetic candidate and screening output. |
| `conflicts/` | Independent challenges, source notes and historical controls. |
| `VERIFICATION.json` | Final full verification receipt, module hashes and theorem axiom inventories. |
| `.verification/logs/` | Retained compiler output from the final run. |
| `BUNDLE_MANIFEST.json` | SHA-256 and byte length of each included file other than the manifest itself. |

Exploratory captures and screening output are retained for auditability. Their
presence does not make them confirmed evidence. Source manifests distinguish
usable publications from failed requests, interstitial pages and incomplete
court-site responses. The reviewed dossiers state which sources support each
conclusion. Scanned numbers were checked visually where OCR was unreliable.

## Verification

The final full run passed **75 named theorems in eight Lean modules**. Sixty-one
theorems have no axiom dependencies; the others use only the standard Lean
foundations `Quot.sound` and/or `propext`. These counts describe formal checks,
not numbers of legal errors.

Use **Lean 4.19.0** and Python 3.12 (the tested Python version). Full source
verification also requires the `lxml` Python package. No Lean toolchain is
bundled. Run commands from the `canada-law` directory after extraction.

To compile the retained models without the large v1 corpus:

```sh
python semantic_review/verify_review.py --models-only --lean /path/to/lean-4.19.0-linux/bin/lean
```

To reproduce the full run, first restore the previously supplied
`canada-federal-law-project.zip` and `canada-federal-law-data.zip`, then extract
this addendum alongside them so that `semantic_review` is a child of
`canada-law`:

```sh
python semantic_review/verify_review.py --lean /path/to/lean-4.19.0-linux/bin/lean
```

The original source repository is pinned at
`855cdfc65207a6906c414e09a77d7f93267c5356`. The full run compares selected
retained records with that corpus and runs four case-specific source verifiers
before compiling the models. Model-only mode omits those corpus comparisons.
Either command writes a new receipt and compiler logs; preserve the release
receipt separately if comparing runs.

The archive omits generated Lean object files and Python caches. Original
source PDFs, inspected page images, text captures, models, scripts, notes,
screening output and verification logs are included. A separate release JSON
records the ZIP checksum and the hashes of the standalone deliverables.

The assurance boundary is explicit: Lean checks consequences of the supplied
definitions and assumptions. Source interpretation, completeness of legal
exceptions, operative effect, real-world facts and novelty are not proved by
the kernel. No independent legal-professional certification is claimed.
