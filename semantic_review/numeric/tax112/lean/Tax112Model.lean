import Tax112Sources

set_option maxRecDepth 100000
set_option maxHeartbeats 2000000

/-!
Selected literal semantics of ITA 112(2.4)(b)(i), not a tax-liability calculator.
The two authentic language versions must be interpreted together in law. This
model deliberately compares their independently read cross-reference predicates.
It does not assert that a taxpayer can elect a language or obtain a deduction.

The source-to-model interpretation is manual and documented in ../REVIEW.md.
`recognizeOmission` only recognizes the exact two reviewed normalized clauses;
an unfamiliar clause returns `none`. All other legal predicates are explicit
inputs. The toy companies have simple voting shares and no trust or alternative
relationship. The option is a pre-existing commercial right, unless a control
fixture explicitly sets the statutory anti-avoidance purpose predicate to true.
-/

namespace Tax112Review

inductive OmittedParagraph where
  | optionDeeming2515b
  | trustArmsLength2511b
  deriving DecidableEq, Repr

def englishClause : String :=
  "an obligation of an investor to make payments that are required to be included, in whole or in part, in computing the income of the issuer, other than an obligation of a corporation that, immediately before the subject share was issued, would be related to the corporation that issued the subject share if this Act were read without reference to paragraph 251(5)(b), or"

def frenchClause : String :=
  "l’obligation d’un investisseur de faire des versements à inclure, en totalité ou en partie, dans le calcul du revenu de l’émetteur — à l’exception de l’obligation d’une société qui, juste avant l’émission de l’action, serait liée à la société émettrice compte non tenu l’alinéa 251(1)b) —,"

def recognizeOmission (text : String) : Option OmittedParagraph :=
  if text = englishClause then some .optionDeeming2515b
  else if text = frenchClause then some .trustArmsLength2511b
  else none

def englishSource := Tax112Sources.node216680
def frenchSource := Tax112Sources.node1025641

theorem englishReferenceBoundToImportedText :
    recognizeOmission englishSource.ownText = some .optionDeeming2515b := by decide

theorem frenchReferenceBoundToImportedText :
    recognizeOmission frenchSource.ownText = some .trustArmsLength2511b := by decide

theorem sameProvisionDifferentLiteralTargets :
    englishSource.citation = "112(2.4)(b)(i)" ∧
    frenchSource.citation = englishSource.citation ∧
    recognizeOmission englishSource.ownText ≠ recognizeOmission frenchSource.ownText := by decide

-- Facts immediately before issue of the subject share. The voting-share model
-- assumes one ordinary board-election vote per existing share, no special
-- constating-document or unanimous-shareholder-agreement control restrictions, and a
-- single corporate person holding the selected right. It covers only this
-- simple sufficient control case, not the full legal doctrine of control.
structure CorporateFacts where
  issuedVotingShares : Nat
  ownedVotingShares : Nat
  optionShares : Nat
  optionRightExists : Bool
  deathBankruptcyDisabilityException : Bool
  otherwiseRelated : Bool
  avoidancePurpose11229 : Bool
  deriving DecidableEq, Repr

def votingMajority (votes total : Nat) : Bool :=
  decide (0 < total ∧ total < 2 * votes)

def actualControl (f : CorporateFacts) : Bool :=
  votingMajority f.ownedVotingShares f.issuedVotingShares

def optionDeemedControl (f : CorporateFacts) : Bool :=
  f.optionRightExists && !f.deathBankruptcyDisabilityException &&
    votingMajority (f.ownedVotingShares + f.optionShares) f.issuedVotingShares

-- In the selected two-company/no-trust situation, omitting 251(1)(b) removes
-- no corporate relationship rule; it retains the option rule in 251(5)(b).
def relatedBeforePurposeOverride (omitted : OmittedParagraph) (f : CorporateFacts) : Bool :=
  actualControl f || f.otherwiseRelated ||
    (omitted == .trustArmsLength2511b && optionDeemedControl f)

def relatedObligationException (omitted : OmittedParagraph) (f : CorporateFacts) : Bool :=
  relatedBeforePurposeOverride omitted f && !f.avoidancePurpose11229

-- Each Boolean summarizes the complete stated factual condition, with its
-- qualifications. These are assumptions, not conclusions about a transaction.
structure TransactionFacts where
  qualifyingCorporateDividend : Bool
  nonExemptShare : Bool
  investmentIncomeTaxComparison11225 : Bool
  securedLossUndertaking11224a : Bool
  propertyReceivedUnder11224b : Bool
  investorObligationIncomePayments11224bi : Bool
  revertingIncomeRight11224bii : Bool
  acquiredInIssueOrAcquisitionSeries : Bool
  deriving DecidableEq, Repr

def selectedDenial (omitted : OmittedParagraph) (f : CorporateFacts)
    (t : TransactionFacts) : Bool :=
  t.qualifyingCorporateDividend && t.nonExemptShare &&
    t.investmentIncomeTaxComparison11225 &&
    (t.securedLossUndertaking11224a ||
      (t.propertyReceivedUnder11224b && t.acquiredInIssueOrAcquisitionSeries &&
        ((t.investorObligationIncomePayments11224bi && !relatedObligationException omitted f) ||
          t.revertingIncomeRight11224bii)))

