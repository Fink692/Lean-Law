import Std

/-
Finite, explicitly bounded semantic lint case: PSSA s.13.1 versus the
marriage-evidence requirements in PSSR ss.62(b), 64(b), 66 and 67.

Source and interpretation assumptions:
* A contributor entitled to an annuity/annual allowance seeks the optional
  election for a relationship begun after both retirement and the start of
  annuity/annual-allowance entitlement. Ordinary survivor
  entitlement, resumed contributions, timing and all unrelated requirements
  are outside this gate and assumed resolved as stated in the review.
* An unmarried common-law partner has not married THIS contributor. The
  relationship duration is preclassified, not calculated as 365 days.
* Required evidence is truthful. Both s.66 routes establish an actual marriage:
  a civil certificate OR the prescribed substitute evidence of marriage.
  The married control assumes the prescribed documents are obtainable; this
  model does not prove that every married person can obtain those documents.
* Reg.59's incorporation of the statutory spouse definition is acknowledged.
  Exclusion here arises from marriage evidence, not the noun 'spouse'.
* This models the department-acknowledged operational gap. It does not decide
  a Charter claim, judicial reading-in, regulation invalidity, or an individual
  claim to benefits. The broader Act is not formalised by these definitions.
-/

namespace CanadaLaw.SemanticReview.PensionElection

inductive Relationship where
  | married
  | unmarriedCommonLawUnderOneYear
  | unmarriedCommonLawAtLeastOneYear
  | other
  deriving DecidableEq, Repr

def relationshipCases : List Relationship :=
  [.married, .unmarriedCommonLawUnderOneYear,
   .unmarriedCommonLawAtLeastOneYear, .other]

-- Only the relationship eligibility branch is modeled; other statutory
-- prerequisites are explicit assumptions, not silently discharged facts.
def relationshipEligibleBeforeExpansion : Relationship → Bool
  | .married => true
  | _ => false

def relationshipEligibleAfterExpansion : Relationship → Bool
  | .married | .unmarriedCommonLawAtLeastOneYear => true
  | _ => false

-- Either permitted s.66 documentary route still presupposes an actual marriage.
def marriageActuallyOccurred : Relationship → Bool
  | .married => true
  | _ => false

def civilMarriageEvidenceStructurallyPossible (r : Relationship) : Bool :=
  marriageActuallyOccurred r

def substituteMarriageEvidenceStructurallyPossible (r : Relationship) : Bool :=
  marriageActuallyOccurred r

def currentRelationshipEvidenceGate (r : Relationship) : Bool :=
  civilMarriageEvidenceStructurallyPossible r ||
    substituteMarriageEvidenceStructurallyPossible r

def blockedEligibleCases (eligible evidence : Relationship → Bool) : List Relationship :=
  relationshipCases.filter (fun r => eligible r && !(evidence r))

def blockedBefore : List Relationship :=
  blockedEligibleCases relationshipEligibleBeforeExpansion currentRelationshipEvidenceGate

def blockedAfter : List Relationship :=
  blockedEligibleCases relationshipEligibleAfterExpansion currentRelationshipEvidenceGate

theorem originalRelationshipBranchHasNoGap : blockedBefore = [] := by
  decide

theorem expandedBranchExposesOneGap :
    blockedAfter = [.unmarriedCommonLawAtLeastOneYear] := by
  decide

theorem oneYearCommonLawRelationshipIsStatutorilyIncluded :
    relationshipEligibleAfterExpansion .unmarriedCommonLawAtLeastOneYear = true := by
  decide

theorem unmarriedPartnerCannotTruthfullySupplyEitherMarriageProof :
    currentRelationshipEvidenceGate .unmarriedCommonLawAtLeastOneYear = false := by
  decide

theorem missingCertificateSubstituteDoesNotSupplyAMissingMarriage :
    substituteMarriageEvidenceStructurallyPossible .unmarriedCommonLawAtLeastOneYear = false := by
  decide

theorem marriedCasePassesThisEvidenceGate :
    currentRelationshipEvidenceGate .married = true := by
  decide

theorem underOneYearIsNotAnEligibleMissingBranch :
    relationshipEligibleAfterExpansion .unmarriedCommonLawUnderOneYear = false := by
  decide

-- Illustrative repair, not enacted text or an actual government draft:
-- allow truthful proof of the qualifying common-law relationship as an
-- alternative to marriage evidence. Actual evidence standards, time limits,
-- actuarial rules and all other drafting work remain outside this model.
def hypotheticalRelationshipEvidenceGate : Relationship → Bool
  | .unmarriedCommonLawAtLeastOneYear => true
  | r => currentRelationshipEvidenceGate r

theorem illustrativeRepairClosesThisGap :
    blockedEligibleCases relationshipEligibleAfterExpansion
      hypotheticalRelationshipEvidenceGate = [] := by
  decide

theorem illustrativeRepairDoesNotAdmitUnderOneYear :
    hypotheticalRelationshipEvidenceGate .unmarriedCommonLawUnderOneYear = false := by
  decide

theorem illustrativeRepairDoesNotAdmitUnrelatedPerson :
    hypotheticalRelationshipEvidenceGate .other = false := by
  decide

-- Executable semantic lint, driven by explicitly normalized and reviewed rules.
#eval blockedBefore
#eval blockedAfter
#eval blockedEligibleCases relationshipEligibleAfterExpansion
  hypotheticalRelationshipEvidenceGate

#print axioms originalRelationshipBranchHasNoGap
#print axioms expandedBranchExposesOneGap
#print axioms oneYearCommonLawRelationshipIsStatutorilyIncluded
#print axioms unmarriedPartnerCannotTruthfullySupplyEitherMarriageProof
#print axioms missingCertificateSubstituteDoesNotSupplyAMissingMarriage
#print axioms marriedCasePassesThisEvidenceGate
#print axioms underOneYearIsNotAnEligibleMissingBranch
#print axioms illustrativeRepairClosesThisGap
#print axioms illustrativeRepairDoesNotAdmitUnderOneYear
#print axioms illustrativeRepairDoesNotAdmitUnrelatedPerson

end CanadaLaw.SemanticReview.PensionElection
