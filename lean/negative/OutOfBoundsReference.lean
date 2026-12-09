import CanadaLaw

-- This reference to index 1 in a one-node table MUST fail.
def syntheticOutOfBoundsReference : CanadaLaw.ResolvedRef 1 := {
  source := ⟨0, by decide⟩
  target := ⟨1, by decide⟩
  evidenceId := "SYNTHETIC-invalid-reference"
}
