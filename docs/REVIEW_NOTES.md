# Independent source review

Review date: **8 December 2026**. Corpus revision:
`855cdfc65207a6906c414e09a77d7f93267c5356`.

This was a separate source-checking pass within the project. It is not an
external professional legal review or academic validation.

This review confirms **five published anomalies** in selected candidates:
four duplicate provision designations and one pair of unequal unit thresholds.
For three cases, an original published instrument or its enacted amendment
instructions was inspected. **No case is reported as a proved contradiction in
operative Canadian law.**

The distinction matters. A duplicate label can make a citation ambiguous while
the associated requirements remain compatible. Two different lower bounds can
both be satisfied. An absent target in our index can result from scope,
commencement, history, a reserved numbering range, or our parser.

This is a purposive review, not a statistical sample of all machine findings.
The source files have different consolidation dates. The retrieval date is not
a claim that every document describes the law as of that date.

## Reproducible evidence

`results-reviewed/review.json` contains the five cases, five rejected examples,
source SHA-256 hashes, source XPath locations, full extracted node text,
bilingual comparisons, exact provenance limitations and arithmetic data.
Its node identifiers refer to `data/canada-final.sqlite`. Preliminary finding
identifiers are included as discovery provenance; reference identifiers can
change when the importer is rerun, so document, XPath and context are the
reliable identification keys.

The two original Gazette PDFs, rendered evidence pages, extracted page text and
their hashes are in `data/source/review-evidence/`. These are copies hosted by
the official Gazette site, including the reproduced original pagination.
The review does not certify copies or reconstruct every intervening amendment.

## Confirmed published anomalies

| Review | Provision | Confirmed observation | Origin evidence |
|---|---|---|---|
| CA-REVIEW-001 | Criminal Code, s. 84(1), definition *prohibited firearm* | Two different paragraph (e) entries, in both languages | S.C. 2023, c. 32, ss. 1(1) and 1(2), each instruct insertion of a different (e) after (d) |
| CA-REVIEW-002 | Electronic Payments Regulations, SOR/98-129, s. 3(b) | English list uses (iv) for two requirements; French ends with (iv), (v) | Original Gazette publication, 4 March 1998, printed p. 758 |
| CA-REVIEW-003 | Firearms Licences Regulations, SOR/98-199, s. 14(1)(b) | Both languages pair 30 mm with 1.375 inches, which equals 34.925 mm | Original Gazette publication, 15 April 1998, printed p. 1188 |
| CA-REVIEW-004 | Financial Institutions Depositors Compensation Act, s. 5(2)(b) | English list uses (ii) twice; French uses (i), (ii) | Current published consolidation verified; original introduction not established |
| CA-REVIEW-005 | New Harmonized Value-added Tax System Regulations, No. 2, s. 26, definition *motor vehicle* | Two different exclusions have paragraph label (c) | Current published consolidation verified; original introduction not established |

### 1. Criminal Code: two express insertions with the same designation

