import CanadaLaw

-- This deliberately false statement MUST fail kernel-backed elaboration.
theorem false_consistency_claim :
    CanadaLaw.hasConflict CanadaLaw.Synthetic.rules .truth = false := by decide
