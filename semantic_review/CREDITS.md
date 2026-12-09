# Credit and attribution

The Canadian project was prompted by the user sharing the US federal-law
formalisation work published by **Alan Yahya and Lexifina**. The primary article
is [Formally detecting logical errors in US law](https://lexifina.com/blog/logical-errors-in-us-law),
by Alan Yahya, dated **5 December 2026**, inspected on 8 December 2026. Credit
that author and team for the specific US project and inspiration. This review
does not independently reproduce or validate their US findings or claim they
invented formal methods for law.

The Canadian source corpus is the Department of Justice's
[laws-lois-xml](https://github.com/justicecanada/laws-lois-xml) repository, pinned
in the v1 project at `855cdfc65207a6906c414e09a77d7f93267c5356`. Current legal
texts, parliamentary versions, committee minutes, original Acts and Gazette
issues were checked against the official publishers. Library and Archives
Canada supplied the historical tobacco Gazette scan.

The **pension** and **Crown lease** implementation problems are already
acknowledged by the Treasury Board of Canada Secretariat. This work models and
reproduces those known issues; it does not claim to have discovered them first.
The **historical EV multiplier error** was previously identified and corrected
by Environment and Climate Change Canada and is used here as a positive
control. The judicial cases in the research notes are known public decisions.

The accessibility and tax cross-reference discrepancies and tobacco
consolidation discrepancy were surfaced in this investigation. That describes
how they entered this project, not a verified claim of first discovery anywhere.
No exhaustive novelty review or independent legal-professional certification
has been completed.

Lean checks bounded logical and arithmetic consequences. Its implementation and
foundations are the work of the Lean community. Source review, translation and
the selection of legal assumptions remain separate from kernel verification.