The [current definition](https://laws-lois.justice.gc.ca/eng/acts/C-46/section-84.html)
contains one paragraph (e) addressing unlawfully manufactured firearms and
another paragraph (e) addressing a different category with three subcriteria.
Both entries also occur in the French XML. They are distinct sibling
paragraphs within the same definition, not repeated labels in different
definitions.

The [royal assent version of Bill C-21](https://www.parl.ca/documentviewer/en/44-1/bill/C-21/royal-assent),
enacted as S.C. 2023, c. 32, supplies stronger provenance than a consolidation
history note: subsections 1(1) and 1(2) each direct the addition of a paragraph
(e) after paragraph (d). The downloaded annual-statute XML independently
contains those same two instructions. Subsection 1(7) gives subsection 1(1)
a 30-day commencement delay after royal assent. The consolidated nodes record
14 January 2024 and 15 December 2023 respectively.

This traces the designation collision to exact enacted amendment instructions.
It does **not** prove incompatible categories or prohibitions. The amending
statute itself disambiguates references: section 14.1 identifies the paragraph
enacted by subsection 1(1), while section 14.2 identifies the one enacted by
subsection 1(2). The review does not supply a court's construction or a complete
historical replay of the Code.

### 2. Electronic Payments Regulations: duplicate (iv) was already printed in 1998

In [section 3(b)](https://laws-lois.justice.gc.ca/eng/regulations/SOR-98-129/section-3.html),
the bank/account-identification requirement and the payment-date requirement
both carry the English label (iv). The French list has the expected sequence
(i) through (v).

The original [Canada Gazette, Part II, volume 132, number 5](https://gazette.gc.ca/rp-pr/p2/1998/1998-03-04/pdf/g2-13205.pdf)
shows exactly the same numbering on printed page 758, PDF page index 59.
The page image was inspected, so the result does not rely only on OCR or
XML markup. The instrument was registered on 23 February 1998 and published
on 4 March 1998. Those dates are different from the later XML migration date.

Both requirements are compatible: a payment instruction can include bank
details and a payment date. The confirmed defect is the repeated designation,
with potential citation ambiguity. We have not established a payment failure,
invalid regulation or judicial consequence.

### 3. Firearms Licences Regulations: the paired dimensions are unequal

[English section 14(1)(b)](https://laws-lois.justice.gc.ca/eng/regulations/SOR-98-199/section-14.html)
specifies a head image at least 30 mm long, followed by the parenthetical
quantity 1.375 inches. The
[French version](https://laws-lois.justice.gc.ca/fra/reglements/DORS-98-199/section-14.html)
contains the same quantities. The original
[Gazette of 15 April 1998](https://gazette.gc.ca/rp-pr/p2/1998/1998-04-15/pdf/g2-13208.pdf)
shows the pair in both columns on printed page 1188, PDF page index 11.
It therefore predates the amendments listed in today's section history.

The [Weights and Measures Act, Schedule II](https://laws-lois.justice.gc.ca/eng/acts/W-6/FullText.html)
defines a yard as 9,144/10,000 metre and an inch as 1/36 yard. Thus:

\[
1.375\text{ inches}=1.375\times25.4\text{ mm}=34.925\text{ mm}.
\]

A 32 mm image satisfies the literal 30 mm lower bound and fails the literal
1.375-inch lower bound. The difference is 4.925 mm. This is an exact arithmetic
witness that the two quantities, and the resulting threshold tests, differ.

The witness does not decide how the parenthetical quantity is legally
interpreted or applied. It does not make compliance impossible: an image at
least 34.925 mm satisfies both lower bounds. The classification is
**paired-unit threshold mismatch**, with legal interpretation left open.

### 4. Depositor compensation: a duplicate in a historically bounded Act

[Section 5(2)(b)](https://laws-lois.justice.gc.ca/eng/acts/F-11.4/section-5.html)
labels both amount descriptions (ii) in English. The downloaded French
counterpart labels the corresponding descriptions (i) and (ii). The official
HTML confirms the English duplication, so it is not generated by our model.

This Act addresses specified 1985 bank deposits. Its
[section 8](https://laws-lois.justice.gc.ca/eng/acts/F-11.4/section-8.html)
requires an application before 1 April 1986. Current inclusion in a consolidated
collection does not imply a new present-day right to apply.

The original instrument is identified as S.C. 1985, c. 51, assented to on
20 December 1985. An original enacted copy of section 5 was not recovered
during this review. Accordingly the introducing source is recorded as
`NOT_ESTABLISHED`; the original chapter citation alone is not causal proof.
The XML start date of 31 December 2002 is not treated as the date when the
numbering arose.

### 5. Tax-system regulations: duplicate labels in one exclusion list

In [section 26](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2010-151/section-26.html),
the definition of *motor vehicle* applies to the relevant Part. Its all-terrain
vehicle exclusion and electrically propelled wheelchair exclusion are both
labelled (c), followed by the remaining exclusions. The downloaded XML and
official HTML agree.

The exclusions are compatible. This is a local designation ambiguity, not a
contradiction between a general inclusion rule and its stated exceptions.
Section history lists SOR/2012-191, s. 27, and SOR/2013-44, s. 28, but those
citations do not themselves identify which text introduced this particular
duplicate. No causal conclusion is drawn from the 8 March 2013 XML date, and
no current taxpayer consequence is asserted.

## Rejected missing-target examples

These examples were selected from the preliminary audit to improve the
resolver. They are **not confirmed legal defects** and must not be added to
a count of drafting errors.

| Preliminary candidate | Source evidence | Review conclusion |
|---|---|---|
| CRTC Act, s. 13(1.1), alleged missing local s. 86 | The sentence expressly says s. 86 of the *Online News Act*; target O-9.3 has s. 86 | XML `XRefInternal` did not justify local-law scope |
| Tax Court of Canada Act, s. 18.29(3)(a), alleged missing local s. 56/58 | The sentence names the *Softwood Lumber Products Export Charge Act, 2006*, whose sections exist | Same external-law scope error |
| Transportation of Dangerous Goods Regulations, definition of sheltered waters voyage, alleged missing local s. 1 | The definition expressly adopts s. 1 of the *Vessel Safety Certificates Regulations*, SOR/2021-135 | Same external-law scope error |
| Softwood Lumber Products Export Charge Act, references to s. 10 | Source label is `*10`; the asterisk links to commencement material | Normalize the note marker, then review commencement separately |
| SOR/2020-216, apparent reference to 322 | XPath is within `Body/Reserved/Emphasis/XRefInternal` | A reserved-number range is not an operative demand for that section to exist |

The first example can be checked directly in the
[official CRTC Act section](https://laws-lois.justice.gc.ca/eng/acts/C-22/section-13.html).
The machine record retains exact source contexts and verified target-node
locations for the other examples.

Two additional designation collisions were deliberately left outside the five
confirmed cases. National Defence Act s. 202.25 contains repeated subsection
(1.1) text with coordinating-amendment annotations; interpreting those entries
requires amendment and commencement analysis. National Security and Intelligence
Review Agency Act XML contains two sections labelled 15.1, but the official
single-section URL exposes only one, and original-amendment review was not
completed. Neither is reported as a proved legal contradiction.

## What this review establishes

The positive cases have source-level evidence, and three have exact original
publication or insertion-instruction provenance. The negative cases show why
machine findings must be tested against scope and source structure. These
results support a reproducible legislative linter with reviewable evidence.
They do not establish that all Canadian law has been translated into legal
semantics or that every candidate represents an error introduced by a known
amendment.
