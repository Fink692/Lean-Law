# Accessible Canada Act: a committee amendment broke a valid reference

**Finding:** English paragraph 54(1)(a) of the *Accessible Canada Act* refers to numbered subsection **5(1)**. The Act has no numbered subsection 5(1). French paragraph 54(1)(a) refers to **51(1)**, the initial accessibility-plan obligation for telecommunications entities. The original bill also used 51(1) in English. A specific, adopted committee amendment changed the English reference to 5(1), and that text survived royal assent and remains in the official consolidation reviewed on 8 December 2026.

**Classification:** confirmed introduced drafting-reference defect, with a reproducible historical amendment test. **No operative legal contradiction, invalid regulation, missed obligation, actual financial loss, or novelty is established.** French, the surrounding Act and the CRTC's actual regulations provide strong evidence for the intended operation.

## Why the reference matters

Section 51(1) requires a regulated Canadian carrier or telecommunications service provider to prepare and publish an accessibility plan before the expiry of one year after the day fixed or determined by regulations under subsection 54(1). Paragraph 54(1)(a) is the corresponding power to fix or determine that starting day. English 54(1)(a) therefore contains a broken reference at the link between a substantive accessibility obligation and its regulatory clock. Section 5 is the Act's general purpose provision; it is organized into lettered paragraphs, not numbered subsections. It does not create the telecommunications initial-plan duty. [Current section 51](https://laws-lois.justice.gc.ca/eng/acts/A-0.6/section-51.html); [current section 54](https://laws-lois.justice.gc.ca/eng/acts/A-0.6/section-54.html); [current section 5](https://laws-lois.justice.gc.ca/eng/acts/A-0.6/section-5.html).

This is more specific than an unresolved search result. The reviewed XML and the official printed pages agree about both the wrong reference and the target provisions. The current English Act also contains a distinct section 5.1; neither its decimal designation nor its numbered subsections are subsection 5(1).

## Exact introduction trace

| Stage | English target in 54(1)(a) | French target | Evidence |
|---|---|---|---|
| First reading, 20 June 2018 | 51(1) | 51(1) | C-81 first-reading PDF, page 37, printed page 25 |
| HUMA meeting 124, 8 November 2018 | LIB-26 replaces the relevant English lines with text containing 5(1) | The motion affects English only | Official minutes and evidence |
| Royal assent, 21 June 2019 | 5(1) | 51(1) | S.C. 2019, c. 10, PDF page 39, printed page 27 |
| Current consolidation reviewed 8 December 2026 | 5(1) | 51(1) | Official bilingual PDF, page 37, printed page 27; current to 12 November 2026 |

