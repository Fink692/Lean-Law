import CanadaLaw.Generated.Nodes00161
open CanadaLaw.Corpus.Generated
namespace CanadaLaw.Corpus.Reviewed
-- CA-REVIEW-004: structural source witness, not a legal contradiction.
theorem duplicate_CA_55b443a03a64855f :
    node0161454.id ≠ node0161455.id ∧
    node0161454.documentIndex = node0161455.documentIndex ∧
    node0161454.parentPlusOne = node0161455.parentPlusOne ∧
    node0161454.parentPlusOne ≠ 0 ∧
    node0161454.kind = node0161455.kind ∧
    node0161454.label = node0161455.label ∧
    node0161454.citation = node0161455.citation ∧
    node0161454.text ≠ node0161455.text := by decide
end CanadaLaw.Corpus.Reviewed
