import Std
import SelectedSources

/-!
Small, manually reviewed models for two CONTROLS and one unresolved candidate.
They do not turn the selected source text into complete legal semantics.
See ../REVIEW.md and ../source_binding.json for source identity and assumptions.
No claims of current conflicting legal duties are made by this module.
-/

namespace SemanticReview.Numeric

namespace TrailerDormancy

/-- Recognizes only the two exact selected clauses, not general legal language. -/
def selectedClauseYear (text : String) : Option Nat :=
  if text == "for the 2020 model year, 5.1 kg/t or less, or" then some 2020
  else if text == "pour l’année de modèle 2021, au plus 5,1 kg/t," then some 2021
  else none

theorem englishSourceYear :
    selectedClauseYear SelectedSources.node588938.ownText = some 2020 := by decide

theorem frenchSourceYear :
    selectedClauseYear SelectedSources.node1349315.ownText = some 2021 := by decide

theorem selectedSourceYearsDiffer :
    selectedClauseYear SelectedSources.node588938.ownText ≠
    selectedClauseYear SelectedSources.node1349315.ownText := by decide

/-- Selected ceilings only. Resistance is an integer number of tenths of kg/t.
No inference about unmodeled obligations or an overall permission is intended. -/
def englishSelectedCeilings (year resistanceTenths : Nat) : Prop :=
  (year = 2020 → resistanceTenths ≤ 51) ∧
  (2021 ≤ year → resistanceTenths ≤ 47)

def frenchSelectedCeilings (year resistanceTenths : Nat) : Prop :=
  (year = 2021 → resistanceTenths ≤ 51) ∧
  (2021 ≤ year → resistanceTenths ≤ 47)

theorem raw2020Witness :
    frenchSelectedCeilings 2020 60 ∧ ¬ englishSelectedCeilings 2020 60 := by
  simp [frenchSelectedCeilings, englishSelectedCeilings]

/-- The overlapping French 2021 ceilings are compatible; the tighter one wins
under the stated conjunctive model. This is not an unsatisfiability witness. -/
theorem common2021Feasible :
    frenchSelectedCeilings 2021 47 ∧ englishSelectedCeilings 2021 47 := by
  simp [frenchSelectedCeilings, englishSelectedCeilings]

theorem raw2021Equivalent (r : Nat) :
    frenchSelectedCeilings 2021 r ↔ englishSelectedCeilings 2021 r := by
  simp [frenchSelectedCeilings, englishSelectedCeilings]
  omega

/-- This models the operative override as an explicit input. The legal fact that
the October 2026 interim order applies is established by source review, not here. -/
def hasSelectedBreach (suspended : Bool) (p : Prop) : Prop :=
  suspended = false ∧ ¬ p

theorem suspensionRemovesSelectedBreach (p : Prop) :
    ¬ hasSelectedBreach true p := by
  simp [hasSelectedBreach]

end TrailerDormancy

namespace HistoricalEV

/-!
Known, government-acknowledged formula defect, corrected by interim orders
starting in October 2020 and permanently by SOR/2023-275 s.11(6).

Assume an in-scope 2017 fleet of 31,250 homogeneous all-electric passenger
automobiles, no additional allowances or alternative N2O/CH4 adjustments,
and a common positive fleet standard `s` in integer grams/mile after the
applicable rounding. The 2017 electric-vehicle multiplier is 2.5 = 5/2.
The corrected count is 78,125. The statutory mileage is 195,264 miles.
The selected count makes both results integers in megagrams, so this witness
does not depend on any tie-breaking convention for rounding credit amounts.

All figures for this hypothetical fleet are constructed inputs, not a claim
about any actual manufacturer's sales, credits, or damages.
-/

def physicalCount : Nat := 31250
def multiplierNumerator : Nat := 5
def multiplierDenominator : Nat := 2
def weightedCount : Nat := 78125
def lifetimeMiles : Nat := 195264
def gramsPerMegagram : Nat := 1000000

theorem countMultiplierExact :
    multiplierDenominator * weightedCount = multiplierNumerator * physicalCount := by
  decide

/-- The carbon numerator remains zero whether physical or multiplied counts are
used. Denominators are separately proved positive; no zero division is used. -/
theorem electricNumeratorsZero :
    0 * physicalCount = 0 ∧ 0 * weightedCount = 0 := by decide

theorem averageDenominatorsPositive :
    0 < physicalCount ∧ 0 < weightedCount := by decide

