import Std

/-! Grounded semantic kernel for selected v2 examples. This module is separate
from the historical compiled corpus. It does not certify legal interpretation.
All legal predicates and statutory applicability are assumptions. -/
namespace CanadaLaw.SemanticV2

inductive Effect where
  | duty | prohibition | entitlement | permission | power | constitutive | exclusion
  deriving DecidableEq, Repr

/-- Conduct and legal status are distinct propositions. -/
structure GroundedCase where
  performed : Bool
  entitled : Bool
  authorised : Bool
  status : Bool

def satisfies (e : Effect) (w : GroundedCase) : Bool :=
  match e with
  | .duty => w.performed
  | .prohibition => !w.performed
  | .entitlement => w.entitled
  | .permission => w.entitled
  | .power => w.authorised
  | .constitutive => w.status
  | .exclusion => !w.status

theorem duty_prohibition_incompatible (w : GroundedCase) :
    ¬ (satisfies .duty w = true ∧ satisfies .prohibition w = true) := by
  cases h : w.performed <;> simp [satisfies, h]

/-- Entitlement does not require exercising it. -/
theorem entitled_without_conduct :
    satisfies .entitlement ⟨false, true, false, false⟩ = true ∧
    satisfies .duty ⟨false, true, false, false⟩ = false := by decide

/-- Canada Elections Act s.3, sufficient-condition branch only. -/
def electorTrigger (citizen : Bool) (age threshold : Nat) : Bool :=
  citizen && decide (threshold ≤ age)

theorem synthetic_voting_age_amendment_witness :
    electorTrigger true 17 18 = false ∧ electorTrigger true 17 16 = true := by decide

/-- Criminal Code s.13: the age bar is tested at the act/omission. -/
def convictionBar (ageAtEvent : Nat) : Bool := decide (ageAtEvent < 12)

theorem under_twelve_example : convictionBar 11 = true := by decide

theorem twelve_not_barred_by_this_test : convictionBar 12 = false := by decide

/-- Criminal Code s.16(1): the statutory incapacity tests are preclassified. -/
def mentalDisorderBar (disorder cannotAppreciate cannotKnowWrong : Bool) : Bool :=
  disorder && (cannotAppreciate || cannotKnowWrong)

theorem either_incapacity_limb :
    mentalDisorderBar true false true = true ∧ mentalDisorderBar true true false = true := by decide

/-- Interpretation Act s.27(1) and (2), distinct ordered dates encoded as days. -/
def countedDays (start finish : Nat) (clear : Bool) : Nat :=
  if clear then finish - start - 1 else finish - start

theorem clear_day_witness : countedDays 1 10 true = 8 := by decide

theorem ordinary_day_witness : countedDays 1 10 false = 9 := by decide

end CanadaLaw.SemanticV2
