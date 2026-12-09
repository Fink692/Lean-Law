# Numerical and formula review — controls and an unresolved edge case

Reviewed 8 December 2026. All work here is separate from the immutable v1 release.

**This review has not established a new, operative contradiction in Canadian
federal law.** It has produced a reproducible historical formula regression
case, a source-confirmed bilingual discrepancy that is excluded by an operative
suspension, and an explicitly unresolved arithmetic-domain candidate.

`verification_receipt.json` records a successful Lean 4.19.0 build of two
modules containing **19 named theorems**. The axiom audit found only `Quot.sound`
and `propext`. There are no `sorry`, `admit`, custom axioms, or `native_decide`
proofs. These are proofs about the selected models described below; their
number is not a count of legal errors.

## 1. Known historical EV-credit formula error: positive control

**Classification:** government-acknowledged historical error; corrected. This
is neither a new discovery nor an allegation of a current defective formula.

### Source and chronology

The 2017 electric-vehicle multiplier was enacted in SOR/2014-207, s.10,
introducing the selected wording of s.18.1(4) of the Passenger Automobile and
Light Truck Greenhouse Gas Emission Regulations. Its table gives a multiplier
of 2.5 for 2017 electric vehicles. The same amendment, s.12(1), restated the
credit equation in s.20(3). The official bilingual PDF visually confirms the
equation on printed page 2397 (PDF index 30); the multiplier table is on printed
page 2389 (PDF index 22). This establishes the source of the selected 2017 rule,
not the earliest possible ancestor of every related defect.