/-- The common footprint standard is unchanged by reweighting a homogeneous
fleet. These cross-products express both exact average equations. -/
theorem homogeneousStandard (s : Nat) :
    s * physicalCount = physicalCount * s ∧
    s * weightedCount = weightedCount * s := by
  constructor <;> exact Nat.mul_comm _ _

/-- Credits in megagrams for the selected fleet, after the exact division by
one million. The next two theorems justify that division without truncation. -/
def oldCredits (s : Nat) : Nat := 6102 * s
def correctedCredits (s : Nat) : Nat := 15255 * s

theorem oldFormulaExact (s : Nat) :
    s * physicalCount * lifetimeMiles = oldCredits s * gramsPerMegagram := by
  simp only [physicalCount, lifetimeMiles, oldCredits, gramsPerMegagram]
  omega

theorem correctedFormulaExact (s : Nat) :
    s * weightedCount * lifetimeMiles = correctedCredits s * gramsPerMegagram := by
  simp only [weightedCount, lifetimeMiles, correctedCredits, gramsPerMegagram]
  omega

theorem correctionHasMultiplierEffect (s : Nat) :
    2 * correctedCredits s = 5 * oldCredits s := by
  simp only [correctedCredits, oldCredits]
  omega

theorem correctedCreditsStrictlyGreater (s : Nat) (h : 0 < s) :
    oldCredits s < correctedCredits s := by
  simp only [oldCredits, correctedCredits]
  omega

/-- A zero-emission weighted average cannot itself supply additional credit
through the old formula's `B` term. -/
theorem zeroAverageCannotChangeOldResult (s bWithout bWith : Nat)
    (hWithout : bWithout = 0) (hWith : bWith = 0) :
    (s - bWithout) * physicalCount * lifetimeMiles =
    (s - bWith) * physicalCount * lifetimeMiles := by
  simp [hWithout, hWith]

end HistoricalEV

namespace OBPSUnresolved

/-- Exact nonnegative percentage represented as numerator/denominator, with
the denominator required to be positive. No rounding or division is performed. -/
structure ExactRatio where
  numerator : Nat
  denominator : Nat
  denominatorPositive : 0 < denominator

def materialityPercent (absoluteError reportedAmount : Nat) : Option ExactRatio :=
  if h : 0 < reportedAmount then
    some ⟨absoluteError * 100, reportedAmount, h⟩
  else
    none

theorem zeroReportUndefined (error : Nat) :
    materialityPercent error 0 = none := by
  simp [materialityPercent]

theorem positiveReportDefined (error reported : Nat) (h : 0 < reported) :
    ∃ r, materialityPercent error reported = some r := by
  exact ⟨⟨error * 100, reported, h⟩, by simp [materialityPercent, h]⟩

theorem omittedTenThousandWitness :
    materialityPercent 10000 0 = none := by
  exact zeroReportUndefined 10000

end OBPSUnresolved

end SemanticReview.Numeric

#print axioms SemanticReview.Numeric.TrailerDormancy.englishSourceYear
#print axioms SemanticReview.Numeric.TrailerDormancy.frenchSourceYear
#print axioms SemanticReview.Numeric.TrailerDormancy.selectedSourceYearsDiffer
#print axioms SemanticReview.Numeric.TrailerDormancy.raw2020Witness
#print axioms SemanticReview.Numeric.TrailerDormancy.common2021Feasible
#print axioms SemanticReview.Numeric.TrailerDormancy.raw2021Equivalent
#print axioms SemanticReview.Numeric.TrailerDormancy.suspensionRemovesSelectedBreach
#print axioms SemanticReview.Numeric.HistoricalEV.countMultiplierExact
#print axioms SemanticReview.Numeric.HistoricalEV.electricNumeratorsZero
#print axioms SemanticReview.Numeric.HistoricalEV.averageDenominatorsPositive
#print axioms SemanticReview.Numeric.HistoricalEV.homogeneousStandard
#print axioms SemanticReview.Numeric.HistoricalEV.oldFormulaExact
#print axioms SemanticReview.Numeric.HistoricalEV.correctedFormulaExact
#print axioms SemanticReview.Numeric.HistoricalEV.correctionHasMultiplierEffect
#print axioms SemanticReview.Numeric.HistoricalEV.correctedCreditsStrictlyGreater
#print axioms SemanticReview.Numeric.HistoricalEV.zeroAverageCannotChangeOldResult
#print axioms SemanticReview.Numeric.OBPSUnresolved.zeroReportUndefined
#print axioms SemanticReview.Numeric.OBPSUnresolved.positiveReportDefined
#print axioms SemanticReview.Numeric.OBPSUnresolved.omittedTenThousandWitness
