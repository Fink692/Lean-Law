# Canadian federal law: corpus, checks and reviewed findings

Snapshot retrieved **2026-12-08**. Source revision: [855cdfc65207a6906c414e09a77d7f93267c5356](https://github.com/justicecanada/laws-lois-xml/tree/855cdfc65207a6906c414e09a77d7f93267c5356).

Built a reproducible bilingual federal corpus, a structural reference checker, a bill-amendment linter, and a verified finite-model logic engine. **5 published numbering or measurement anomalies were checked against official sources; 3 have inspected original publication or introducing text.** These observations do not establish contradictory legal duties. Confirmed legal contradictions: **0**.

## What the counts mean

| Measure | Count | Meaning |
| --- | ---: | --- |
| Distinct instruments | 5,877 | 973 Acts, 4,901 regulatory instruments, 3 constitutional texts; includes retained repealed material. |
| Language documents | 11,754 | 5,877 English plus 5,877 French versions. |
| English main-body section records | 122,347 | Includes repealed-range placeholders and not-in-force material; French main-body count is 122,341. |
| All section records | 266,780 | Both languages and every imported context, including schedules, quoted amendments and related provisions. |
| Structural records | 1,622,594 | Includes sections, subsections, paragraphs, definitions, schedules, document roots and other supported structures. |
| Extracted reference records | 451,066 | Includes markup and lexical candidates, both languages, unresolved and nonoperative contexts. |
| Passages flagged for semantic review | 434,440 | Pattern matches and definitions, not formally translated legal rules. |
| Machine review candidates | 4,921 | Potential source/model issues; this is not an error count. |

The body-section record total across both languages is 244,688; 207,100 are marked present or present in consolidation. A repealed range can be one record. Those labels do not settle every commencement question. Currency dates vary by source file. The retrieved repository snapshot is not a guarantee that every document is current on the retrieval date.

## Five source-reviewed cases

### 1. Two paragraph (e) insertions in the prohibited firearm definition

**Criminal Code, s. 84(1), definition prohibited firearm / arme à feu prohibée.** Two distinct sibling paragraphs carry designation (e) in the same definition in both language versions. Annual statute S.C. 2023, c. 32 subsections 1(1) and 1(2) each expressly direct insertion of a paragraph (e) after paragraph (d).

**Origin:** Introducing text inspected: S.C. 2023, c. 32, 1(1), 1(2); royal assent 2023-12-15.

**Limit:** The categories can coexist. This establishes a designation collision and its two insertion instructions, not inconsistent prohibitions or invalidity. Sections 14.1 and 14.2 of the amending statute explicitly disambiguate the two paragraphs by their enacting subsection. No court construction or full amendment replay is supplied.

[Source 1](https://laws-lois.justice.gc.ca/eng/acts/C-46/section-84.html) · [Source 2](https://laws-lois.justice.gc.ca/fra/lois/C-46/section-84.html) · [Source 3](https://www.parl.ca/documentviewer/en/44-1/bill/C-21/royal-assent)

### 2. Electronic payment instruction requirements repeat subparagraph (iv)

**Electronic Payments Regulations, SOR/98-129, s. 3(b).** The English list labels both bank/account identification and payment date as (iv). The original published Gazette page also visibly labels both (iv), so this is not created by our XML importer.

**Origin:** Original publication inspected: SOR/98-129, Canada Gazette 1998-03-04, printed page 758.

**Limit:** Both data requirements can be met at once. The confirmed issue is duplicate citation designation. French uses (iv) then (v). No invalidity, rejected payment or enforcement consequence is inferred.

[Source 1](https://laws-lois.justice.gc.ca/eng/regulations/SOR-98-129/section-3.html) · [Source 2](https://laws-lois.justice.gc.ca/fra/reglements/DORS-98-129/section-3.html) · [Source 3](https://gazette.gc.ca/rp-pr/p2/1998/1998-03-04/pdf/g2-13205.pdf)

### 3. Photograph minimum is expressed by unequal metric and imperial quantities

**Firearms Licences Regulations, SOR/98-199, s. 14(1)(b).** Both languages pair a 30 mm minimum with a parenthetical 1.375-inch quantity. The exact conversion gives 34.925 mm. The same pair is visible in the original 1998 Gazette publication.

**Origin:** Original publication inspected: SOR/98-199, Canada Gazette 1998-04-15, printed page 1188.

**Limit:** The arithmetic establishes unequal thresholds if each quantity is read literally. It does not decide the legal effect of the parenthesis, the applicable interpretation or administrative practice. Requiring both lower bounds is satisfiable; this is not an unsatisfiable pair of duties.

[Source 1](https://laws-lois.justice.gc.ca/eng/regulations/SOR-98-199/section-14.html) · [Source 2](https://laws-lois.justice.gc.ca/fra/reglements/DORS-98-199/section-14.html) · [Source 3](https://gazette.gc.ca/rp-pr/p2/1998/1998-04-15/pdf/g2-13208.pdf) · [Source 4](https://laws-lois.justice.gc.ca/eng/acts/W-6/FullText.html)

### 4. Depositor compensation court-application list repeats subparagraph (ii)

**Financial Institutions Depositors Compensation Act, S.C. 1985, c. 51, s. 5(2)(b).** The English version gives both amount descriptions designation (ii). The French counterpart labels the corresponding two descriptions (i) and (ii). Live Justice HTML and downloaded XML agree on the English duplicate.

**Origin:** Introduction not established. Recorded history alone does not identify the introducing amendment.

**Limit:** This is a numbering anomaly, not contradictory amounts. The Act concerns specified 1985 bank deposits, and s. 8 requires applications before 1986-04-01; current presence in a consolidation does not establish a new contemporary entitlement. An original 1985 print or original bill was not recovered, so the point of introduction is not established.

[Source 1](https://laws-lois.justice.gc.ca/eng/acts/F-11.4/section-5.html) · [Source 2](https://laws-lois.justice.gc.ca/fra/lois/F-11.4/section-5.html)

### 5. Motor-vehicle exclusions repeat paragraph (c)

**New Harmonized Value-added Tax System Regulations, No. 2, SOR/2010-151, s. 26, definition motor vehicle.** The same exclusion list designates both the all-terrain-vehicle exclusion and the electrically propelled wheelchair exclusion (c). Downloaded XML and live Justice HTML agree.

**Origin:** Introduction not established. Recorded history alone does not identify the introducing amendment.

**Limit:** Both exclusions can apply without a logical contradiction. This is an ambiguous designation within a Part-specific definition, not a general conflict in the treatment of vehicles. No present taxpayer consequence is inferred.

[Source 1](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2010-151/section-26.html)

## What Lean verifies

The core receipt records **28 checked declarations** using Lean (version 4.19.0, x86_64-unknown-linux-gnu, commit 6caaee842e94, Release). The proofs establish soundness and completeness for the explicit finite obligation/prohibition model, sound diagnostic witnesses, integer-interval checks, and structural bounds. Synthetic regressions and a narrow Constitution Act, 1982 section 4 model are included. Counts of proof declarations are separate from counts of laws.

A separate source-hash-bound arithmetic receipt records **four additional checked declarations**: 1.375 inches equals 34.925 mm; the printed thresholds differ; 32 mm meets one but not the other; and both lower bounds are jointly satisfiable. These prove arithmetic, not which threshold legally controls. [Arithmetic receipt](../lean/verification/reviewed-arithmetic-receipt.json).

A further source-bound receipt records **five duplicate-record witnesses across four reviewed numbering cases**, using actual imported node constants. The Criminal Code contributes English and French witnesses. These are facts about repeated designations in the encoded source, not proofs of contradictory legal obligations. [Duplicate-record receipt](../lean/verification/reviewed-designations-receipt.json).

The separate corpus receipt records **4,794/4,794 generated modules checked**, covering 11,754 language documents, 1,622,594 structural nodes and 451,066 reference records. It records 144,527 explicit-reference target certificates and 138,914 inferred-reference certificates. These check imported record identity/bounds; inferred legal scope remains an assumption.

The trusted boundary includes official source selection, extraction, scope resolution, formal modeling and compilation/runtime assumptions. Lean does not prove that natural-language law was translated faithfully. Unsatisfiable model assumptions are reported separately; they cannot be read as a useful consistency result. No entire-corpus legal semantics, judicial interpretation, bilingual equivalence or blanket legal validity has been proved.

## Bill lint and reproducibility

The linter runs on a containing-section projection of all 11,754 language documents: 244,682 section identifiers and 133,360 supported reference edges. Its 11,754 document-level sentinels are bookkeeping records, not additional sections. A synthetic bilingual repeal of Access to Information Act section 3 creates **19 newly unresolved citations**; explicit renumbering and corresponding citation repairs leave **0**. Historic Bill C-213 (first reading, 2016-01-28), replayed as a bilingual voting-age section replacement against this later snapshot, introduces **0** missing targets. This is not an introduction-date replay or a legal-validity result.

The projection omits unresolved/inferred references, unsupported schedule contexts and ambiguous containing-section labels. It cannot detect paragraph removals inside a surviving section or changes of meaning behind an unchanged section number. Invalid amendment operations roll back the dry run. [Projection coverage](../examples/bills/full_snapshot_projection_coverage.json).

```sh
python -m canadalaw.report --project .
python -m unittest discover -s tests -v
python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json
cd lean
python verify.py
```

Full import/audit commands and corpus proof verification are documented in the project README. The HTML explorer works offline. Relative evidence links use the accompanying project folder; official publication links need a connection.

## What remains unfinished

Full semantic translation and expert validation; complete historical amendment replay; automatic interpretation of arbitrary bills; provincial, territorial, municipal, Indigenous and case law; complete schedule/table reference resolution; and a reliable determination of the legal consequence of each candidate. The selected reviews do not estimate the automatic checker's precision. Source dates and historical notes are not treated as introducing-law proof.

## Evidence files

[Interactive explorer](CANADA_LAW_EXPLORER.html) · [Statistics](statistics.json) · [Candidates CSV](findings.csv) · [Full candidate evidence](findings.jsonl) · [Source review](../results-reviewed/review.json) · [Core receipt](../lean/verification/receipt.json)

Official corpus instructions: https://laws.justice.gc.ca/eng/FAQ/index.html. Constitutional source: https://laws.justice.gc.ca/eng/Const/FullText.html. Bill source: https://www.parl.ca/DocumentViewer/en/42-1/bill/C-213/first-reading.
