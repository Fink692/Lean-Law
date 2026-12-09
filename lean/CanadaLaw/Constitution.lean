import CanadaLaw.Intervals

/-!
A MANUALLY SELECTED, BOUNDED MODEL of Constitution Act, 1982, section 4,
restricted to the House of Commons. This is not a full constitutional theory.

Official source: https://laws.justice.gc.ca/eng/Const/page-12.html#s-4
French source:   https://laws.justice.gc.ca/fra/Const/page-12.html#s-4

Section 4(1)'s time origin is the date fixed for return of the general-election
writs, not polling day or the first sitting. We model integer numbers of complete
years, and do NOT convert a legal year to 365 days. The ordinary cap is five.
Section 4(2) concerns real OR apprehended war, invasion or insurrection; an
extension must be enacted by Parliament and opposed by no more than one-third
of House members. The denominator is members, not votes cast.

The hypothetical bill is a plain statute imposing a seven-year term in an
ordinary context. It is NOT an actual bill or a constitutional amendment.
Satisfying these modeled conditions alone does not prove a bill lawful: section
1, constitutional amendment powers, judicial interpretation, facts, other laws,
and the text's complete meaning are outside this demonstration.
-/
namespace CanadaLaw.Constitution

structure HouseContext where
  qualifyingRealOrApprehendedEmergency : Bool
  continuationEnactedByParliament : Bool
  opposingMemberVotes : Nat
  totalHouseMembers : Nat
  deriving Repr, DecidableEq

/-- This checks only the conditions selected from section 4(2). -/
def HouseContext.selectedExceptionConditions (context : HouseContext) : Bool :=
  context.qualifyingRealOrApprehendedEmergency &&
  context.continuationEnactedByParliament &&
  decide (3 * context.opposingMemberVotes ≤ context.totalHouseMembers)

/-- Ordinary whole-year duration bounds measured from the statutory time origin. -/
def ordinaryTermBounds : IntInterval := ⟨0, 5⟩

/-- A narrow constraint, not a general legal-validity predicate. -/
def MeetsSelectedTermConstraint (context : HouseContext) (wholeYears : Int) : Prop :=
  0 ≤ wholeYears ∧
    (wholeYears ≤ 5 ∨ context.selectedExceptionConditions = true)

/-- Compare a stipulated term length with the ordinary cap, retaining the exception. -/
def hypotheticalTermBillConflict (context : HouseContext) (wholeYears : Int) : Bool :=
  !(context.selectedExceptionConditions) &&
    (ordinaryTermBounds.intersect ⟨wholeYears, wholeYears⟩).isEmpty

theorem hypothetical_bill_conflict_sound {context : HouseContext} {wholeYears : Int}
    (h : hypotheticalTermBillConflict context wholeYears = true) :
    ¬ MeetsSelectedTermConstraint context wholeYears := by
  simp only [hypotheticalTermBillConflict, Bool.and_eq_true, Bool.not_eq_true] at h
  rcases h with ⟨hexception, hempty⟩
  intro hc
  rcases hc with ⟨hnonneg, hcap | hexceptionTrue⟩
  · exact interval_conflict_sound hempty
      ⟨wholeYears, ⟨hnonneg, hcap⟩, ⟨Int.le_refl _, Int.le_refl _⟩⟩
  · simp [hexceptionTrue] at hexception

/-- Seat/vote counts here are illustrative; this is not a claim about today's House. -/
def ordinaryContext : HouseContext := ⟨false, false, 0, 300⟩
def emergencyOneThirdOpposed : HouseContext := ⟨true, true, 100, 300⟩
def emergencyMoreThanOneThirdOpposed : HouseContext := ⟨true, true, 101, 300⟩
def emergencyNoEnactment : HouseContext := ⟨true, false, 0, 300⟩

theorem hypothetical_seven_year_ordinary_bill_flagged :
    hypotheticalTermBillConflict ordinaryContext 7 = true := by decide

theorem ordinary_five_year_term_meets_selected_constraint :
    MeetsSelectedTermConstraint ordinaryContext 5 := by
  unfold MeetsSelectedTermConstraint
  decide

theorem exception_at_exactly_one_third_is_preserved :
    hypotheticalTermBillConflict emergencyOneThirdOpposed 7 = false := by decide

theorem opposition_above_one_third_blocks_selected_exception :
    hypotheticalTermBillConflict emergencyMoreThanOneThirdOpposed 7 = true := by decide

theorem qualifying_emergency_alone_is_insufficient :
    hypotheticalTermBillConflict emergencyNoEnactment 7 = true := by decide

end CanadaLaw.Constitution
