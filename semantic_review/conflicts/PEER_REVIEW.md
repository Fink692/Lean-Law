# Independent semantic review

Reviewed 8 December 2026. This review concerns the two manually normalized models in `semantic_review/root/`, not the correctness of all Canadian law. The frozen v1 database and source XML were read without modification.

## Public service pension election

**Conclusion:** the model gives a sound, bounded account of the department-acknowledged missing common-law election branch. It does not establish an unconditional entitlement to a pension, a constitutional violation, or the result of litigation. Its strongest result is that a never-married qualifying cohabitant cannot truthfully establish an actual marriage through either of the prescribed marriage-proof routes.

Sources: [PSSA s13.1](https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1.html), [PSSA ss25–26](https://laws-lois.justice.gc.ca/eng/acts/P-36/section-26.html), [PSSR ss59–79](https://laws-lois.justice.gc.ca/eng/regulations/C.R.C.%2C_c._1358/FullText.html), and the [Treasury Board 2026–2028 plan](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html).

### Counterarguments checked

| Potential resolution | Effect on the bounded witness |
|---|---|
| PSSR s59 incorporates the spouse referred to in PSSA s13.1. | A substantial interpretive point. The model correctly does **not** infer exclusion from the noun “spouse.” The remaining marriage-date and marriage-evidence requirements are the problem. |
| PSSR s66(2) allows substitutes for a marriage certificate. | It still requires a declaration of an actual marriage and prescribed evidence concerning its ceremony. Missing paper and never having married are different conditions. |
| PSSA s25(4) treats a qualifying cohabitant as a survivor. | This does not deem a marriage. Section26(1) still excludes ordinary annual allowances for the specified post-annuity relationships, subject to its express exceptions. |
| PSSA s25(4.1) deems an earlier marriage date. | It applies when the couple actually married before the contributor died; it is not a general deeming rule for never-married partners. |
| The contributor resumed or continued contributions after the relationship began. | This can remove the s26(1) exclusion. A valid blocked witness must expressly exclude this circumstance. |
| The relationship began before entitlement to the annuity/allowance. | Ordinary survivor entitlement may apply. The witness must use the statutory timing condition, not merely the colloquial label “retired.” |
| PSSR s61 allows a late election after erroneous official advice. | It concerns the election window and requires specified written advice. It does not waive the actual-marriage evidence requirements. |
| A court interprets or invalidates the regulations to make the Act effective. | This remains outside the model. The government’s admission establishes current operational practice, not that no legal remedy could ever exist. |

The model also deliberately omits the time-window and termination problems. PSSR s60 has no express common-law anniversary trigger; s75 has no express end-of-cohabitation event. A wording change from spouse to partner alone would not supply a complete operational scheme. The illustrative repair is therefore correctly labelled a repair to **this evidence gate**, not a complete legislative fix.

### Precision corrections requested

At initial review, both `canSupplyTruthfulCivilMarriageProof` and `canSupplyTruthfulSubstituteMarriageProof` simply equalled the married classification. That is a defensible test of **structural possibility**, but an actual married person can still lack the required documents. The names or comments should say that documentary availability is assumed; `marriedCasePassesThisEvidenceGate` must not be sold as proof that every married applicant can complete the procedure. The impossibility result for a never-married applicant does not depend on this simplification.

There are four deliberately coarse relationship classes. “One blocked case” means one class in that finite partition, not one affected person, one statutory provision, or an exhaustive survey of legal circumstances. The pre-expansion theorem concerns only the relationship/evidence interface; it does not prove the original scheme had no defects.

The chronology must distinguish the enactment, S.C.2000 c.12 s275, from its 2012 commencement. An administrative summary’s use of “enacted in 2012” is not an adequate enacting-law trace.

## Crown corporation leasing

**Conclusion:** under Treasury Board’s stated interpretation that the current disposition regulation does not supply the lease authority introduced into FAA s99 in 2009, the model correctly demonstrates a missing regulatory route for its stipulated personal-property transaction. There is no proved contradiction between a duty and a prohibition. The practical consequence is the need for another applicable route, potentially Governor in Council authorization.

Sources: [FAA s99](https://laws-lois.justice.gc.ca/eng/acts/F-11/section-99.html), [FAA s85](https://laws-lois.justice.gc.ca/eng/acts/F-11/section-85.html), [Crown Corporation General Regulations ss4–6](https://laws-lois.justice.gc.ca/eng/regulations/SOR-95-226/FullText.html), and the [Treasury Board 2026–2028 plan](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html).

The modeled s4 conditions match the relevant source: agent status and the stated parent/subsidiary class, personal property, fair market value, ordinary course, and consistency with the most recently approved corporate plan or amendment. The restriction to personal property avoids conflating s4 with s5’s real-property and Schedule III conditions. The interpretation that a lease is outside the disposition route is an explicit external assumption supported by the responsible department, not a Lean theorem about the English word “dispose.”

### Conditions required for the escape-route flags

- `specificStatutoryAuthority` must mean the **entire** applicable s99(3) exception: a corporation established by an Act of Parliament and a specific empowering statute covering the transaction and any consideration limit. A general corporate capacity, or a power covering only sale, is insufficient.
- `governorInCouncilAuthorization` must mean authorization of this transaction with applicable conditions under s99(5) satisfied. Bare existence of an order is insufficient.
- `applicableExemption` means the authorization gate does not apply to the corporation/transaction. It does not itself establish authority under every other law.
- Sections90,91 and130, expressly preserved by s99(2), remain separate gates. The model's pass result must never be described as overall legal permission.

The $1 example is hypothetical. Its fair-market-value premise is stipulated, not inferred from the price. The proof universal over consideration shows that price alone does not fill the modeled route; it does not establish that a specified corporation has actually leased property unlawfully. The $1,000 threshold and low-risk condition belong only to an invented repair example. They are neither existing law nor a government proposal.

## Formal assurance boundary

The kernel checks the consequences of the supplied definitions. Neither model proves that natural-language legislation has been faithfully translated, searches the full corpus for all applicable exceptions, or determines adjudicative facts. Both are useful pre-enactment lint demonstrations because the missing branch and the effect of a narrowly defined counterfactual repair are explicit and reproducible. The administrative admissions and original source traces carry the legal-evidence burden; the theorems carry the bounded logical burden.

Initial review found no incorrect theorem relative to the definitions. The precision requests above concern the interpretation of those definitions and the claims that may accompany them. See the adjacent source note for the separate tobacco lead that remains unconfirmed and the historical/rejected controls.

## Follow-up inspection

The requested precision changes were inspected and **addressed**. The pension functions are now `civilMarriageEvidenceStructurallyPossible` and `substituteMarriageEvidenceStructurallyPossible`, with an explicit assumption that the married control can obtain the prescribed documents. The Crown model now specifies the complete transaction-specific statutory exception, satisfaction of Governor in Council conditions, the gate-only meaning of an exemption, and the separate effect of FAA ss90,91,130 and other applicable law.

Inspected source SHA-256 values at this follow-up:

- Pension: `950b4ee287b5f27913687b56cf3f982ac478b7f80cd1cfa94c4d94cde86a6aeb`.
- Crown leases: `36d6607c9ecee5bd7ee0a79c4c7bb7b078881c190f1cf0811cc0f7c5bad763f0`.

The final witness prose must place the new pension relationship after both retirement and entitlement to the annuity/allowance and exclude resumed contributions. The author has accepted that clarification. This review records semantic inspection; final compilation receipts must bind the final source hashes after any additional comments or witness edits. Old receipts are not evidence that changed source files have compiled.

## Accessible Canada Act: independently checked drafting regression

**Conclusion: confirmed textual drafting regression, not a finding that accessibility deadlines are invalid.** I independently inspected the first-reading clause, the official committee minutes and transcript, the assented bilingual PDF, the current frozen English/French provisions, and the CRTC implementation regulation. The first-reading and assented PDF pages were also visually checked.

First-reading Bill C-81 clause54(1)(a) referred to **51(1)** in both languages. HUMA meeting124 on **8 November2018** adopted, 5–0, an English-only replacement of lines19–20 on printed page25 containing **5(1)**. The transcript identifies that amendment as **LIB-26** and explains it as a consistency amendment consequential on LIB-15. The mismatch is visible in the assented Act: English5(1), French51(1). It therefore predates consolidation and is traceable to an adopted amendment, rather than merely a current website typo.

The original target is substantively supported, not just numerically extant. Section51(1) creates the initial telecommunications accessibility-plan obligation and expressly uses a date fixed under54(1). French54(1)(a) supplies the reciprocal date-setting reference. Parallel grants45(1)(a)→42(1) and63(1)(a)→60(1) follow the same initial-plan pattern. Section5, in both the original bill and current Act, is instead an unsplit purpose section with lettered paragraphs; there is no numbered subsection5(1).

**Implicit-subsection counterargument:** Interpretation Act ss40–41 govern amended citations and reference scope but supply no rule automatically turning this unsplit section into a numbered5(1). More decisively, even assuming a permissive citation convention that treats the whole of s5 as “5(1),” it still reaches the general purpose clause rather than the entity-specific initial-plan date mechanism. That does not erase the regression from the original matching51(1) reference.

**Operational counterargument:** French is equally authoritative under Official Languages Act s13, and the surrounding scheme strongly supports the51(1) reading. Moreover, CRTC SOR/2021-160 s19 expressly fixes dates for ACA51(1), while ACA51(1) points back to54(1). This is concrete evidence of the intended scheme being implemented, not evidence of an unusable deadline system. No adjudication invalidating those deadlines was established in this review. The safe claim is that amendment linting could have identified the introduced broken English reference and bilingual mismatch before Royal Assent; actual noncompliance, lost rights, invalid regulations and novelty are not proved.

Primary sources and locators:

- First reading,20 June2018, clause54(1)(a), printed page25: https://www.parl.ca/DocumentViewer/en/42-1/bill/C-81/first-reading
- HUMA minutes, “On Clause54”: https://www.ourcommons.ca/DocumentViewer/en/42-1/HUMA/meeting-124/minutes
- HUMA evidence, LIB-26: https://www.ourcommons.ca/DocumentViewer/en/42-1/HUMA/meeting-124/evidence
- Assented publication, printed page27: https://laws-lois.justice.gc.ca/PDF/2019_10.pdf
- Current English54: https://laws-lois.justice.gc.ca/eng/acts/A-0.6/section-54.html
- Current French54: https://laws-lois.justice.gc.ca/fra/lois/A-0.6/section-54.html
- Implementation dates: https://laws-lois.justice.gc.ca/eng/regulations/SOR-2021-160/section-19.html
- Reference rules: https://laws-lois.justice.gc.ca/eng/acts/I-21/section-41.html
- Equal authority: https://laws-lois.justice.gc.ca/eng/acts/O-3.01/section-13.html

The existing `semantic_review/bilingual/accessible-*` evidence bundle contains the inspected original files and page images. Frozen nodes checked include English22 (s5),230 (s51(1)),258 (s54(1)(a)); French814882,815090,815118; and English648709 (regulation s19). No new legal-outcome model or additional finding count is asserted by this review.

## Income Tax Act 112(2.4)(b)(i): independent conditional-predicate review

**Conclusion: the distinct references can produce different literal exception predicates in a coherent, narrowly stipulated two-corporation example. This does not establish a lawful tax saving, a language-election right, or a novel discovery.** I checked the frozen bilingual112(2.4),112(2.5),112(2.9),251(1),(2),(5) and245, read the proposed `Tax112Model.lean`, and visually inspected the saved 1991 and 1994 enacted page images. Both images show English 251(5)(b) and French 251(1)b). The earliest enacted occurrence verified by the package is 1991; neither this review nor that observation establishes the first-ever introduction if an earlier enactment has not been checked.

**Relatedness is not interchangeable with non-arm's-length dealing.** Section 251(2) defines the relevant relatedness relationships. Paragraph 251(5)(b) supplies option/control deeming for that subsection. Paragraph 251(1)(a) makes related persons non-arm's-length, but does not establish the converse. The current 251(1)(b) personal-trust rule supplies non-arm's-length treatment rather than the selected corporate-relatedness rule. In the modeled two-company situation with no personal trust, omitting 251(1)(b) therefore does not remove the option-based relationship; omitting 251(5)(b) does. This is a substantive target difference, not simply two citations for the same predicate.

**The option-only control example is conditionally coherent.** The simple case must mean an unconditional option over all 100 **existing** shares carrying the votes to elect the board, held by one corporate person before issuance of the subject share, with no actual share ownership, other relationship, or special constating/unanimous-shareholder restriction on control. The CRA's current published Folio S1-F5-C1, paragraphs 1.17, 1.19, 1.25 and 1.29, supports the corporate-person/control chain and expressly recognizes that actual and option-deemed control can coexist in different hands. The existing owner's actual control therefore does not itself defeat the selected option witness. The death/bankruptcy/permanent-disability exception must be absent, as modeled.

**Critical purpose qualification:** a pre-existing commercial option does not, by that description alone, prove that 112(2.9) is inapplicable. Commercial and avoidance purposes may coexist. The model's false value must stipulate the result of the complete statutory purpose assessment independently. Its true-value control correctly removes the difference. There is no logical necessity that112(2.5)'s tax-comparison condition and the absence of112(2.9)'s relationship-creation purpose contradict each other; they address different conditions. But the proof does not establish that a fully specified real transaction meets both assumptions.

The proposed model appropriately requires the 112(2.5) scope condition, a non-exempt share, relevant dividend/property/payment/series predicates, and the absence of independent denial routes under 112(2.4)(a) and (b)(ii). A false selected denial predicate is **not** proof that the deduction is allowable. Equally authoritative bilingual text must be interpreted together; an isolated French reading cannot be assumed to govern. Section 245 and other relevant anti-avoidance provisions must also be assessed on actual facts. GAAR is an additional legal gate, not a theorem that automatically repairs this drafting discrepancy or necessarily applies to every possible fact pattern.

No incorrect bounded deduction was identified in the proposed model. The requested clarifications were subsequently inspected in the model and are addressed: it now specifies existing board-election shares without special constating or unanimous-shareholder restrictions, and independently stipulates the full 112(2.9) purpose test as false without inferring that result from a commercial label. The model remains a comparison of reviewed literal predicates; its kernel proofs do not adjudicate bilingual shared meaning, actual purpose, control under unusual corporate instruments, tax liability or enforceability.

Primary sources:

- English 112: https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-112.html
- French 112: https://laws-lois.justice.gc.ca/fra/lois/I-3.3/section-112.html
- Relatedness/control rules: https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-251.html
- CRA Folio S1-F5-C1: https://www.canada.ca/en/revenue-agency/services/tax/technical-information/income-tax/income-tax-folios-index/series-1-individuals/folio-5-transfer-income-property-rights-third-parties/income-tax-folio-s1-f5-c1-related-persons-dealing-arms-length.html
- GAAR: https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-245.html
- 1991 enacted volume, c. 49, s. 84(1), printed p. 2348: https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1991-3.pdf
- 1994 revised enactment, c. 7, Schedule II, s. 84(1), printed p. 205: https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1994-1.pdf

The original files and detailed source bindings remain in the existing `semantic_review/numeric/tax112/` bundle; this review adds no independent tax-benefit calculation.
