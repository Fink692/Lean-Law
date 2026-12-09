import Std

/-!
# Literal arithmetic in SOR/86-239, subsection 4(1)

This file proves arithmetic about manually interpreted printed rates.
It does not choose the legally payable rate, establish any actual transaction,
prove current application, or resolve equally authoritative bilingual texts.

Amounts are exact natural-number units of 1/10,000 Canadian dollar.
The English 2.5 cents equals 250 units; the current consolidated French
0,0025 dollar equals 25. The original Gazette French 0,025 dollar equals 250.
The input is a number of chargeable whole-pound units. The 1,000-pound witness
avoids interpreting aggregation and the phrase "or fraction thereof".
-/

namespace CanadaLaw.SemanticReview.TobaccoRates

def unitsPerDollar : Nat := 10000
def unitsPerCent : Nat := 100
def englishRate : Nat := 250
def frenchRate : Nat := 25
def originalFrenchRate : Nat := 250
def englishTotal (wholePounds : Nat) : Nat := englishRate * wholePounds
def frenchTotal (wholePounds : Nat) : Nat := frenchRate * wholePounds
def originalFrenchTotal (wholePounds : Nat) : Nat := originalFrenchRate * wholePounds

theorem dollar_cent_conversion : unitsPerDollar = 100 * unitsPerCent := by decide

-- 2.5 cents, written without a rational-valued numeral: twice the rate is 5 cents.
theorem english_rate_conversion : 2 * englishRate = 5 * unitsPerCent := by decide

-- 0.0025 dollars, written as 25 / 10,000 dollars.
theorem french_rate_conversion : 10000 * frenchRate = 25 * unitsPerDollar := by decide

theorem tenfold_rate : englishRate = 10 * frenchRate := by decide

theorem tenfold_total (wholePounds : Nat) :
    englishTotal wholePounds = 10 * frenchTotal wholePounds := by
  unfold englishTotal frenchTotal englishRate frenchRate
  omega

theorem every_positive_quantity_differs (wholePounds : Nat) (h : 0 < wholePounds) :
    englishTotal wholePounds ≠ frenchTotal wholePounds := by
  unfold englishTotal frenchTotal englishRate frenchRate
  omega

theorem thousand_pounds_english_is_25_dollars :
    englishTotal 1000 = 25 * unitsPerDollar := by decide

theorem thousand_pounds_french_is_250_cents :
    frenchTotal 1000 = 250 * unitsPerCent := by decide

theorem zero_quantity_equal_negative_control : englishTotal 0 = frenchTotal 0 := by decide

theorem original_rates_equal_negative_control : englishRate = originalFrenchRate := by decide

theorem original_totals_equal_negative_control (wholePounds : Nat) :
    englishTotal wholePounds = originalFrenchTotal wholePounds := by rfl

#print axioms dollar_cent_conversion
#print axioms english_rate_conversion
#print axioms french_rate_conversion
#print axioms tenfold_rate
#print axioms tenfold_total
#print axioms every_positive_quantity_differs
#print axioms thousand_pounds_english_is_25_dollars
#print axioms thousand_pounds_french_is_250_cents
#print axioms zero_quantity_equal_negative_control
#print axioms original_rates_equal_negative_control
#print axioms original_totals_equal_negative_control

end CanadaLaw.SemanticReview.TobaccoRates
