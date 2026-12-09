# Historical bill C-213: one-clause bilingual replay

The [official bill](https://www.parl.ca/DocumentViewer/en/42-1/bill/C-213/first-reading)
was introduced for first reading on January 28, 2016, in the 42nd Parliament's
first session. Its one clause replaces Canada Elections Act section 3 with a
sentence providing elector qualification from age 16. The original official
English and French XML and viewer pages are in `data/source/bills/`.

This example manually normalizes that complete clause in each language. It
preserves the bill's full replacement wording, including word order; it does
not reduce the operation to replacing the number 18. The baseline comes from
the downloaded consolidated XML, whose document current-to date is September
21, 2026. Its section 3 wording was amended in 2019, after this bill was
introduced.

Accordingly, this demonstrates a historical proposal's operation against the
pinned project snapshot. It does not replay the law as it stood in 2016, assert
that the bill is pending, or show that the proposed legal change is otherwise
complete or valid. The reduced registry contains only English and French
section 3; its empty reference inventory does not represent every incoming
citation or related age provision in the statute book.

Run from the project root:

```bash
python -m canadalaw.bills examples/bills/c213_42_1_base.json examples/bills/c213_42_1_proposal.json --include-state
```

`c213_42_1_result.json` records successful application of both language operations
and no structural findings in this reduced registry. `c213_42_1_provenance.json`
records baseline/source hashes and XPath locators. The bill's publication date
comes from `Identification/BillHistory/Stages/Date`, not its stale root
`date-time` template attribute.
