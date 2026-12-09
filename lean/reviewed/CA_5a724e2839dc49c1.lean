import CanadaLaw.Generated.Nodes00560
open CanadaLaw.Corpus.Generated
namespace CanadaLaw.Corpus.Reviewed
-- CA-REVIEW-005: structural source witness, not a legal contradiction.
theorem duplicate_CA_5a724e2839dc49c1 :
    node0560274.id ≠ node0560275.id ∧
    node0560274.documentIndex = node0560275.documentIndex ∧
    node0560274.parentPlusOne = node0560275.parentPlusOne ∧
    node0560274.parentPlusOne ≠ 0 ∧
    node0560274.kind = node0560275.kind ∧
    node0560274.label = node0560275.label ∧
    node0560274.citation = node0560275.citation ∧
    node0560274.text ≠ node0560275.text := by decide
end CanadaLaw.Corpus.Reviewed
