import CanadaLaw.Logic
import CanadaLaw.Intervals

/-!
SYNTHETIC regression fixtures below are invented to test the engine. They are
not extracted Canadian rules and are not findings about Canadian legislation.
-/
namespace CanadaLaw.Synthetic

private def noException : Formula n := .not .truth

def required : Rule 2 1 := {
  id := "SYNTHETIC-required"
  sourceUri := "synthetic://fixture/obligation"
  action := ⟨0, by decide⟩
  effect := .obligatory
  scope := .truth
  condition := .atom ⟨0, by decide⟩
  exception := .atom ⟨1, by decide⟩
}

def prohibited : Rule 2 1 := {
  id := "SYNTHETIC-prohibited"
  sourceUri := "synthetic://fixture/prohibition"
  action := ⟨0, by decide⟩
  effect := .forbidden
  scope := .truth
  condition := .atom ⟨0, by decide⟩
  exception := noException
}

def rules : List (Rule 2 1) := [required, prohibited]

def higherPriority : Rule 2 1 := { prohibited with
  id := "SYNTHETIC-higher-priority-prohibition"
  priority := 1
}

def disjointProhibition : Rule 2 1 := { prohibited with
  id := "SYNTHETIC-disjoint-prohibition"
  condition := .not (.atom ⟨0, by decide⟩)
}

/-- Equal-priority opposing demands overlap in one admissible world. -/
theorem overlapping_demands_conflict : hasConflict rules .truth = true := by decide

/-- Restricting to worlds where the explicit exception applies removes conflict. -/
theorem exception_prevents_conflict :
    hasConflict rules (.atom ⟨1, by decide⟩) = false := by decide

/-- A strictly higher opposing rule suppresses the lower rule in this model. -/
theorem explicit_priority_resolves_conflict :
    hasConflict [required, higherPriority] .truth = false := by decide

/-- Demands in disjoint contexts are not contradictory. -/
theorem disjoint_contexts_are_consistent :
    hasConflict [required, disjointProhibition] .truth = false := by decide

/-- If the triggering condition never holds, no modeled demand is active. -/
theorem inactive_context_is_consistent :
    hasConflict rules (.not (.atom ⟨0, by decide⟩)) = false := by decide

/-- The checker emits exactly one diagnostic for this two-atom fixture. -/
theorem fixture_witness_count : (witnesses rules .truth).length = 1 := by decide

/-- Numeric constraint intersection uses exact integers, not sampled values. -/
theorem synthetic_numeric_conflict :
    (IntInterval.intersect ⟨0, 5⟩ ⟨7, 7⟩).isEmpty = true := by decide

end CanadaLaw.Synthetic
