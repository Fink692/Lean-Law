import CanadaLaw.Generated.Nodes00802
open CanadaLaw.Corpus.Generated
namespace CanadaLaw.Corpus.Reviewed
-- CA-REVIEW-002: structural source witness, not a legal contradiction.
theorem duplicate_CA_9ba0507b3fdc2be6 :
    node0802112.id ≠ node0802113.id ∧
    node0802112.documentIndex = node0802113.documentIndex ∧
    node0802112.parentPlusOne = node0802113.parentPlusOne ∧
    node0802112.parentPlusOne ≠ 0 ∧
    node0802112.kind = node0802113.kind ∧
    node0802112.label = node0802113.label ∧
    node0802112.citation = node0802113.citation ∧
    node0802112.text ≠ node0802113.text := by decide
end CanadaLaw.Corpus.Reviewed
