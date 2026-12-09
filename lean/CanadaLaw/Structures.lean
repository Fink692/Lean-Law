import Std

namespace CanadaLaw

/-- A provenance-preserving structural record, not an assertion of legal meaning. -/
structure LegalNode where
  id : String
  document : String
  label : String
  status : String
  textSha256 : String
  sourceUri : String
  deriving Repr, DecidableEq

/-- Both endpoints have kernel-checked bounds. Their corpus correspondence is separate. -/
structure ResolvedRef (nodeCount : Nat) where
  source : Fin nodeCount
  target : Fin nodeCount
  evidenceId : String
  deriving Repr, DecidableEq

/-- A table's count is part of its type and checked against the actual array. -/
structure NodeTable (nodeCount : Nat) where
  nodes : Array LegalNode
  countCorrect : nodes.size = nodeCount

/-- A resolved reference can always be dereferenced in a matching table. -/
def NodeTable.get (table : NodeTable nodeCount) (index : Fin nodeCount) : LegalNode :=
  table.nodes[index.val]'(by rw [table.countCorrect]; exact index.isLt)

theorem reference_endpoints_bounded (reference : ResolvedRef nodeCount) :
    reference.source.val < nodeCount ∧ reference.target.val < nodeCount :=
  ⟨reference.source.isLt, reference.target.isLt⟩

/-- An explicit duplicate-label witness in a single flat section namespace. -/
def duplicateLabel (labels : Array String) (i j : Fin labels.size) : Bool :=
  decide (i ≠ j) && decide (labels[i] = labels[j])

theorem duplicateLabel_sound {labels : Array String} {i j : Fin labels.size}
    (h : duplicateLabel labels i j = true) :
    i ≠ j ∧ labels[i] = labels[j] := by
  simpa [duplicateLabel, Bool.and_eq_true] using h

/-- Missing in this exact supplied label table; not necessarily a legal error. -/
def missingLabel (labels : Array String) (target : String) : Bool :=
  !(labels.contains target)

theorem missingLabel_sound {labels : Array String} {target : String}
    (h : missingLabel labels target = true) : target ∉ labels := by
  simpa [missingLabel] using h

end CanadaLaw
