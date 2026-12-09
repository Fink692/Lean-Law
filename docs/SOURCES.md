# Sources, coverage, and interpretation boundaries

Research checked December 8, 2026. Counts in generated outputs describe the
downloaded snapshots. They do not establish exhaustive coverage of Canadian law
or the correctness of its legal meaning. This is an independent derived project,
not an official consolidation or legal opinion.

## Consolidated Acts and regulations

- Official publisher: Department of Justice Canada, [Justice Laws Website](https://laws-lois.justice.gc.ca/eng/).
- Bulk source: [justicecanada/laws-lois-xml](https://github.com/justicecanada/laws-lois-xml).
- Official dataset description: [Consolidated federal Acts and regulations — Bulk XML](https://open.canada.ca/data/dataset/ff56de85-f8b9-4719-8dff-ecf362adf0af).
- [Repository licence](https://github.com/justicecanada/laws-lois-xml/blob/main/LICENSE.md): Open Government Licence–Canada. Preserve publisher attribution and the original licence with redistributed data.
- [Index data dictionary](https://laws-lois.justice.gc.ca/eng/XML/index.html) describes document identifiers, language, currency dates, XML links, and relationships between Acts and regulations. It is not a complete grammar for every provision element.

The repository is the official bulk collection for the consolidated documents
on Justice Laws. Use each source's SHA-256, repository revision and current-to
date. Enactment, commencement, last amendment, source download, and Git commit
dates have different meanings. The README's XML fragments are examples, not
complete specifications.

### Coverage and time

The [official FAQ](https://laws-lois.justice.gc.ca/eng/FAQ/) says consolidations are
generally updated every two weeks and normally lag the calendar date by about
two to three weeks. Appropriation Acts are excluded from the consolidated
database. Point-in-time coverage generally starts January 1, 2003 for Acts and
March 22, 2006 for regulations; the Income Tax Act and Regulations start August
31, 2004. Justice Laws annual statutes start in 2001. The visible recent-amendment
list is limited to ten amendments since January 1, 2019. These limitations
prevent an automatic claim of complete historical attribution. Automatically
indexed fees can also differ from the enacted amount printed in a consolidation.

## Constitutional texts

Official sources:

- [English full constitutional consolidation](https://laws.justice.gc.ca/eng/Const/FullText.html).
- [French full constitutional consolidation](https://laws.justice.gc.ca/fra/Const/TexteComplet.html).
- [Publisher's foreword](https://laws.justice.gc.ca/eng/Const/Const_index.html).
- [English table of contents](https://laws.justice.gc.ca/eng/Const/index.html) and [French table of contents](https://laws.justice.gc.ca/fra/Const/index.html), including page-specific links.

The HTML combines the Constitution Act, 1867, Canada Act 1982 and Constitution
Act, 1982. Section anchors repeat across these Acts. Our IDs include the Act and
language; page-specific links disambiguate their citations. The unnumbered
Charter preamble is not a numbered section. The six schedules to the 1867 Act
and the schedule to the 1982 Constitution Act are preserved. The publisher
prints the Canada Act's Schedule B as the separate Constitution Act, 1982; its
Schedule A is the French counterpart. Neither is counted twice.

The foreword explains that the French 1867 text is a conventional translation
without force of law, that constitutional changes can be non-textual, and that
some changes, additional enactments, and spent/probably-spent provisions require
endnotes. We retain note links but exclude endnote prose and quoted former law
from current provision nodes. This excludes some legally relevant context and
does not turn the three Acts into an exhaustive constitutional corpus.

## Bilingual authority and interpretation

[Official Languages Act, section 13](https://laws-lois.justice.gc.ca/eng/acts/O-3.01/section-13.html)
provides equal authority for the bilingual matters covered by that Part.
[Constitution Act, 1982, sections 56–57](https://laws.justice.gc.ca/eng/Const/page-13.html#s-56)
provides the constitutional language rules. Preserve both language versions;
do not infer semantic disagreement from different word order or subdivision
counts, or assume the French 1867 translation has enacted status.

The [Interpretation Act](https://laws-lois.justice.gc.ca/eng/acts/I-21/FullText.html)
supplies rules that affect all downstream interpretation, subject to context:

- Section 3: application unless a contrary intention appears.
- Section 14: marginal notes and historical references are not part of an enactment.
- Sections 15–16: definition scope, exceptions and meanings inherited by regulations from their empowering Act.
- Section 43: repeal does not automatically extinguish accrued rights, liabilities, penalties or proceedings.
- Section 44(h): references to replaced enactments can point to corresponding replacement provisions; former text may remain relevant where needed.

Consequently an unresolved reference, reference to repealed text, repeated term,
cycle in a reference graph, or different numbers in nearby provisions is a
review candidate, not by itself a legal contradiction. “Present in the
consolidation” also does not assert that every printed historical provision is
operative today.

## Bills and provenance

[House of Commons Open Data](https://www.ourcommons.ca/en/open-data) documents
LEGISinfo metadata exports in XML/JSON and separate full bill-publication XML.
Publication XML has identification, introduction, and body/amendments. Record
the Parliament, session, bill identifier, publication stage, publication date,
language and content hash; different readings are distinct documents. A bill
must be applied to a compatible time-specific baseline before its amendments
can be evaluated. Failure against a later consolidation may mean the amendment
is already incorporated, rather than that the bill is defective.

Historical notes and source metadata establish attributed changes only to the
extent they actually identify them. A last-amended date does not prove which
Act introduced a particular word or candidate error. An exact introducing-law
claim requires the relevant before/after versions and the amendment operation.

### Downloaded historical bill example

[Bill C-213, 42nd Parliament, 1st session, first reading January 28, 2016](https://www.parl.ca/DocumentViewer/en/42-1/bill/C-213/first-reading)
has one amending clause replacing section 3 of the Canada Elections Act. Both
language versions were downloaded from the viewer's actual XML export links:
[English](https://www.parl.ca/Content/Bills/421/Private/C-213/C-213_1/C-213_E.xml)
and [French](https://www.parl.ca/Content/Bills/421/Private/C-213/C-213_1/C-213_F.xml).
The source manifest retains hashes and exact version metadata. The stage date
comes from `Identification/BillHistory/Stages/Date`; the document's root
`date-time` attribute instead contains a 2010 template timestamp. The project
uses this historical proposal as an applicability example against its pinned
snapshot, not as a claim that the bill is currently pending or that the run
reconstructs the law at its 2016 introduction.

### Original sources used for reviewed anomalies

The independent review in `REVIEW_NOTES.md` uses the original
[Gazette of March 4, 1998](https://gazette.gc.ca/rp-pr/p2/1998/1998-03-04/pdf/g2-13205.pdf),
printed page 758, for Electronic Payments Regulations SOR/98-129, s. 3(b), and
the [Gazette of April 15, 1998](https://gazette.gc.ca/rp-pr/p2/1998/1998-04-15/pdf/g2-13208.pdf),
printed page 1188, for Firearms Licences Regulations SOR/98-199, s. 14(1)(b).
Both page images were inspected. Copies, hashes and rendered pages are retained
in `data/source/review-evidence/`.

For Criminal Code s. 84(1), the
[royal assent version of Bill C-21](https://www.parl.ca/documentviewer/en/44-1/bill/C-21/royal-assent)
and the repository's annual-statute XML for S.C. 2023, c. 32, supply two
specific insertion instructions, ss. 1(1) and 1(2). The review distinguishes
verification of those original instructions from a complete replay of all
intervening law or a judicial conclusion about their effect.

The exact unit conversion used in the photograph-dimension review is derived
from [Weights and Measures Act Schedule II](https://laws-lois.justice.gc.ca/eng/acts/W-6/FullText.html):
one yard is 9,144/10,000 metre and one inch is 1/36 yard. This supplies an
arithmetic basis for comparing quantities, without deciding the legal effect
of a parenthetical measurement.

## What the cited US project actually claims

Alan Yahya's [Lexifina article, December 5, 2026](https://lexifina.com/blog/logical-errors-in-us-law)
describes representing sections, subdivisions and references as Lean values,
checking structural claims, and separately reviewing semantic findings. Its
linked [results repository](https://github.com/lexifina/lean-us-law/tree/main/results)
is the reference implementation. The live article distinguishes kernel proofs,
mechanical checks, official records, and readings confirmed by another reading.
It qualifies exact introducing-amendment attribution as available for roughly
one fifth of its findings; other attributions are less specific. The article's
counts changed between indexed and live versions, so this project does not
import its fault counts as verified facts.

The comparable claim here must likewise separate source ingestion, structural
representation, kernel-checked statements, semantic candidates, reviewed
interpretations and historical attribution. Merely embedding natural-language
strings in Lean does not prove their legal meaning or completeness.
