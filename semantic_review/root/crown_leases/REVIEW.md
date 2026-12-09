# Crown property leases: the missing regulatory authorization route

**Status at review, 8 December 2026:** a current government-acknowledged
administrative implementation gap, already public. It is not a newly discovered
contradictory duty or a claim that Crown leases are categorically unlawful.

The [Treasury Board 2026–2028 forward plan](https://www.canada.ca/en/treasury-board-secretariat/corporate/transparency/acts-regulations/forward-regulatory-plan/forward-regulatory-plan-2026-2028.html)
says a 2009 legislative change added leases to the authorization framework but
the corresponding regulations were not aligned. It identifies 27 agent Crown
corporations for which offering leases requires individual Governor in Council
approval regardless of value. It calls the extra approval process unintended
and burdensome and proposes a regulatory amendment.

## Source trace

The introducing amendment is the
[Budget Implementation Act,2009, S.C.2009,c.2, s.370](https://laws-lois.justice.gc.ca/eng/AnnualStatutes/2009_2/page-29.html).
Section370(1) added leasing to the lead-in of Financial Administration Act
s.99(2). Its other subsections aligned the specific statutory-power exception,
regulation-making powers and authorization conditions.

[FAA s.99](https://laws-lois.justice.gc.ca/eng/acts/F-11/section-99.html)
sets two routes for transactions within its gate: applicable regulations or
Governor in Council authorization. Section99(3) exempts specified transactions
for corporations established by Act that have fully applicable specific
statutory powers. Section99(4)(c) permits regulatory exemptions. Other exclusions
and transaction conditions must also be checked.

The [Crown Corporation General Regulations,1995, SOR/95-226](https://laws-lois.justice.gc.ca/eng/regulations/SOR-95-226/FullText.html)
provide routes for dispositions in ss.4–5. Section4 covers personal property
at fair market value, in the ordinary course and consistent with an approved
corporate plan, for the specified class of agent parent corporations and
wholly-owned subsidiaries. Treasury Board's published interpretation is that
this disposition route does not supply the lease route added to the Act.
Section10's leases **to** a corporation are a different borrowing question;
they do not fill this lease-**by**-the-corporation route.

## Bounded model and meaningful controls

`CrownLeaseRoutes.lean` deliberately models only the s.4 personal-property
route. It constructs a qualifying **hypothetical one-dollar disposition** and
an otherwise matching **one-dollar lease**. The former passes that route;
the latter does not. A universal theorem shows changing the lease's amount
alone cannot provide the missing route in the modeled conditions.

Three controls preserve the legal escape routes. Fully applicable specific
statutory authority, an applicable exemption, or valid GIC authorization with
its transaction-specific conditions satisfied removes this modeled obstacle.
The model does not treat the mere existence of a statute or order as sufficient.
An exemption means this gate is inapplicable; it is not itself affirmative
authority to make the transaction. FAA ss.90,91,130 and all other requirements
remain separate.

A second model adds an **illustrative** low-risk lease route with a $1,000
test threshold. That amount is invented for the example; it is neither an
existing statutory limit nor the government's proposed drafting. The example
passes the repaired gate, while excessive value, risk and an inconsistent
corporate plan remain excluded. This shows how a semantic lint can expose an
added transaction type with no corresponding operational route.

Ten Lean theorems compile with empty axiom inventories. They certify the
modeled branch behavior, not the interpretation that a lease is distinct from
the disposition language. The latter is a source-reviewed premise supported
by Treasury Board's own account.

`evidence/frozen-source-bindings.json` binds 44 selected current corpus nodes
to the original XML file hashes and includes an exact XML extraction of
S.C.2009,c.2,s.370. Current web captures are hashed in `evidence/web-sources.json`.
The selected raw XML and original amendment are included. No v1 file was changed.
