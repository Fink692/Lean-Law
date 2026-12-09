import Std

namespace CanadaLaw

/-- Closed, integer-valued interval. Units must be supplied consistently by the model. -/
structure IntInterval where
  lower : Int
  upper : Int
  deriving Repr, DecidableEq

def IntInterval.Contains (bounds : IntInterval) (value : Int) : Prop :=
  bounds.lower ≤ value ∧ value ≤ bounds.upper

def IntInterval.isEmpty (bounds : IntInterval) : Bool := decide (bounds.upper < bounds.lower)

def IntInterval.intersect (a b : IntInterval) : IntInterval :=
  ⟨max a.lower b.lower, min a.upper b.upper⟩

theorem interval_empty_iff (bounds : IntInterval) :
    bounds.isEmpty = true ↔ ¬ ∃ value, bounds.Contains value := by
  simp only [IntInterval.isEmpty, decide_eq_true_eq, IntInterval.Contains]
  constructor
  · intro h ⟨value, hlo, hhi⟩
    omega
  · intro h
    by_cases hn : bounds.upper < bounds.lower
    · exact hn
    · exact False.elim (h ⟨bounds.lower, by omega⟩)

theorem interval_intersect_iff (a b : IntInterval) (value : Int) :
    (a.intersect b).Contains value ↔ a.Contains value ∧ b.Contains value := by
  simp only [IntInterval.intersect, IntInterval.Contains, Int.max_def, Int.min_def]
  split <;> split <;> omega

theorem interval_conflict_sound {a b : IntInterval}
    (h : (a.intersect b).isEmpty = true) :
    ¬ ∃ value, a.Contains value ∧ b.Contains value := by
  intro hboth
  rcases hboth with ⟨value, ha, hb⟩
  exact (interval_empty_iff (a.intersect b)).mp h ⟨value, (interval_intersect_iff a b value).mpr ⟨ha, hb⟩⟩

/-- If nonempty, the lower endpoint is an explicit witness. -/
theorem interval_nonempty_witness {bounds : IntInterval}
    (h : bounds.isEmpty = false) : bounds.Contains bounds.lower := by
  simp only [IntInterval.isEmpty, decide_eq_false_iff_not] at h
  simp only [IntInterval.Contains]
  omega

end CanadaLaw
