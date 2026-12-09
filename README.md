# Lean-Law — Canadian federal legislation verification

AI-assisted research inspired by [Alan Yahya and Lexifina](https://lexifina.com/blog/logical-errors-in-us-law), who formalised US federal law in Lean.

The project imports bilingual Justice Canada legislation, audits citations, and uses Lean 4 to verify structural properties and selected finite legal models. It is research software, not legal advice or a complete semantic formalisation.

| Original frozen corpus results | Count |
|---|---:|
| Federal instruments | 5,877 |
| English/French structural records | 1,622,594 |
| Extracted legal references | 451,066 |
| Automated review candidates, not confirmed errors | 4,921 |
| Generated Lean modules compiled in original run | 4,794 |
| Python tests in original run | 114 |
| Additional bounded-model theorem checks | 75 |

## Findings

- A common-law survivor-pension election has an implementation gap acknowledged by Treasury Board: the prescribed evidence still requires marriage.
- A 2018 committee amendment changed an English Accessible Canada Act reference from 51(1) to 5(1); the French version retained 51(1).
- Income Tax Act 112(2.4)(b)(i) references different provisions in the two languages.
- The current tobacco charge consolidation has a tenfold printed-rate discrepancy; the original Gazette rates agree.

See the [substantive findings](semantic_review/CANADA_SUBSTANTIVE_FINDINGS.md) and [original report](results/CANADA_LAW_REPORT.md). These are not claims of newly discovered operative legal contradictions. The [verification receipt](semantic_review/VERIFICATION.json) is historical evidence, not a fresh independent audit or CI result.

## Release status

This initial public release contains the original reports, attribution and selected verification records. The original research package and large frozen corpus are separate; the counts above refer to the original runs, not this Git tree. The pinned Justice Canada revision is `855cdfc65207a6906c414e09a77d7f93267c5356`.

No code licence has been selected by the owner. Public visibility alone does not grant reuse rights. See [NOTICE](NOTICE.md).
