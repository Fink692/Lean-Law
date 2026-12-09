# A tenfold monetary discrepancy in the published French consolidation

**Review status: confirmed consolidation discrepancy; the original Gazette disconfirms an original bilingual rate conflict.** This case is not counted as an operative legal contradiction.

Subsection 4(1) of the *Ontario Flue-Cured Tobacco Licence Charges (Interprovincial and Export) Order*, SOR/86-239, displays inconsistent rates in the current official bilingual consolidation. The same two amounts occur in the pinned Justice XML snapshot. Examining the original Gazette changed the diagnosis: its French rate agrees with the English rate.

| Source | English rate per pound or fraction | French rate per pound or fraction | Normalized comparison |
| --- | --- | --- | --- |
| Original Gazette, 19 March 1986, Part II, vol.120 no.6, printed p.930 | 2.5¢ | 0,025 $ | Both are $0.025 |
| Justice bilingual consolidation, current to 12 November 2026, printed p.2 | 2.5¢ | 0,0025 $ | $0.025 versus $0.0025: a factor of ten |

The current English text requires licensed producers to pay charges to the Commodity Board. The French text states the corresponding payment obligation with an extra zero after the decimal separator. The difference is monetary, not a difference in punctuation conventions. For a **hypothetical qualifying transaction involving exactly 1,000 chargeable whole-pound units**, the two current printed rates calculate to $25 and $2.50. The original versions both calculate to $25. No actual transaction, amount collected, loss, or entitlement to a refund was established.

## Evidence and provenance

The [current bilingual PDF](https://laws-lois.justice.gc.ca/PDF/SOR-86-239.pdf#page=6) was downloaded on 8 December 2026. Its sixth PDF page, printed page 2, shows the two rates side by side. Local evidence is `tobacco-consolidation.pdf` and its rendered page `tobacco-consolidation-page-6.png`.

The [original Gazette scan held by Library and Archives Canada](https://data2.archives.ca/obj/001060x/f2/cgc_p2-0_v120_n006_t000_000_19860319_p00000.pdf#page=6) contains the original Order at printed pages 929–930, PDF pages 5–6. The cover identifies the issue as 19 March 1986, volume 120, number 6. Registration is 27 February 1986; the Order was made in Tillsonburg on 26 February. The scan was downloaded and its rate was visually read. Local evidence is `tobacco-original-gazette.pdf`; `tobacco-original-extract.pdf` reproduces the cover and relevant two pages. `tobacco-original-page-6.png` and `tobacco-original-rates-detail.png` preserve the visual evidence.

**OCR warning:** the original PDF's embedded OCR misreads the French rate as `0,075 S`. The printed image reads `0,025 $`. The original-rate conclusion uses the image, not that OCR output. The OCR text is retained in the working files to make that distinction reviewable.

| Evidence | SHA-256 |
| --- | --- |
| Frozen English XML | `13d48eb76905768d3211af7aaef8328bda2281bde17cb8032341f5ab4e8fb673` |
| Frozen French XML | `eb4f0fe5101316ccb65f347f6178d166d431ec8ef2506264374b4db7de919ba6` |
| Current bilingual PDF | `9f61169bbe3879adc55e396284ee61a73cab33099eca9b6b41577efc2318b7fc` |
| Original Gazette PDF | `562db2d8e56430293974910cabe990153a7181785f408166ea2d838ece568f44` |

The frozen English and French nodes are respectively 712320 and 1472598, both cited as `4(1)`. Their source XPath is `/Regulation[1]/Body[1]/Section[4]/Subsection[1]`. The corpus repository revision is `855cdfc65207a6906c414e09a77d7f93267c5356`. Complete node, document, text-hash, source-file, download, image and normalization records are in `tobacco-evidence.json`.

## What the original establishes

The mismatch is present in today's published consolidation and absent from the original Gazette text. The [June 2026 Gazette consolidated index](https://gazette.gc.ca/rp-pr/p2/2026/2026-06-30-c2/a-eng.html) lists SOR/86-239 without an amendment or erratum underneath it. The source history fields also give no amending instrument for subsection 4(1). These observations support a consolidation/transcription defect, but do not establish exactly when or how the extra zero entered the consolidation. In particular, the XML's 22 March 2006 point-in-time date is not evidence that an amendment introduced the difference on that date. Justice's [FAQ](https://laws.justice.gc.ca/eng/FAQ/) identifies that date as the general beginning of its point-in-time regulation data.

The [Legislation Revision and Consolidation Act, subsection 31(3)](https://laws-lois.justice.gc.ca/eng/acts/S-20/section-31.html) gives the original regulation or subsequent amendment as registered precedence over inconsistent consolidated text. The current Order's own PDF reproduces that rule on PDF page 2. The original Gazette thus supplies a concrete reason not to treat the lower consolidated French number as an independently established payable rate. We inspected the official Gazette publication, not a separately certified copy of the instrument held by the Clerk of the Privy Council.

The Order's application and licensing provisions, federal delegation, current Ontario licensing rules, and possible later Board instruments are separate questions. They are reviewed in the parallel operability work. This file neither determines that this 1986 charge is currently collected nor assumes modern transactions satisfy every condition in the Order. A current publication error can be confirmed without deciding those questions.

## Precisely what Lean proves

`TobaccoRates.lean` uses only `Std`. It represents money in exact integer units of 1/10,000 Canadian dollar: the English rate is 250, the current consolidated French rate is 25, and the original French rate is 250. Eleven named theorems establish the unit conversions, tenfold ratio, divergence at every positive number of whole-pound units, the 1,000-unit $25/$2.50 example, zero-quantity equality, and equality of the original rates and totals.

The **original-rate equality is a negative control**: applying the same arithmetic to the original Gazette produces no discrepancy. Nine declarations use no axioms. The two general positive-quantity/ratio proofs use Lean's standard `propext` and `Quot.sound`. There is no `sorry`, `native_decide`, or custom axiom.

From the project root, reproduce the checks with:

```sh
python semantic_review/bilingual/verify_tobacco.py --toolchain-bin /path/to/lean-4.19.0-linux/bin
```

The toolchain argument can be omitted when Lean is on PATH. The verifier rechecks the two pinned DB records, both original raw XML file hashes and XPath texts, all seven listed evidence-file hashes and sizes, the reviewed constants, fresh Lean compilation, and the axiom inventory. It writes `tobacco-lean-receipt.json` and `tobacco-lean.log` in this directory.

Source selection, reading of the original scan, translation of rate notation into integer units, and assumptions about chargeable units remain human-reviewed inputs. The Lean kernel proves the arithmetic after those inputs have been supplied. It does not prove the legal meaning of the Order or calculate an actual person's liability.

## Publication language supported by the evidence

> We found a tenfold rate discrepancy in an official French consolidation. The English text says 2.5 cents per pound; the French consolidation says $0.0025. The original 1986 Gazette says $0.025 in French, agreeing with the English. The evidence therefore identifies a consolidation discrepancy, with the original source providing the correction.

Do not describe this as a newly discovered option to pay one-tenth, proof of actual overcharging, or a contradiction enacted in 1986. Novelty was not established by this review.
