# Income Tax Act 112(2.4)(b)(i): a surviving bilingual reference discrepancy

## Finding and limits

**The English and French enacted texts point to different rules when deciding whether an investor's payment obligation qualifies for the related-corporation exception.** English omits paragraph **251(5)(b)**, which contains rules deeming control through options and similar rights. French omits paragraph **251(1)(b)**, which currently concerns non-arm's-length treatment of a taxpayer and a personal trust. In the selected two-corporation situation these are materially different tests.

This is a source-confirmed drafting discrepancy. It is present in the actual printed amending statute, not merely the XML extraction or a modern consolidation. A small, conditional Lean model demonstrates a witness where the independently read predicates differ. **It does not establish that the Act permits a tax saving, that a taxpayer may choose a language version, or that a court would apply the French words in isolation.** The bilingual interpretive problem must be resolved before drawing any conclusion about a person's liability.

The literal difference appears in the [current English provision](https://www.laws-lois.justice.gc.ca/eng/acts/I-3.3/page-85.html) and [current French provision](https://www.laws-lois.justice.gc.ca/fra/lois/i-3.3/page-85.html?wbdisable=true). The frozen official XML contains the same difference: English node **216680**, French node **1025641**, each with citation `112(2.4)(b)(i)`. The selected normalized source text, original document hashes and provenance are in `source_binding.json`.

## Enacted provenance

I obtained the annual volumes from Government of Canada Publications and inspected the actual page images as well as their OCR. The page images are saved beside the original PDFs. PDF indices below are zero based.

| Source | Location | Observed result |
|---|---|---|
| [S.C. 1991, c. 49](https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1991-3.pdf), s. 84(1) | Printed p. 2348, chapter p. 204, PDF index 213 | Replaces 112(2.4)(b)(i); English says 251(5)(b), French says 251(1)b). |
| Same Act, s. 84(5) | Printed p. 2350, chapter p. 206, PDF index 215 | Makes subsection 84(1) applicable after 17:00 Eastern Standard Time, 27 November 1986. |
| [S.C. 1994, c. 7](https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1994-1.pdf), Schedule II, s. 84(1) | Printed chapter p. 205, PDF index 304 | Revised enactment repeats both different references. |
| Same Schedule, s. 84(5) | Printed chapter p. 207, PDF index 306 | Retains the same application rule. |

The 1991 Act received assent on 17 December 1991, shown on printed p. 2145/PDF index 10. The 1994 Act received assent on 12 May 1994. Its general commencement rule is 1 March 1994, while s. 6(2) deems each schedule in force on the assent date of the corresponding original Act, subject to contrary provisions in that schedule. The 1994 revision therefore does not supply a new substantive start date for this particular rule.

