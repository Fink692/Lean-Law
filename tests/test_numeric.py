import unittest
from fractions import Fraction
from canadalaw.numeric import screen_text,parse_number

class UnitPairTests(unittest.TestCase):
    def test_exact_inequality_photo_dimensions(self):
        r=screen_text('at least 30 mm (1.375 inches) in length','eng')[0]
        self.assertEqual(r['classification'],'large_unequal_unit_pair_candidate')
        self.assertEqual(r['right_base_units']['decimal'],34.925)
        self.assertFalse(r['legal_contradiction_proved'])
    def test_thousands_are_not_truncated(self):
        r=screen_text('nominal length of 1 200 mm (48 inches)','eng')[0]
        self.assertEqual(r['left_base_units']['decimal'],1200)
        self.assertEqual(r['classification'],'explicitly_nominal_or_approximate')
    def test_fractional_digit_groups_are_preserved(self):
        r=screen_text('at least 8.229 6 m (27 feet)','eng')[0]
        self.assertEqual(r['classification'],'exact_equality')
    def test_rounding_not_claimed_as_discrepancy(self):
        r=screen_text('25 mm (1 inch)','eng')[0]
        self.assertEqual(r['classification'],'rounding_intervals_overlap')
    def test_french_decimal_comma(self):
        r=screen_text('au moins 30 mm (1,375 pouces)','fra')[0]
        self.assertEqual(r['right_base_units']['decimal'],34.925)
    def test_english_thousands(self):
        self.assertEqual(parse_number('14,000','eng')[0],Fraction(14000))
    def test_different_dimensions_not_compared(self):
        self.assertEqual(screen_text('30 kg (20 inches)','eng'),[])
    def test_compound_imperial_dimensions_are_not_scalar_pairs(self):
        self.assertEqual(screen_text('0.6 m (1 ft 11 in)','eng'),[])
    def test_rectangular_dimensions_are_not_scalar_pairs(self):
        self.assertEqual(screen_text('21,6 cm sur 27,9 cm (8,5 po x 11 po)','fra'),[])

if __name__=='__main__':unittest.main()
