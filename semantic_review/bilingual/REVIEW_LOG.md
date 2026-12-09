# Bilingual semantic review: disposition log

This work starts from the frozen `data/canada-final.sqlite` and official XML snapshot. It does not alter the v1 corpus, import, audit results or generated corpus proofs. The two finished dossiers here deliberately distinguish an introduced legislative drafting defect from an erroneous consolidation. Neither establishes an operative contradiction in Canadian law.

## Finished cases

| Candidate | Disposition | Why the initial claim changes after review |
|---|---|---|
| Accessible Canada Act 54(1)(a): English 5(1), French 51(1) | **Confirmed introduced drafting-reference defect** | First reading used 51(1). Official HUMA minutes trace the change to LIB-26 on 8 November 2018, adopted 5–0. It persists in the assented and current text. French, the surrounding Act and actual CRTC regulations strongly support the intended operation; no invalid-deadline claim follows. |
| Ontario Flue-Cured Tobacco Licence Charges (Interprovincial and Export) Order 4(1): English 2.5¢, French 0,0025 $ | **Confirmed consolidation discrepancy** | The current literal rates differ tenfold, but the original 1986 Gazette scan reads French **0,025 $**, agreeing with English. The first insertion of the extra zero has not been dated. The registered source's precedence over an inconsistent consolidation defeats a claim that the current PDF alone establishes two operative legal rates. |

Full evidence, hashes, limitations and reproduction commands are in [ACCESSIBLE_CANADA_REFERENCE.md](ACCESSIBLE_CANADA_REFERENCE.md) and [TOBACCO_RATE.md](TOBACCO_RATE.md). The ACA model has ten axiom-free lookup/classification proofs; the tobacco model has eleven narrow arithmetic proofs, including original-rate equality and a zero-quantity negative control. These are counts of explicit mathematical statements, not numbers of legal contradictions.

## Delegated leads and negative controls

| Candidate | Disposition in this review | Owning review |
|---|---|---|
| Heavy-duty Vehicle and Engine Greenhouse Gas Emission Regulations 16.1(1)(b)(ii)(A): trailer model years 2020/2021 | **Not an established operative contradiction** | `../numeric/` checks the enacted mismatch and successive interim suspensions; the disputed trailer standards did not take effect during the reviewed period. |
| Income Tax Act 112(2.4)(b)(i): exclusion of 251(5)(b) in English versus 251(1)b) in French | **Delegated for original-source and legal-gate review** | `../numeric/`; original enactment and later re-enactment were checked by that reviewer. Use its final dossier for the conditional option/control model and qualifications. |
| Federal Public Sector Labour Relations Act 184(1): reasonable opportunity in English versus opportunity in French | **Known judicial positive control, not a new discovery** | The official Board's 2023–2024 annual report discusses *Paterson v. PSAC*, 2023 FPSLREB 44. The review is useful as evidence that bilingual wording can matter, but this branch did not build a new model or establish a changed case outcome. [Official annual report](https://www.fpslreb-crtespf.gc.ca/en/about-us/annual-reports/2023-2024/fpslreb-ar-202324.html). |

The current Board's actual tobacco charges and the federal quota/exchange framework are reviewed separately under `../conflicts/`. Their existence or operability is not inferred from the numerical-rate calculation.

## Screening method and limits

`scan_numeric.py` pairs uniquely aligned body nodes by their document identity, citation and structural kind and compares extracted numerical tokens. The saved statistics are **5,877 paired documents**, **451,403 aligned node pairs**, **26,831 numerical-token differences**, and **78,108 non-unique alignment cases**. These are screening statistics. **26,831 is not an error count.** They are also not claims that every provision or semantic rule in the corpus was compared.

The outputs are retained as `numeric_scan_statistics.json`, `numeric_leads.jsonl` and `numeric_scan_top100.txt`. Common differences without legal significance include English numbers written as words versus French digits; cents versus dollar notation representing the same value; twelve-hour versus twenty-four-hour clock notation; French decimal and thousands separators; subsection/citation typography; and structural alignment differences where the two languages divide equivalent content differently. The heuristic also has known tokenization limits, including some leading-decimal and legacy punctuation forms.

An apparent discrepancy is promoted only after checking complete surrounding provisions, both official language texts, original enactment or amendment, and actual operation where available. The tobacco original-rate equality and trailer suspensions demonstrate why those steps matter. A literal mismatch can be real while an initial conclusion about current legal effect is wrong.

## Unpromoted leads

These references are retained for possible future investigation. They are **not findings**, have no completed legal analysis or outcome witness here, and must not be included in a published defect count:

- Canadian Human Rights Act 15(5), possible difference in recipient of a consultation report.
- Canada–Newfoundland and Labrador Atlantic Accord Implementation Act 183.04(2), and the Nova Scotia counterpart 188.04(2), possible difference in the wording of a discretionary referral and its 180-day limit.
- Canadian Vickers Dry Dock Regulations 22(3), apparent reference to subsection (1) versus (2).
- Foreign Claims (People's Republic of China) Settlement Regulations 7(3), apparent reference to subsection (2) versus (1).
- Income Tax Act 108(1.1)(b)(ii), apparent French 104(134) versus English 104(13.4), forwarded to the numeric reviewer.
- SOR/2018-69 Food and Drug Regulations amendments: a 2026 parliamentary scrutiny discussion mentions unresolved issues. This review did not establish a concrete simultaneous operative conflict.

The finished cases have been independently reviewed. Novelty remains **not established** throughout. They support a carefully bounded source audit and a real pre-enactment reference-lint demonstration, not a claim to have mechanically proved the full meaning or consistency of federal law.
