import CanadaLaw.Generated.Nodes00085
open CanadaLaw.Corpus.Generated
namespace CanadaLaw.Corpus.Reviewed
-- CA-REVIEW-001: structural source witness, not a legal contradiction.
theorem duplicate_CA_a8bdddcadad99d50 :
    node0085656.id ≠ node0085657.id ∧
    node0085656.documentIndex = node0085657.documentIndex ∧
    node0085656.parentPlusOne = node0085657.parentPlusOne ∧
    node0085656.parentPlusOne ≠ 0 ∧
    node0085656.kind = node0085657.kind ∧
    node0085656.label = node0085657.label ∧
    node0085656.citation = node0085657.citation ∧
    node0085656.text ≠ node0085657.text := by decide
end CanadaLaw.Corpus.Reviewed
