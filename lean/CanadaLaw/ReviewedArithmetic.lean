import CanadaLaw.Structures

/-!
Exact arithmetic for the independently reviewed unit-pair discrepancy in
Firearms Licences Regulations, SOR/98-199, paragraph 14(1)(b).

Source: https://laws-lois.justice.gc.ca/eng/regulations/SOR-98-199/section-14.html
Original: Canada Gazette Part II, 15 April 1998, vol.132 no.8, printed p.1188.
The paired text says 30 mm (1.375 inches). The international inch is exactly
25.4 mm. We use integer micrometres, avoiding floating-point arithmetic.

This proves unequal stated thresholds and a distinguishing example. The two
lower bounds ARE jointly satisfiable. It does NOT prove inconsistent duties,
choose the legally controlling unit, or decide any licence application.
-/
namespace CanadaLaw.ReviewedArithmetic

def micrometresPerInch : Nat := 25400
def metricPhotoMinimum : Nat := 30000
def imperialPhotoMinimum : Nat := 1375 * micrometresPerInch / 1000

theorem exact_conversion : imperialPhotoMinimum = 34925 := by decide

theorem printed_thresholds_unequal : metricPhotoMinimum ≠ imperialPhotoMinimum := by decide

theorem distinguishing_32mm_example :
    metricPhotoMinimum ≤ 32000 ∧ ¬ imperialPhotoMinimum ≤ 32000 := by decide

theorem both_lower_bounds_are_satisfiable :
    ∃ size : Nat, metricPhotoMinimum ≤ size ∧ imperialPhotoMinimum ≤ size := by
  exact ⟨34925, by decide, by decide⟩

#print axioms exact_conversion
#print axioms printed_thresholds_unequal
#print axioms distinguishing_32mm_example
#print axioms both_lower_bounds_are_satisfiable

end CanadaLaw.ReviewedArithmetic
