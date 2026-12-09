import CanadaLaw.Generated.Nodes00897
open CanadaLaw.Corpus.Generated
namespace CanadaLaw.Corpus.Reviewed
-- CA-REVIEW-001: structural source witness, not a legal contradiction.
theorem duplicate_CA_5955a82d9fd68884 :
    node0897796.id ≠ node0897797.id ∧
    node0897796.documentIndex = node0897797.documentIndex ∧
    node0897796.parentPlusOne = node0897797.parentPlusOne ∧
    node0897796.parentPlusOne ≠ 0 ∧
    node0897796.kind = node0897797.kind ∧
    node0897796.label = node0897797.label ∧
    node0897796.citation = node0897797.citation ∧
    node0897796.text ≠ node0897797.text := by decide
end CanadaLaw.Corpus.Reviewed
