# Canadian federal law: substantive findings and a bill-lint demonstration

**Review date: 8 December 2026.** This is an addendum to the frozen Canadian
federal corpus project. The v1 sources, database, generated Lean corpus and
receipts were left unchanged.

## What now stands up to scrutiny

The strongest practical finding is an acknowledged gap between an optional
survivor-pension provision and the procedure needed to use it. The clearest
pre-enactment example is a committee amendment that changed a valid reference
to the wrong target before Royal Assent. A tax reference differs between
languages even in original enacted publications. A tenfold fee discrepancy
turned out to be an error in the consolidation, with the original Gazette
providing the disconfirming evidence.

These results support a Canadian research prototype with reproducible checks,
source traces and carefully bounded semantic models. They do not establish
that all Canadian law has been semantically formalised, that every candidate
is a legal error, or that a novel operative legal contradiction has been proved.

| Case | Established result | Classification and limits |
| --- | --- | --- |
| Optional public-service survivor pension | A qualifying common-law relationship is included by PSSA s.13.1, while the operational evidence rules require an actual marriage. Treasury Board acknowledges the missing implementation. | Known, current implementation gap; no individual benefits decision or constitutional ruling. |
| Accessible Canada Act | An English-only C-81 committee amendment changed `51(1)` to `5(1)` in the deadline-setting provision; the error reached the assented Act and remains in current English text. | Confirmed drafting-reference regression with a precise parliamentary trace; no finding that existing deadlines are invalid. |
| Income Tax Act | English s. 112(2.4)(b)(i) excludes `251(5)(b)` when testing a corporate relationship; French excludes `251(1)b)`. Original enacted publications contain the difference. | Confirmed enacted bilingual reference discrepancy; any modeled predicate divergence is conditional, not an established tax-saving opportunity. |
| Ontario tobacco charge | Current English and French consolidated rates differ tenfold; original Gazette rates agree. | Confirmed consolidation discrepancy; the original disconfirms an enacted tenfold rate conflict. |
| Crown property leases | Treasury Board says the 2009 leasing amendment lacks a corresponding regulatory route, requiring individual GIC approval for affected corporations. | Known implementation/approval burden; statutory powers and exemptions remain relevant. |
| Historical EV credits | The old all-electric-fleet calculation did not deliver the intended multiplier benefit; an official correction supplies a reproducible regression case. | Known historical error, corrected; not a current defect or a new discovery. |

## 1. A common-law pension option whose procedure requires marriage evidence