def readException (source : Tax112Sources.RawNode) (f : CorporateFacts) : Option Bool :=
  (recognizeOmission source.ownText).map (fun omitted => relatedObligationException omitted f)

def readSelectedDenial (source : Tax112Sources.RawNode) (f : CorporateFacts)
    (t : TransactionFacts) : Option Bool :=
  (recognizeOmission source.ownText).map (fun omitted => selectedDenial omitted f t)

-- Illustrative source-model witness. These are constructed facts, not a real
-- taxpayer. No current ownership; unconditional option over all 100 voting
-- existing shares; no other relationship. The FULL 112(2.9) purpose test is
-- independently stipulated false, not inferred from the commercial label.
-- Mixed commercial and avoidance purposes would require their own assessment.
def commercialOptionPair : CorporateFacts :=
  ⟨100, 0, 100, true, false, false, false⟩

-- Assumes the 112(2.5) statutory comparison is established. No amount of tax,
-- loss, deduction, interest or investment return is computed or asserted.
def selectedTransaction : TransactionFacts :=
  ⟨true, true, true, false, true, true, false, true⟩

theorem witnessHasValidShareCounts :
    0 < commercialOptionPair.issuedVotingShares ∧
    commercialOptionPair.ownedVotingShares + commercialOptionPair.optionShares ≤
      commercialOptionPair.issuedVotingShares := by decide

theorem optionWitnessHasNoActualButHasDeemedControl :
    actualControl commercialOptionPair = false ∧
    optionDeemedControl commercialOptionPair = true := by decide

theorem relatedObligationExceptionsDiffer :
    readException englishSource commercialOptionPair = some false ∧
    readException frenchSource commercialOptionPair = some true := by decide

theorem selectedLiteralDenialPredicatesDiffer :
    readSelectedDenial englishSource commercialOptionPair selectedTransaction = some true ∧
    readSelectedDenial frenchSource commercialOptionPair selectedTransaction = some false := by decide

theorem antiAvoidanceOverrideRemovesWitnessDifference :
    let f := { commercialOptionPair with avoidancePurpose11229 := true }
    readSelectedDenial englishSource f selectedTransaction = some true ∧
    readSelectedDenial frenchSource f selectedTransaction = some true := by decide

theorem absenceOf11225ScopeRemovesWitnessDifference :
    let t := { selectedTransaction with investmentIncomeTaxComparison11225 := false }
    readSelectedDenial englishSource commercialOptionPair t = some false ∧
    readSelectedDenial frenchSource commercialOptionPair t = some false := by decide

theorem genuinelyRelatedCompaniesAgreeInThisModel :
    let f := { commercialOptionPair with ownedVotingShares := 100, optionShares := 0, optionRightExists := false }
    readSelectedDenial englishSource f selectedTransaction = some false ∧
    readSelectedDenial frenchSource f selectedTransaction = some false := by decide

theorem noOptionAndNoRelationshipAgreeInThisModel :
    let f := { commercialOptionPair with optionRightExists := false }
    readSelectedDenial englishSource f selectedTransaction = some true ∧
    readSelectedDenial frenchSource f selectedTransaction = some true := by decide

theorem statutoryOptionContingencyExceptionRemovesWitnessDifference :
    let f := { commercialOptionPair with deathBankruptcyDisabilityException := true }
    readSelectedDenial englishSource f selectedTransaction = some true ∧
    readSelectedDenial frenchSource f selectedTransaction = some true := by decide

theorem exemptShareRemovesWitnessDifference :
    let t := { selectedTransaction with nonExemptShare := false }
    readSelectedDenial englishSource commercialOptionPair t = some false ∧
    readSelectedDenial frenchSource commercialOptionPair t = some false := by decide

theorem independentSecuredUndertakingRemovesWitnessDifference :
    let t := { selectedTransaction with securedLossUndertaking11224a := true }
    readSelectedDenial englishSource commercialOptionPair t = some true ∧
    readSelectedDenial frenchSource commercialOptionPair t = some true := by decide

theorem unknownTextIsNotAssignedAMeaning :
    recognizeOmission "unreviewed statutory clause" = none := by decide

end Tax112Review

#print axioms Tax112Review.englishReferenceBoundToImportedText
#print axioms Tax112Review.frenchReferenceBoundToImportedText
#print axioms Tax112Review.sameProvisionDifferentLiteralTargets
#print axioms Tax112Review.witnessHasValidShareCounts
#print axioms Tax112Review.optionWitnessHasNoActualButHasDeemedControl
#print axioms Tax112Review.relatedObligationExceptionsDiffer
#print axioms Tax112Review.selectedLiteralDenialPredicatesDiffer
#print axioms Tax112Review.antiAvoidanceOverrideRemovesWitnessDifference
#print axioms Tax112Review.absenceOf11225ScopeRemovesWitnessDifference
#print axioms Tax112Review.genuinelyRelatedCompaniesAgreeInThisModel
#print axioms Tax112Review.noOptionAndNoRelationshipAgreeInThisModel
#print axioms Tax112Review.statutoryOptionContingencyExceptionRemovesWitnessDifference
#print axioms Tax112Review.exemptShareRemovesWitnessDifference
#print axioms Tax112Review.independentSecuredUndertakingRemovesWitnessDifference
#print axioms Tax112Review.unknownTextIsNotAssignedAMeaning