In the [first-reading bill](https://www.parl.ca/Content/Bills/421/Government/C-81/C-81_1/C-81_1.PDF#page=37), the English paragraph used 51(1), followed later by a qualification that the entity was referred to in that subsection. The matching French paragraph also used 51(1).

The [official minutes of HUMA meeting 124](https://www.ourcommons.ca/DocumentViewer/en/42-1/HUMA/meeting-124/minutes), under “On Clause 54”, record Wayne Long's motion to replace lines 19 and 20 on printed page 25 **in the English version**. Its replacement text is:

> tion 5(1), a day in respect of a regulated entity;

The motion was agreed to by a show of hands, **5 yeas and 0 nays**. The leading fragment “tion” continues the word broken across the previous printed line. Consequently the replacement changes the reference from 51(1) to 5(1), while removing the trailing qualification. The [official evidence transcript](https://www.ourcommons.ca/documentviewer/en/42-1/HUMA/meeting-124/evidence), under clause 54, identifies this first amendment as **LIB-26** and records a consistency-of-language rationale. LIB-27, discussed immediately afterwards, is a different amendment concerning feedback-process regulations; it is not the source of this digit change.

The [assented Act](https://www.parl.ca/Content/Bills/421/Government/C-81/C-81_4/C-81_4.PDF#page=39) contains 5(1) in English and 51(1) in French. The [current official bilingual PDF](https://laws-lois.justice.gc.ca/PDF/A-0.6.pdf#page=37) contains the same divergence. The first-reading, assented and current pages were visually inspected as well as text-extracted. This establishes a documented path from a valid draft reference to an adopted amendment and then the enacted text. It does not identify which individual first typed the erroneous digit sequence.

## Actual operation and the strongest counterevidence

The CRTC has made regulations under sections 45 and 54 of the Act. The *Canadian Radio-television and Telecommunications Commission Accessibility Reporting Regulations*, SOR/2021-160, were made on 22 June 2021 and registered on 23 June 2021. Their enabling recital expressly cites sections 45 and 54. [Original Canada Gazette publication, 7 July 2021](https://gazette.gc.ca/rp-pr/p2/2021/2021-07-07/html/sor-dors160-eng.html).

Section 19 of those regulations explicitly fixes days **for the purposes of subsection 51(1)**. It uses 1 June 2022 for Class T1 and Class T2 entities, and 1 June 2023 for Class T3 entities, subject to the rule for newly qualifying entities in subsection 19(2). Those are starting days for the Act's one-year period, not a statement that every plan was due on those starting days. The CRTC's explanatory policy also identifies sections 45 and 54 as its statutory basis. [Current section 19](https://laws-lois.justice.gc.ca/eng/regulations/SOR-2021-160/section-19.html); [CRTC Regulatory Policy 2021-215](https://crtc.gc.ca/eng/archive/2021/2021-215.htm).

Three independent textual features therefore point to the same intended operation: French 54(1)(a) identifies 51(1); both language versions of 51(1) themselves call for regulations under 54(1); and the CRTC's actual date-setting regulation expressly implements 51(1). The neighbouring broadcasting provisions also pair section 42(1) with paragraph 45(1)(a), as the telecommunications provisions would pair 51(1) with 54(1)(a) if the digit were restored.

Treating an unsplit section 5 as informally equivalent to “5(1)” would not make the pointer identify section 51. It would reach the general purpose provision rather than the initial telecommunications-plan obligation. That is a subject distinction established by the reviewed texts. It does **not** establish that a court would adopt an isolated English literal reading. The Supreme Court's bilingual-interpretation framework requires reconciliation of the two versions in light of statutory purpose and context. [R. v. Daoust, 2004 SCC 6, paragraphs 26–30](https://decisions.scc-csc.ca/scc-csc/scc-csc/en/2117/1/document.do#page=14).

The independent adversarial review in [PEER_REVIEW.md](../conflicts/PEER_REVIEW.md) checked the implicit-subsection argument, historical pages, committee record and actual CRTC regulations. It confirmed the textual regression while rejecting an inference that the accessibility deadlines are invalid. No successful legal challenge or actual harm caused by this reference was identified in this review; that is a limit of the investigation, not proof that none exists.

## Reproducible bill-lint demonstration

The example is a **focused replay of one real historical amendment**, manually normalized from the official instruction. It is not an automated parser for every amendment in C-81.

| Input | Literal target | Result of the bounded target check |
|---|---|---|
| First-reading paragraph | 51(1) | Exists in the reviewed draft; no missing-target finding |
| Actual LIB-26 replacement | 5(1) | No numbered target in the reviewed draft; introduces a finding |
| Hypothetical insertion of the missing digit 1 | 51(1) | Exists in the current English index and agrees with French |

The verifier reads the **complete first-reading sections 5 and 51**, bounded by the following sections in Parliament's HTML. Section 5 has no numbered subsection labels; section 51 has numbered subsections (1) through (8). It separately rederives the full **352-entry direct-body subsection index in each current-language Act** from the frozen official XML and checks it against the database. The historical check is limited to two complete, relevant sections; the current indices cover all direct-body numbered subsections of this Act.

The verifier also reconstructs the normalized result of the actual line replacement and requires it to equal current English 54(1)(a). The hypothetical repair is only a proposed textual correction for review; this project changes no legal source or law.

## What Lean proves

[AccessibleReference.lean](AccessibleReference.lean) contains the exact six relevant current Act node records, including their source and text hashes, the reviewed historical target index, both complete current subsection indices, and a deliberately partial human classification of the subjects of sections 5 and 51.

Ten kernel-checked, axiom-free statements establish that the original target resolves; the amended target does not resolve within the reviewed historical sections; the current English target is absent from the complete current English subsection index; the current French target resolves; the literal targets disagree; the original agrees with French; and the hypothetical repair restores the current target and French agreement. Two of these statements check the supplied subject classifications for the target section numbers. Those classifications are explicitly human interpretations of the pinned section texts.

The kernel proves these limited lookup and classification statements. It does not prove that the English wording, read together with French and Canadian interpretation law, creates an unenforceable obligation. The Python verifier binds the model to the XML, database and historical evidence; manual review supplies the mapping from parliamentary line replacement to the normalized clause and the legal-subject labels.

Run from the project root:

```bash
python semantic_review/bilingual/verify_accessible.py --toolchain-bin /path/to/lean-4.19.0-linux/bin
```

If Lean 4.19.0 is on `PATH`, omit `--toolchain-bin`. The command checks 16 frozen Act/regulation nodes, 13 evidence files, complete current indices and the bounded historical blocks, then compiles the model afresh and checks all ten axiom reports. It writes [accessible-lean-receipt.json](accessible-lean-receipt.json), [accessible-reference-replay.json](accessible-reference-replay.json) and the compiler log. `--write-model` can regenerate the deterministic model from the verified evidence before compilation; the default rejects a model differing from that encoding.

## Evidence inventory

The complete machine-readable dossier is [accessible-evidence.json](accessible-evidence.json). It contains official URLs, byte sizes, SHA-256 hashes, original clause text, committee stage/date/vote, complete historical section blocks, complete current subsection indices, frozen source node metadata and the operational regulation evidence.

| Evidence | Local file or source record |
|---|---|
| First-reading bill and reviewed page | `accessible-c81-first-reading.html`, `accessible-c81-first-reading.pdf`, `accessible-c81-first-reading-page-37.png` |
| Committee amendment and rationale | `accessible-huma-124-minutes.html`, `accessible-huma-124-evidence.html` |
| Assented statute and reviewed page | `accessible-c81-assented.html`, `accessible-c81-assented.pdf`, `accessible-c81-assented-page-39.png` |
| Current official statute and reviewed page | `accessible-current.pdf`, `accessible-current-page-37.png` |
| CRTC original, explanatory policy and current regulations | `accessible-crtc-original-2021.html`, `accessible-crtc-policy-2021.html`, `accessible-crtc-current.pdf` |
| English Act source | `data/source/justice/eng/acts/A-0.6.xml`; SHA-256 `a8382eac428fb6c675676b3053e06883a4ff3ab96da36b3efe51fd6c08fb3eb1` |
| French Act source | `data/source/justice/fra/lois/A-0.6.xml`; SHA-256 `6f54b8136e6f2d0bc2f7d4e4955354cad6e6c383304eb1afc461defe6d912309` |

Relevant frozen Act node IDs are English **22** (section 5), **230** (51(1)), **258** (54(1)(a)); French **814882**, **815090**, **815118**, respectively. The complete source XPath, exact extracted text and text hash for every node are retained in the dossier.

## Publication language supported by this evidence

> We traced an English reference defect in the Accessible Canada Act to a specific committee amendment. The bill originally pointed to subsection 51(1), but an adopted amendment changed it to 5(1), which has no numbered target. The discrepancy survives in the enacted and current texts; French still points to 51(1). A focused historical lint replay catches the introduced defect. The French text, surrounding provisions and actual CRTC regulations preserve strong evidence of the intended operation, so we do not claim the accessibility deadlines are invalid.

Do not describe the case as a proven legal contradiction, an abolished accessibility obligation, a regulatory loophole, or a first-ever discovery.
