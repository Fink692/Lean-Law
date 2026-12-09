# Optional survivor pension: an acknowledged missing implementation branch

**Status at review, 8 December 2026:** a substantive, government-acknowledged
implementation gap. This is a reproduction and formal model of a known problem,
not a claim of first discovery, a judicial determination, or an individual
benefits decision.

## The concrete mismatch

The [Public Service Superannuation Act, subsection 13.1(1)](https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1.html)
includes an election for a contributor to reduce their own annuity/annual
allowance so that an otherwise ineligible spouse or qualifying common-law
partner can receive an allowance after the contributor's death. The statutory
relationship branch expressly includes at least one year of conjugal
cohabitation. The election must be made in accordance with regulations.

The [Public Service Superannuation Regulations](https://laws-lois.justice.gc.ca/eng/regulations/C.R.C.,_c._1358/FullText.html)
still implement that branch using marriage-specific documentation:

| Provision | Requirement relevant to the model |
| --- | --- |
| 59 | Defines the relevant spouse by reference to Act s.13.1. This is a significant counterargument to exclusion based solely on the word “spouse.” |
| 62(b) | The election states the spouse's date of birth and date of marriage to the contributor. |
| 64(b) | The contributor submits documentary evidence of the marriage. |
| 66(1) | A civil marriage certificate establishes marriage. |
| 66(2) | If the certificate cannot be obtained, the substitute route still requires declarations and evidence of the marriage/ceremony. |
| 67 | Failure to supply the required documents within one year makes the election considered not made. |

The issue is therefore not solved simply by treating “spouse” as including the
statutory common-law partner. A couple who never married cannot truthfully
produce evidence that they married. The model's married control assumes
required documents can be obtained; it does not assert that documentation is
available to every married person.

This operational consequence is independently corroborated by the
[Treasury Board Red Tape Review Progress Report](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/red-tape-review-progress-report.html),
under “Optional survivor benefit”: it says the option cannot currently be
operationalized for a post-retirement common-law relationship. Its proposed
remedy is to amend the regulations. The
[2026–2028 forward plan](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html)
continues to describe missing supporting regulations.

## Exact legislative chronology

1. **29 June 2000:** the *Modernization of Benefits and Obligations Act*,
   S.C. 2000, c.12, received assent. Section **275** replaced PSSA s.13.1 with
   the expanded relationship language. The
   [official assented Act](https://www.parl.ca/Content/Bills/362/Government/C-23/C-23_4/C-23_4.pdf#page=132)
   shows it at printed p.128, PDF page132.
2. **15 December 2011:** P.C.2011-1678 set the commencement date. The
   [order, SI/2011-118](https://gazette.gc.ca/rp-pr/p2/2012/2012-01-04/html/si-tr118-eng.html),
   brought s.275 into force on **1 January 2012**; it was registered/published
   on 4 January 2012.
3. The [pre-expansion consolidated section](https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1-20050401.html)
   covers 1 April 2005–31 December 2011. The current section's history and XML
   confirm the 1 January 2012 transition.
4. The regulations' marriage-document provisions trace to **SOR/94-194, s.1**.
   The current official regulations were last amended on 11 October 2024; the
   selected provisions remain in the version reviewed in December 2026.

Treasury Board's forward plan uses “enacted in 2012” as shorthand. The exact
enacting statute is from **2000**; **2012 is the effective date**. The gap has
thus persisted for nearly fifteen years after commencement as of this review.
We do not infer the number of affected people or calculate lost benefits.

## Witness and exclusions

The constructed witness is a contributor already entitled to an annuity/annual
allowance, with a relationship begun after both retirement and annuity/allowance
entitlement arose, and at least one year of
qualifying cohabitation, who never married that partner. Assume ordinary
survivor entitlement is unavailable, the contributor has not resumed
contributions, and all unrelated conditions are satisfied. This deliberately
isolates the relationship/evidence mismatch.

The witness does **not** say all common-law survivors are excluded. Existing
ordinary benefits, relationships established before retirement, renewed
contributions, and an actual later marriage require separate treatment.
PSSA s.25(4) deems a qualifying cohabitant a survivor, not a married person.
Section25(4.1) concerns an actual marriage. Section26 and resumed contributions
are therefore outside the selected witness. Regulation61's exception for
specified erroneous official advice extends election timing; it does not
replace marriage evidence. A judicial reading-in, invalidity challenge, or
other case-specific remedy is outside this review.

Other signs of an incomplete operational update exist: Reg.60 has a marriage
date in its election clock, and Reg.75's relationship cessation events do not
expressly add common-law breakdown. Those are corroborating observations,
not additional formal findings; no absent date is silently assigned a value.

## Semantic bill-lint demonstration

`PensionElection.lean` supplies an executable finite check over four reviewed
relationship classes: married, unmarried/common-law under one year,
unmarried/common-law at least one year, and other. All other gates are held
fixed as explicit assumptions.

| Normalized policy | Relationship classes included but unable to satisfy the modeled evidence gate |
| --- | --- |
| Earlier marriage-only branch | none |
| Expanded statutory branch; marriage-only evidence retained | qualifying unmarried common-law partner |
| Expanded branch; illustrative common-law evidence alternative added | none |

Lean's `#eval` output is `[]`, the single common-law case, and `[]`. Ten named
theorems check these results and controls, including continued exclusion of
under-one-year and unrelated cases. This is a small semantic regression test
against a manually normalized change. It is **not** an arbitrary bill-prose
parser, a full historical simulation of all regulations, or proof that a
replacement bill would be legally adequate.

The hypothetical repair adds a relationship-evidence alternative only. It
does not prescribe acceptable proof, remove the statutory one-year condition,
set election deadlines, amend actuarial calculations, or claim to be the
government's actual draft.

## Evidence and reproducibility

`evidence/frozen-source-bindings.json` preserves selected English/French
statutory and regulatory nodes, citation paths, raw XML hashes, normalized
text hashes and snapshot identity. `evidence/web-sources.json` pins current
and original official captures. `collect_evidence.py` reads the frozen corpus
without changing it. Original and current sources are separate.

Compile with Lean4.19.0:

```sh
lean PensionElection.lean
```

The model's ten printed axiom inventories are empty. This certifies consequences
of the stated model. Source authenticity, extraction fidelity, mapping words
to predicates, legal interpretation and completeness remain reviewed inputs.
The separate hostile review is in `../../conflicts/PEER_REVIEW.md`.
