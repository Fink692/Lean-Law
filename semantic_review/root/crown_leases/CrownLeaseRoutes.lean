import Std

/-
Bounded, manually reviewed model of FAA s.99 and SOR/95-226 s.4.

This model follows Treasury Board's published 2026 interpretation that the
disposition authority in the regulations does not provide the lease authority
added to the Act in 2009. Lean checks consequences of that interpretation;
it does not establish the interpretation, government intent, the status of any
particular corporation, or compliance with other law.

We model PERSONAL PROPERTY and the s.4 route only. Existing statutory powers,
exemptions and Governor in Council authorization are explicit escape routes.
An accepted route means only that this section's authorization gate is met or
inapplicable. An exemption is not itself affirmative power to transact.
Sections 90, 91 and 130, the corporation's objects, and all other applicable
law remain separate. The flags below mean FULLY APPLICABLE authority with
all transaction-specific conditions satisfied, not just a document's existence.
-/

namespace CanadaLaw.SemanticReview.CrownLeases

inductive TransactionKind where
  | sale
  | otherDisposition
  | lease
  deriving DecidableEq, Repr

structure Transaction where
  kind : TransactionKind
  -- The s.4 class of agent parent corporations / wholly-owned subsidiaries.
  inSection4Class : Bool
  personalProperty : Bool
  atFairMarketValue : Bool
  ordinaryCourse : Bool
  consistentWithApprovedPlan : Bool
  -- s.99(3): established by an Act, specifically empowered for THIS
  -- transaction, and within any applicable consideration limit.
  specificStatutoryAuthority : Bool
  -- A valid exclusion/exemption making the s.99 gate inapplicable here.
  applicableExemption : Bool
  -- s.99(2)(b) authorization for THIS transaction, with s.99(5) terms met.
  governorInCouncilAuthorization : Bool
  -- Used only by the explicitly hypothetical amendment below.
  considerationDollars : Nat
  lowRisk : Bool
  deriving Repr

def dispositionKind : TransactionKind → Bool
  | .sale | .otherDisposition => true
  | .lease => false

def section4Conditions (t : Transaction) : Bool :=
  t.inSection4Class && t.personalProperty && t.atFairMarketValue &&
    t.ordinaryCourse && t.consistentWithApprovedPlan

def currentRegulatoryRoute (t : Transaction) : Bool :=
  dispositionKind t.kind && section4Conditions t

def independentRoute (t : Transaction) : Bool :=
  t.specificStatutoryAuthority || t.applicableExemption ||
    t.governorInCouncilAuthorization

def section99Gate (t : Transaction) : Bool :=
  independentRoute t || currentRegulatoryRoute t

def illustrativeTransaction (kind : TransactionKind) (dollars : Nat) : Transaction :=
  { kind := kind, inSection4Class := true, personalProperty := true,
    atFairMarketValue := true, ordinaryCourse := true,
    consistentWithApprovedPlan := true, specificStatutoryAuthority := false,
    applicableExemption := false, governorInCouncilAuthorization := false,
    considerationDollars := dollars, lowRisk := true }

-- Universal over value: the present route does not distinguish a $1 lease
-- from a large lease. This is an illustrative witness, not an actual invoice.
theorem valueDoesNotFillTheLeaseRoute (dollars : Nat) :
    section99Gate (illustrativeTransaction .lease dollars) = false := by
  rfl

theorem oneDollarDispositionHasARoute :
    section99Gate (illustrativeTransaction .sale 1) = true := by
  decide

theorem oneDollarLeaseLacksThatRoute :
    section99Gate (illustrativeTransaction .lease 1) = false := by
  decide

theorem gicApprovalResolvesLeaseGate :
    section99Gate { illustrativeTransaction .lease 1 with
      governorInCouncilAuthorization := true } = true := by
  decide

theorem specificStatutoryPowerResolvesLeaseGate :
    section99Gate { illustrativeTransaction .lease 1 with
      specificStatutoryAuthority := true } = true := by
  decide

theorem exemptionResolvesLeaseGate :
    section99Gate { illustrativeTransaction .lease 1 with
      applicableExemption := true } = true := by
  decide

-- Counterfactual only. $1,000 is an invented test threshold, not an existing
-- statutory amount, a policy recommendation, or an actual government draft.
def hypotheticalLeaseRoute (t : Transaction) : Bool :=
  (t.kind == .lease) && section4Conditions t && t.lowRisk &&
    decide (t.considerationDollars ≤ 1000)

def section99GateAfterIllustrativeRepair (t : Transaction) : Bool :=
  section99Gate t || hypotheticalLeaseRoute t

theorem illustrativeRepairSuppliesMissingRoute :
    section99GateAfterIllustrativeRepair
      (illustrativeTransaction .lease 1) = true := by
  decide

theorem illustrativeRepairRetainsUpperLimit :
    section99GateAfterIllustrativeRepair
      (illustrativeTransaction .lease 1001) = false := by
  decide

theorem illustrativeRepairRetainsRiskCondition :
    section99GateAfterIllustrativeRepair
      { illustrativeTransaction .lease 1 with lowRisk := false } = false := by
  decide

theorem illustrativeRepairRetainsPlanCondition :
    section99GateAfterIllustrativeRepair
      { illustrativeTransaction .lease 1 with
        consistentWithApprovedPlan := false } = false := by
  decide

#print axioms valueDoesNotFillTheLeaseRoute
#print axioms oneDollarDispositionHasARoute
#print axioms oneDollarLeaseLacksThatRoute
#print axioms gicApprovalResolvesLeaseGate
#print axioms specificStatutoryPowerResolvesLeaseGate
#print axioms exemptionResolvesLeaseGate
#print axioms illustrativeRepairSuppliesMissingRoute
#print axioms illustrativeRepairRetainsUpperLimit
#print axioms illustrativeRepairRetainsRiskCondition
#print axioms illustrativeRepairRetainsPlanCondition

end CanadaLaw.SemanticReview.CrownLeases
