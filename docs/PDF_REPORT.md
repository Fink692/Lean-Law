# Rebuild the PDF report

The PDF renderer uses the generated Markdown report. It refreshes that report
from the actual saved findings and proof receipts before rendering; an absent,
incomplete or mismatched corpus receipt remains pending in both documents.

```sh
python -m pip install -r requirements-report.txt
python scripts/render_report_pdf.py
```

Install DejaVu Sans and DejaVu Sans Mono fonts (the Debian/Ubuntu package is
`fonts-dejavu-core`), or place the corresponding regular, bold, oblique and
bold-oblique Sans files plus regular Mono in `fonts/` at the project root.
No fonts are downloaded by the script.

The output is `output/pdf/CANADA_FEDERAL_LAW_REPORT.pdf`. Its adjacent
`.render.json` records the Markdown and PDF hashes, ReportLab version, page count
and the receipt-derived verification states. This render receipt documents the
presentation; it is not an additional mathematical verification receipt.

For visual inspection, install Poppler and render pages:

```sh
mkdir -p tmp/pdfs
pdftoppm -r 110 -png output/pdf/CANADA_FEDERAL_LAW_REPORT.pdf tmp/pdfs/canada-report
```

Inspect the rendered pages after the final proof receipts are available and the
PDF is rebuilt. External source links are clickable; printed source URLs are
included for the reviewed cases. Evidence-file paths refer to the accompanying
project archive. The PDF preserves the report's source-date and semantic scope
limits; neither importing prose nor compiling typed records proves legal meaning.