[PSSA s.13.1](https://laws-lois.justice.gc.ca/eng/acts/P-36/section-13.1.html)
allows an eligible contributor to elect a reduction of their own annuity or
annual allowance so that an otherwise ineligible spouse or common-law partner
can receive an allowance after death. The statutory relationship condition
expressly includes at least a year of conjugal cohabitation. The election is
subject to the regulations.

The [regulations, ss.62–67](https://laws-lois.justice.gc.ca/eng/regulations/C.R.C.,_c._1358/FullText.html)
still require a marriage date and evidence of marriage. Their alternative to a
missing civil certificate also establishes an actual marriage: it requires
declarations and evidence concerning the marriage or ceremony. Section 67
makes an election considered not made if the required documents are not
submitted within the prescribed period.

The constructed case is a contributor whose relationship began after both
retirement and entitlement to the annuity/allowance, who has cohabited with
the partner for the required period, has not married that partner, has no
ordinary survivor-benefit route in the stipulated circumstances, and has not
resumed contributions. A truthful application cannot establish a marriage
that never occurred.

This is supported by more than our reading. Treasury Board's
[Red Tape Review Progress Report](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/red-tape-review-progress-report.html)
explicitly acknowledges that the optional survivor benefit cannot currently
be operationalized for a post-retirement common-law relationship. Its
[2026–2028 plan](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html)
still describes the supporting regulations as missing.

### The amendment and the elapsed time

The change was **enacted in 2000**, in S.C. 2000, c. 12, s. 275, and **came into
force on 1 January 2012** under SI/2011-118. Those are different dates. The
original [assented Act](https://www.parl.ca/Content/Bills/362/Government/C-23/C-23_4/C-23_4.pdf#page=132)
and [commencement order](https://gazette.gc.ca/rp-pr/p2/2012/2012-01-04/html/si-tr118-eng.html)
provide the trace. As of this review, commencement was almost fifteen years
ago. No number of affected people or monetary loss is inferred from that fact.

### What the executable check does

The model enumerates four relationship classes. Its earlier marriage-only
relationship branch has no mismatch with the marriage-evidence gate. Adding
the qualifying unmarried common-law branch produces one blocked **class**.
An explicitly hypothetical common-law evidence alternative removes that
particular mismatch, while under-one-year and unrelated cases remain excluded.

That is a semantic bill-lint example: when a bill adds an eligible class, check
whether the procedures still make that class impossible to process. It is not
a full replacement regulatory scheme. Election timing, benefit calculations,
relationship breakdown and adjudication require further provisions.

The review considered Regulation 59's incorporation of the statutory spouse
definition, the lost-certificate alternative, ordinary survivor benefits,
deeming provisions, resumed contributions and late-election exceptions. The
finding concerns marriage evidence, not the word “spouse” by itself. Courts
may supply remedies or interpretations outside this bounded model.

Detailed source bindings and proof: `root/pension_elections/REVIEW.md` and
`PensionElection.lean`. Independent challenge: `conflicts/PEER_REVIEW.md`.

## 2. A committee amendment broke a reference before enactment

The *Accessible Canada Act* gives the CRTC authority to fix the starting day
for the one-year initial accessibility-plan period. In
[Bill C-81 as first read](https://www.parl.ca/Content/Bills/421/Government/C-81/C-81_1/C-81_1.PDF#page=37), clause 54(1)(a)
referred to **51(1)**. That is the provision imposing the initial-plan
obligation on telecommunications entities.

On **8 November 2018**, HUMA committee considered an English-only amendment
to clause 54. The [official minutes](https://www.ourcommons.ca/DocumentViewer/en/42-1/HUMA/meeting-124/minutes)
record replacement wording containing **5(1)** and adoption by **5 votes to
0**. The [accompanying transcript](https://www.ourcommons.ca/documentviewer/en/42-1/HUMA/meeting-124/evidence)
identifies the amendment as **LIB-26**. The changed reference survives in the
[assented publication](https://www.parl.ca/Content/Bills/421/Government/C-81/C-81_4/C-81_4.PDF#page=39) and
[current English s.54(1)(a)](https://laws-lois.justice.gc.ca/eng/acts/A-0.6/section-54.html).
The [French version](https://laws-lois.justice.gc.ca/fra/lois/A-0.6/section-54.html)
still refers to 51(1).

The original target is supported by the surrounding mechanism, not only by
numerical similarity. Section 51(1) sends the entity-specific starting date
back to regulations under 54(1). Section 5 is the Act's general purpose clause,
with lettered paragraphs and no numbered subsection 5(1). Even informally
treating an unsplit section as subsection (1) would reach the wrong subject.

The proof checks the reviewed historical target index, every numbered
subsection in the pinned current English/French Act indices, and a small
manually classified subject table. The selected original pointer resolves;
the amended pointer fails; a hypothetical single-digit restoration resolves
and agrees with French.

This example directly supports checking an amendment before a bill passes.
It does **not** establish that accessibility obligations disappeared. The
French text and reciprocal statutory references support the intended reading;
the [CRTC reporting regulations, SOR/2021-160, s. 19](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2021-160/section-19.html)
expressly set dates for 51(1). No finding here declares those regulations or
deadlines invalid.

Detailed dossier: `bilingual/ACCESSIBLE_CANADA_REFERENCE.md`.

## 3. The tax provision points to different legal tests in each language

The discrepancy in
[Income Tax Act s. 112(2.4)(b)(i)](https://www.laws-lois.justice.gc.ca/eng/acts/I-3.3/page-85.html)
is especially worth separating from an ordinary missing-target check: **both
referenced provisions exist**, but they do different work.

| Text | Provision excluded for the selected corporate-relationship test | Current subject of that provision |
| --- | --- | --- |
| English | 251(5)(b) | Deemed control through specified contractual/equitable rights, including options over shares. |
| French | 251(1)b) | A non-arm's-length rule concerning a taxpayer and a personal trust. |

The [current section 251](https://laws-lois.justice.gc.ca/eng/acts/I-3.3/section-251.html)
provides those subjects. “Related” and “not dealing at arm's length” are not
interchangeable concepts. Removing the personal-trust rule does not, for an
ordinary pair of corporations, switch off the options-based control rule.

The [French text](https://www.laws-lois.justice.gc.ca/fra/lois/i-3.3/page-85.html?wbdisable=true)
supplies the other side of the comparison. Original printed Acts confirm that
the reference difference predates the current consolidation:
[1991, c. 49, s. 84(1)](https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1991-3.pdf#page=214),
printed p. 2348, and the
[1994, c. 7, Schedule II, s. 84(1)](https://publications.gc.ca/collections/collection_2014/lois-statutes/YX2-1994-1.pdf#page=305)
revised enactment, printed p. 205, contain it side by side. The evidence bundle retains the official PDFs and inspected
page images. This is stronger provenance than a comparison of downloaded
current webpages alone.

The bounded model isolates a corporate relationship arising only through the
selected options/control deeming rule. Any difference at that predicate is
conditional on the other statutory gates. In particular, **s. 112(2.5)** limits
the application of 2.4, and **s. 112(2.9)** overrides a relationship established
for the specified avoidance purpose. Bilingual interpretation, other
anti-avoidance rules, factual characterization and the rest of the dividend
regime remain necessary to determine an actual tax result.

Accordingly, this review establishes a source discrepancy and a conditional
semantic question. It does not assert a lawful tax-saving strategy, a refund,
a specific loss to the government, or first discovery of a loophole.

The full tax dossier and source-bound model are under `numeric/tax112/`.

## 4. A tenfold fee discrepancy—and why the original changes the conclusion

In SOR/86-239, s. 4(1), the current
[official bilingual consolidation](https://laws-lois.justice.gc.ca/PDF/SOR-86-239.pdf#page=6)
prints **2.5 cents** per pound in English and **$0.0025** in French. Decimal
commas do not explain the difference: those amounts are $0.025 and $0.0025.
For exactly 1,000 chargeable whole-pound units, the printed rates yield $25
and $2.50.

The [original Gazette of 19 March 1986](https://data2.archives.ca/obj/001060x/f2/cgc_p2-0_v120_n006_t000_000_19860319_p00000.pdf#page=6)
shows **$0.025 in French**, agreeing with English. Its scanned image is the
decisive source; the embedded OCR misreads the number. The exact date on which
the extra zero entered the consolidation was not established.

The [Legislation Revision and Consolidation Act, s. 31(3)](https://laws-lois.justice.gc.ca/eng/acts/S-20/section-31.html)
provides for registered original regulations/amendments to prevail over an
inconsistent consolidation. We inspected the official Gazette publication,
not a separately certified Privy Council copy. The resulting finding is a
**consolidation discrepancy**, not proof that the enacted versions charged
different amounts or that anyone may pay one-tenth.

The arithmetic model proves both the current tenfold difference and the
original equality. The original is therefore an explicit negative control.
Current collection, Board instruments and transaction-specific application
were not established. Details: `bilingual/TOBACCO_RATE.md`.

## 5. Other substantive checks and why some candidates were rejected

### Crown leases: a missing routine authorization route

Treasury Board's 2026–2028 plan attributes an approval burden to the 2009
addition of leases to FAA99 without aligned regulations. It identifies 27
agent Crown corporations needing individual GIC approval for leases,
regardless of value. The introducing provision is S.C. 2009, c. 2, s. 370.

The bounded model uses personal property within the s.4 regulatory class.
A stipulated qualifying $1 disposition has a route; an otherwise matching
lease does not. Specific statutory authority, exemptions and valid GIC
approval are preserved as alternatives. An invented low-value amendment
demonstrates the repair of that gate only. There is no allegation that any
particular corporation made an unlawful lease. Details:
`root/crown_leases/REVIEW.md`.

### EV credits: a corrected historical formula as a positive control

Environment and Climate Change Canada
[acknowledged a multiplier error](https://www.canada.ca/en/environment-climate-change/services/canadian-environmental-protection-act-registry/mid-term-evaluation-automobile-light-truck-emission.html)
in emissions-credit calculations. Reweighting an all-zero electric-vehicle
emissions average still gives zero; that alone cannot supply the intended
extra credit in a formula whose vehicle-count term is unchanged. The
[2023 permanent correction](https://gazette.gc.ca/rp-pr/p2/2023/2023-12-20/html/sor-dors275-eng.html)
follows interim corrections beginning in 2020.

An exact hypothetical 2017 fleet produces credits proportional to 6,102 × S
before and 15,255 × S after the selected correction: a 2.5× change for positive
standard S. Carefully chosen fleet size avoids credit-rounding ambiguity.
This is a known corrected error, not a claim against a present manufacturer
or a current defective formula. Details: `numeric/REVIEW.md`.

### Excluded from confirmed-current-error claims

- **Trailer standards:** an enacted English 2020 / French 2021 model-year
  discrepancy was confirmed, but successive interim orders suspended the
  trailer standards. The
  [2026 official explanation](https://gazette.gc.ca/rp-pr/p1/2026/2026-10-31/html/order-decret-eng.html)
  says they have never applied in Canada. The model includes that override.
- **OBPS materiality:** a report-of-zero denominator creates an undefined
  ratio in a partial arithmetic model. Incorporated verification standards
  and legal treatment remain unresolved. Existing correction obligations
  prevent treating this as permission to report false quantities.
- **Tobacco quotas/exchanges:** old federal requirements and modern Ontario
  licensing warranted investigation, but actual Board instruments and
  transaction facts were not established. No operative conflict is claimed.
- **Judicial examples:** *Daoust*, *Whaling* and *Thibodeau* are retained as
  known historical or interpretive controls. A resolved or reconciled case
  is not relabelled as a newly found current defect.

## Method, verification and claim limits

The original project supplies a pinned federal corpus and structural checks.
This pass added a bilingual numeric screen over 451,403 uniquely aligned node
pairs, a numerical/interval screen, original-source tracing, selected semantic
models, and independent challenges to the strongest candidates. The numeric
screen's 26,831 token differences include formatting, equivalent wording,
different structural divisions and many false positives. They are **not**
26,831 legal errors or 26,831 semantically reviewed findings.

The final full verification passed **75 named theorems across eight Lean
modules**, together with the retained-source and selected frozen-database
comparisons. Of those theorems, **61 have no axiom dependencies**; the others
use only Lean's standard `Quot.sound` and/or `propext` foundations. The proof
inventory and compilation results are recorded in `VERIFICATION.json`.
Each named theorem has a printed axiom inventory. The
release rejects proof holes and custom unreviewed axioms. The permitted
standard foundation names are recorded explicitly; an axiom-free theorem
count is separate from the total. A theorem count is never a legal-error count.

The kernel establishes consequences of the supplied definitions and data.
The following remain outside its assurance boundary: authentic-source
selection, faithful extraction and translation, correct interpretation,
complete identification of exceptions, operative status, real-world facts,
judicial remedies, and novelty. The formal models expose those assumptions
instead of treating compilation as proof of legal meaning.

### Reproduce

Use **Lean 4.19.0**. With the previously saved v1 project/data restored and this
addendum under its `semantic_review` directory:

```sh
python semantic_review/verify_review.py --lean /path/to/lean-4.19.0-linux/bin/lean
```

To compile the retained models without the separate large corpus:

```sh
python semantic_review/verify_review.py --models-only --lean /path/to/lean-4.19.0-linux/bin/lean
```

The second mode does not perform the full frozen-database comparisons. The
receipt states its mode. All files shipped in the addendum are inventoried by
SHA-256 in `BUNDLE_MANIFEST.json`; the ZIP checksum is recorded separately.

## Credit and public wording

The Canadian follow-up was inspired by **Alan Yahya and Lexifina's**
[US federal-law project](https://lexifina.com/blog/logical-errors-in-us-law),
dated 5 December 2026. Credit Treasury Board for its prior identification of
the pension/lease gaps and ECCC for the known emissions-formula correction.
See `CREDITS.md` for source and proof-assistant attribution.

The evidence supports a public account of a prototype that found and traced
specific discrepancies, reproduced known substantive failures, and checked
bounded corrections. It does not support announcing that all Canadian law is
formally verified, that the large screening counts are proven bugs, or that
the tax or accessibility findings establish a legal escape route. A source-
linked draft post is supplied separately; nothing has been published.