The discrepancy also appears in the [official February 1991 French draft](https://publications.gc.ca/collections/collection_2016/fin/F2-91-1991-fra.pdf), clause 82(1), printed p. 158/PDF index 159. Draft numbering changed before enactment; **the enacted provision is 84(1), not 82(1)**.

The earliest enacted occurrence verified in this review is 1991. I have not inspected the original 1987 enactment of 112(2.4), so I do not claim to have proved the first-ever introduction of the wrong reference. The [Finance Department's French technical notes of 3 June 1987](https://publications.gc.ca/collections/collection_2016/fin/F34-33-1987-fra.pdf), printed pp. 61–63, explain that an option-based relationship under 251(5)b) is excluded. This supports the inference that 251(5)(b) is the intended target; explanatory notes are not themselves the enacted rule. The notes expressly state that they are informational and not an official interpretation.

## What the two targets do

[Section 251](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-251.html) separates **relatedness** from **dealing at arm's length**.

- Paragraph 251(2)(b)(i) relates a corporation to a person controlling it when it is controlled by one person. The model uses a corporate person and a simple ordinary-voting-share example.
- For the purposes of 251(2), paragraph 251(5)(b)(i) can put a person holding an option to acquire shares in the same control position as if that person already owned those shares. It includes a specific exception where exercise depends on an individual's death, bankruptcy or permanent disability.
- Paragraph 251(1)(a) says related persons are deemed not to deal at arm's length. The converse is not established by that provision.
- Paragraph 251(1)(b), the French cross-reference, currently gives a non-arm's-length rule involving a personal trust. Deleting that paragraph does not delete the option-based corporate-relatedness rule.

The [CRA's official folio S1-F5-C1](https://www.canada.ca/en/revenue-agency/services/tax/technical-information/income-tax/income-tax-folios-index/series-1-individuals/folio-5-transfer-income-property-rights-third-parties/income-tax-folio-s1-f5-c1-related-persons-dealing-arms-length.html), paragraphs 1.17, 1.19, 1.25 and 1.29, supports the selected corporation-as-person, ordinary board-election control and option-deeming interpretation. The folio explains the law but is not a substitute for it.

The model does not equate all non-arm's-length persons with related persons. It uses the specific chain **option → deemed control position → corporate relatedness**, through 251(5)(b)(i) and 251(2)(b)(i). It does not attempt to formalize every form of corporate control or every rule in 251.

## Conditional witness

The witness concerns a corporate investor and a corporate issuer immediately before the subject share is issued. Assume 100 existing ordinary voting shares whose votes elect the board, with no constating-document or unanimous-shareholder-agreement restriction on that control, and no personal trust. The investor owns none of those voting shares but has a genuine pre-existing commercial option to acquire all 100. The right is not subject to the statutory death, bankruptcy or disability exception. The corporations have no other relationship that would make them related. The later subject share can be a non-voting preferred share; the model uses the state immediately before its issuance.

Finally, assume that becoming related through the earlier commercial option did **not** have the purpose described in 112(2.9). This is an explicit conditional factual assumption, not a conclusion about an actual arrangement. It cannot be established merely by calling an option commercial: commercial and avoidance purposes can coexist. The false Boolean stands for the independently stipulated result of the full statutory purpose test.

| Selected question | English reference: omit 251(5)(b) | French reference: omit 251(1)(b) |
|---|---|---|
| Does the option-deeming rule remain available? | No | Yes |
| Does this investor become related through the selected control route? | No | Yes |
| Does the related-corporation obligation exception apply, given the stated absence of 112(2.9) purpose? | No | Yes |

This is already a material difference in the exception predicate. To propagate it to the selected 112(2.4) denial predicate, the Lean fixture additionally assumes all the following:

- A qualifying corporate dividend on a non-exempt subject share.
- The full investment-income and tax-comparison condition in 112(2.5) holds.
- The property received under 112(2.4)(b) includes the investor's income-generating payment obligation, acquired in the relevant issuance/acquisition series.
- There is no independent secured-loss undertaking satisfying 112(2.4)(a), and no reverting-income right satisfying 112(2.4)(b)(ii).

Under those assumptions the selected denial predicate is true for the English reading and false for the French reading. The model computes no tax, interest, dividend amount, loss balance or deduction amount. It is not a proposed transaction and not a full determination of whether a deduction is available. The joint assumptions define a coherent local model; no proof here establishes that a real transaction satisfying every applicable rule would realize them.

## Conditions that remove the difference

The model includes controls that are as important as its witness:

- If the 112(2.9) avoidance-purpose predicate is true, both readings deny the selected exception.
- If 112(2.5) does not apply, neither reading triggers this selected denial.
- If the companies are already related through actual ownership/control, both readings agree in the selected model.
- If there is no option, or the specified statutory contingency exception prevents option deeming, both readings agree.
- An exempt share removes this denial under both readings.
- A separate secured-loss undertaking under 112(2.4)(a) makes both readings trigger the selected denial even if their (b)(i) exception differs.

These controls prevent promotion of every textual difference into an operative contradiction. Other provisions of the Act, general anti-avoidance, the facts of a transaction and bilingual statutory interpretation may independently determine the legal result. None is resolved by this witness.

## Verification and trust boundary

Run from the project root:

```sh
python semantic_review/numeric/tax112/verify_models.py
```

The verifier uses the pinned Lean 4.19.0 toolchain and the read-only frozen database. It first checks the database against the v1 manifest, the selected text hashes and the two original XML document hashes. It generates typed selected source records, compiles those records and `Tax112Model.lean`, and audits every named theorem with `#print axioms`. It removes any old passed receipt before starting; a failure does not produce a new passed receipt.

The proof suite has 15 named declarations. Its source recognizer accepts only the exact two reviewed normalized clause strings; unfamiliar text yields `none`. The source-bound declarations show the different targets in the imported strings. The remaining declarations establish the conditional arithmetic/Boolean consequences and the controls above. See `verification_receipt.json` for actual completion status, compiler version, source hashes, evidence hashes and axiom audit. No custom axioms, admitted proofs or native-decision shortcut are used.

Python extraction and hashing are outside the Lean kernel. So are the authenticity of downloaded documents, OCR correctness and the manual legal interpretation. The scanned 1991 and 1994 pages were visually checked to avoid relying on OCR for the critical digit. Lean proves consequences of the explicitly selected model; it does not prove the intended legal meaning or a taxpayer's liability.

## Disposition

Retain as **a confirmed enacted bilingual cross-reference discrepancy with a conditional semantic witness**. It is suitable for a drafting/lint report because the two target provisions have different functions and the discrepancy survives both a replacement enactment and the current consolidation. It is unsuitable for a claim that Canadian tax law has been proved inconsistent, that a new tax loophole has been discovered, or that a quantified amount can be saved.
