import CanadaLaw.CorpusSchema
open CanadaLaw.Corpus
def fixtureNode : Node := ⟨0,0,0,.section,.body,.present,"1","1","synthetic","synthetic","synthetic",1⟩
def fixtureReference : Reference := ⟨0,0,0,"synthetic","synthetic","resolved",1,1,"2","synthetic","synthetic","synthetic",1,"synthetic"⟩
def wrongIdentity : LinkedReference := ⟨fixtureReference,fixtureNode⟩
theorem incorrectlyClaimedMatch : linkedReferenceMatches 1 1 wrongIdentity = true := by decide