- [Original 2014 amendment, HTML](https://gazette.gc.ca/rp-pr/p2/2014/2014-10-08/html/sor-dors207-eng.html)
- [Original 2014 Gazette, PDF](https://gazette.gc.ca/rp-pr/p2/2014/2014-10-08/pdf/g2-14821.pdf)

Environment and Climate Change Canada says it knew of the multiplier error
since 2017. An interim order made on 13 October 2020 corrected the calculation;
successive orders maintained the correction. The permanent replacement is
SOR/2023-275, **s.11(6)**, adding the revised calculation in ss.20(3.3)–(3.4).
The corrected method can be elected for 2017–2021 fleets and applies to the
2022–2024 multiplier election. These sources identify the historical problem
and its correction, rather than relying on our own view of legislative intent.

- [Departmental evaluation, section 3.7.1](https://www.canada.ca/en/environment-climate-change/services/canadian-environmental-protection-act-registry/mid-term-evaluation-automobile-light-truck-emission.html)
- [2020 interim order](https://gazette.gc.ca/rp-pr/p1/2020/2020-10-31/html/notice-avis-eng.html)
- [2020 approval and explanatory note](https://gazette.gc.ca/rp-pr/p1/2020/2020-10-31/html/order-decret-eng.html)
- [2023 permanent amendment](https://gazette.gc.ca/rp-pr/p2/2023/2023-12-20/html/sor-dors275-eng.html)

### Selected model and exact witness

The old credit equation is

\[
  \mathrm{ECD}=\frac{(A-B)CD}{1{,}000{,}000}.
\]

Here `A` is the fleet standard, `B` is the fleet emission value, `C` is the
number of vehicles, and `D` is the prescribed assumed mileage. The old multiplier
affected the weighted emission average used for `B`; it did not multiply `C`
in this credit equation. The corrected method also reweights the standard and
uses `C = N_v + Σ(N_cv × M)`. Those equations and definitions are preserved in
the selected source records and the official amendment downloads.

Take a **hypothetical**, otherwise in-scope 2017 fleet of 31,250 homogeneous
electric passenger automobiles. Assume a common positive fleet standard `S`
in whole grams per mile after applicable rounding, no other elected allowances,
and no alternative N₂O/CH₄ adjustments. The zero-emission quantities in this
model follow the selected electric-vehicle rule; they do not assert zero
lifecycle emissions. The original upstream-emission caps applied through 2016
and again for 2022–2025, rather than to this 2017 example.

Multiplying every vehicle weight by 2.5 leaves an all-zero emission average at
zero and leaves the homogeneous fleet's standard unchanged. With the prescribed
195,264-mile factor, the equations become:

| Quantity | Old calculation | Corrected calculation |
|---|---:|---:|
| Physical vehicles | 31,250 | 31,250 |
| Count used in the credit equation | 31,250 | 78,125 |
| Selected fleet emission value | 0 | 0 |
| Selected fleet standard | `S` | `S` |
| Credits in megagrams | `6,102 × S` | `15,255 × S` |

Lean proves the exact numerator identities against the one-million conversion
factor, that both average denominators are positive, and that the corrected
result is exactly 2.5 times the old result and strictly larger whenever `S > 0`.
The selected count makes both credit quantities whole numbers, so the witness
does not depend on the ASTM rounding tie rule. `S` is a parameter rather than
an invented numerical footprint standard.

This illustrates a linter property: an intended multiplier should still affect
credits for a homogeneous all-electric fleet. It is a semantic regression test
grounded in a known error and its enacted correction. It does not establish
actual manufacturer losses, a new entitlement, or a failure of current law.

## 2. Trailer model-year mismatch: suspended negative control

**Classification:** source-confirmed bilingual drafting discrepancy in dormant
text; no operative compliance conflict demonstrated.

In the Heavy-duty Vehicle and Engine Greenhouse Gas Emission Regulations,
s.16.1(1)(b)(ii)(A), the English version assigns the 5.1 kg/t tire-resistance
ceiling to model year **2020**, while the French version assigns it to **2021**.
Both versions' following clause assigns 4.7 kg/t to 2021 and subsequent years.
The difference is present in the original SOR/2018-98, s.17, so it is not merely
an error introduced by our corpus parser. That amendment was registered on
16 May 2018 and came into force six months later.

- [Original English amendment](https://gazette.gc.ca/rp-pr/p2/2018/2018-05-30/html/sor-dors98-eng.html)
- [Original French amendment](https://gazette.gc.ca/rp-pr/p2/2018/2018-05-30/html/sor-dors98-fra.html)
- [English consolidated section](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2013-24/section-16.1.html)
- [French consolidated section](https://laws-lois.justice.gc.ca/fra/reglements/DORS-2013-24/section-16.1.html)

The decisive qualification comes from the current interim order. Section 25 of
the order made on **13 October 2026** excludes trailers manufactured on or
after 1 January 2020, despite the regulations. The approval was made on
23 October 2026. Its official explanatory note says successive suspensions mean
the trailer standards have never applied in Canada. The new order can expire
earlier if repealed or replaced, and otherwise has the statutory one-year limit;
this review does not assume a future renewal.

- [Operative 2026 interim order, s.25](https://gazette.gc.ca/rp-pr/p1/2026/2026-10-31/html/notice-avis-eng.html)
- [Approval and explanation of uninterrupted suspension](https://gazette.gc.ca/rp-pr/p1/2026/2026-10-31/html/order-decret-eng.html)

The Lean model checks the literal year difference against the two exact
selected source strings. A deliberately narrow conditional-ceiling model shows
why 2020 and 2021 give different raw clause coverage. It also proves that the
two French 2021 ceilings are compatible: 4.7 kg/t satisfies both. Finally, an
explicit suspension input removes any selected breach. The proof that this
override is legally applicable is **not** mechanized; it is the source-review
step documented above.

This is a useful negative control. Reporting the bilingual difference alone
as a current legal contradiction would omit the operative order. Even without
the suspension, the raw text difference would need bilingual statutory
interpretation, the vehicle definitions, measurement rules, and the exemptions
in ss.17.1–17.2 before an overall compliance conclusion.

## 3. OBPS reported-zero denominator: unresolved candidate

**Classification:** an arithmetic-domain candidate, not a confirmed legal error.

The Output-Based Pricing System Regulations, s.49(2), use `A ÷ B × 100` to
classify material discrepancies. The selected GHG provision defines `A` as the
absolute quantified overstatement or understatement and `B` as the total GHG
quantity **reported**. The production counterpart also uses reported production
as the denominator. A quantified omission alongside a report of zero creates
the formal input `A > 0`, `B = 0`.

- [Current regulations](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2019-266/FullText.html)
- [2023 amendment](https://gazette.gc.ca/rp-pr/p2/2023/2023-11-22/html/sor-dors240-eng.html)
- [Official verification guidance](https://www.canada.ca/en/environment-climate-change/services/climate-change/pricing-pollution-how-it-will-work/output-based-pricing-system/verification-guidance.html)

The model represents an exact nonnegative ratio as a numerator and a **provably
positive** denominator, returning `none` for zero. It never uses Lean's
totalized arithmetic division to invent a legal value for division by zero.
Its constructed 10,000-tonne omission / zero-reported-total example returns no
ratio. This proves a property of the partial mathematical model only.

There are material unresolved legal questions. Section 49(1)(b) incorporates
ISO verification standards; their applicable treatment of a zero reported
amount has not been established here. There may also be interpretive or
administrative conventions that supply the missing treatment. Section 13(2)
already requires identified errors to be corrected before filing if possible,
and the official guidance emphasizes correction regardless of magnitude and
the Minister's powers. Thus this is not evidence that false zero reporting is
lawful, and it is not a proved contradictory-duty finding. The candidate should
remain excluded from any public count of confirmed legal errors.

## Screening work and limits

`scan_intervals.py` read 745,790 present English body/schedule nodes from the
frozen database. The broad lexical pass matched 4,271 interval-like phrases;
its initial 1,800 inverted candidates were dominated by negation fragments,
different quantities, disjunctive exclusions, units, and flattened tables.
After checking comparator polarity, an immediate conjunction, and matching
explicit units, this pass supplied no confirmed incompatible interval.

The separate year-interval screen produced five candidates, all explained by
disjunctions or different events. These screens are intentionally narrow. They
do not prove all other provisions consistent and do not translate legal
conditions, subjects, measurement conventions, or exceptions automatically.

## Reproduction and trust boundary

From the project root:

```sh
python semantic_review/numeric/verify_models.py
```

The verifier reads the database in read-only mode, checks its SHA-256 against
the frozen v1 manifest, verifies every selected normalized fragment and its
parent XML file hash, generates typed selected-node constants, compiles the two
modules, and records every named theorem's `#print axioms` output. The receipt
also pins the downloaded official evidence and verifier/model sources.

`source_binding.json` preserves 38 selected records and document metadata.
`lean/SelectedSources.lean` is the typed representation of those selected
normalized records. The trailer recognizer accepts only two exact strings;
it is not a general language parser. The historical and OBPS models are manual
interpretations documented here. Hash correspondence, authentic-source
retrieval, XML extraction fidelity, legal applicability, and the completeness
of the interpretation are outside Lean's proof boundary.

No v1 corpus, source, model, receipt, or report was changed.
