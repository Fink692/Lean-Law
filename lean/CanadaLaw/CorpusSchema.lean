import Std

/-!
Structural encoding only. Text is preserved as data; it is not asserted as a
logical proposition. The source parser and snapshot selection are explicit
trust boundaries. The reference checker below proves exact identity against
these imported values, including document and normalized citation.
-/
namespace CanadaLaw.Corpus

inductive NodeKind where
  | clause | continuation | definition | document | formulaDefinition | heading
  | item | listItem | paragraph | preamble | provision | schedule | section
  | subclause | subparagraph | subsection | subsubclause | table | tableRow
  deriving Repr, DecidableEq, BEq

inductive NodeRegion where
  | body | document | editorial | enactingOrder | notInForceMaterial
  | quotedAmendment | relatedProvision | schedule
  deriving Repr, DecidableEq, BEq

inductive NodeStatus where
  | constitutionalConsolidation | notInForce | present | presentInConsolidation | repealed
  deriving Repr, DecidableEq, BEq

structure Document where
  id : String
  language : String
  instrumentKind : String
  title : String
  sourcePath : String
  sourceUri : String
  sourceSha256 : String
  currentDate : String
  lastAmended : String
  deriving Repr, DecidableEq

/-- A row's global ID is its index plus its shard's start. Parent zero means
none; other parent values are the global parent ID plus one. -/
structure Node where
  id : Nat
  documentIndex : Nat
  parentPlusOne : Nat
  kind : NodeKind
  region : NodeRegion
  status : NodeStatus
  label : String
  citation : String
  text : String
  textSha256 : String
  sourceXPath : String
  sourceLine : Nat
  deriving Repr, DecidableEq

/-- Retains both explicit and inferred annotations, including unresolved ones.
Zero target values mean absent; other values are the corresponding index plus one. -/
structure Reference where
  id : Nat
  source : Nat
  sourceDocumentIndex : Nat
  extraction : String
  scope : String
  resolution : String
  targetDocumentPlusOne : Nat
  targetNodePlusOne : Nat
  targetCitation : String
  referenceText : String
  referenceTextSha256 : String
  sourceXPath : String
  sourceLine : Nat
  targetDocumentName : String
  deriving Repr, DecidableEq

/-- Its type records its exact number of leaves. Balanced lookup avoids the
quadratic proof reduction associated with a large literal array. -/
inductive SizedTree (α : Type) : Nat → Type where
  | empty : SizedTree α 0
  | leaf (value : α) : SizedTree α 1
  | branch {leftSize rightSize : Nat} (left : SizedTree α leftSize)
      (right : SizedTree α rightSize) : SizedTree α (leftSize + rightSize)

def SizedTree.get : {size : Nat} → SizedTree α size → Fin size → α
  | _, .empty, index => Fin.elim0 index
  | _, .leaf value, _ => value
  | _, .branch (leftSize := leftSize) left right, index =>
    if h : index.val < leftSize then left.get ⟨index.val, h⟩
    else right.get ⟨index.val - leftSize, by omega⟩

def SizedTree.all (predicate : α → Bool) : {size : Nat} → SizedTree α size → Bool
  | _, .empty => true
  | _, .leaf value => predicate value
  | _, .branch left right => left.all predicate && right.all predicate

/-- A single checked all-test covers every indexed imported record. -/
theorem SizedTree.all_sound {tree : SizedTree α size} {predicate : α → Bool}
    (h : tree.all predicate = true) (index : Fin size) :
    predicate (tree.get index) = true := by
  induction tree with
  | empty => exact Fin.elim0 index
  | leaf value => exact h
  | @branch leftSize rightSize left right ihLeft ihRight =>
    have hb : left.all predicate = true ∧ right.all predicate = true := by
      simpa only [SizedTree.all, Bool.and_eq_true] using h
    dsimp only [SizedTree.get]
    split
    next hlt => exact ihLeft hb.1 ⟨index.val, hlt⟩
    next hge => exact ihRight hb.2 ⟨index.val - leftSize, by omega⟩

/-- Exact imported-target check, with endpoint bounds and requested identity.
This does not prove that the parser selected the legally intended target. -/
def referenceMatches (targets : SizedTree Node size) (start total documents : Nat)
    (reference : Reference) : Bool :=
  if h : start < reference.targetNodePlusOne ∧ reference.targetNodePlusOne ≤ start + size then
    let index : Fin size := ⟨reference.targetNodePlusOne - 1 - start, by omega⟩
    decide (reference.source < total) &&
    decide (reference.sourceDocumentIndex < documents) &&
    decide (reference.targetNodePlusOne ≤ total) &&
    decide (reference.targetDocumentPlusOne ≤ documents) &&
    decide (reference.targetDocumentPlusOne = (targets.get index).documentIndex + 1) &&
    decide (reference.targetCitation = (targets.get index).citation)
  else false

def TargetIdentity (targets : SizedTree Node size) (start total documents : Nat)
    (reference : Reference) : Prop :=
  reference.source < total ∧ reference.sourceDocumentIndex < documents ∧
  ∃ index : Fin size,
    reference.targetNodePlusOne = start + index.val + 1 ∧
    reference.targetNodePlusOne ≤ total ∧
    reference.targetDocumentPlusOne ≤ documents ∧
    reference.targetDocumentPlusOne = (targets.get index).documentIndex + 1 ∧
    reference.targetCitation = (targets.get index).citation

theorem referenceMatches_sound {targets : SizedTree Node size} {start total documents : Nat}
    {reference : Reference} (h : referenceMatches targets start total documents reference = true) :
    TargetIdentity targets start total documents reference := by
  unfold referenceMatches at h
  split at h
  next hbound =>
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    rcases h with ⟨⟨⟨⟨⟨hsource, hsourceDoc⟩, htarget⟩, htargetDoc⟩, hdocument⟩, hcitation⟩
    refine ⟨hsource, hsourceDoc, ⟨reference.targetNodePlusOne - 1 - start, by omega⟩,
      ?_, htarget, htargetDoc, hdocument, hcitation⟩
    change reference.targetNodePlusOne = start + (reference.targetNodePlusOne - 1 - start) + 1
    omega
  next => cases h

/-- The generated batch theorem gives exact-target certificates for every row. -/
theorem tree_reference_certificate_sound {targets : SizedTree Node size}
    {references : SizedTree Reference count} {start total documents : Nat}
    (h : references.all (referenceMatches targets start total documents) = true)
    (index : Fin count) :
    TargetIdentity targets start total documents (references.get index) :=
  referenceMatches_sound (SizedTree.all_sound h index)

/-- Exact imported-target check, with endpoint bounds and requested identity.
This does not prove that the parser selected the legally intended target. -/
def arrayReferenceMatches (targets : Array Node) (start total documents : Nat)
    (reference : Reference) : Bool :=
  if h : start < reference.targetNodePlusOne ∧ reference.targetNodePlusOne ≤ start + targets.size then
    let index : Fin targets.size := ⟨reference.targetNodePlusOne - 1 - start, by omega⟩
    decide (reference.source < total) &&
    decide (reference.sourceDocumentIndex < documents) &&
    decide (reference.targetNodePlusOne ≤ total) &&
    decide (reference.targetDocumentPlusOne ≤ documents) &&
    decide (reference.targetDocumentPlusOne = targets[index].documentIndex + 1) &&
    decide (reference.targetCitation = targets[index].citation)
  else false

def ArrayTargetIdentity (targets : Array Node) (start total documents : Nat)
    (reference : Reference) : Prop :=
  reference.source < total ∧ reference.sourceDocumentIndex < documents ∧
  ∃ index : Fin targets.size,
    reference.targetNodePlusOne = start + index.val + 1 ∧
    reference.targetNodePlusOne ≤ total ∧
    reference.targetDocumentPlusOne ≤ documents ∧
    reference.targetDocumentPlusOne = targets[index].documentIndex + 1 ∧
    reference.targetCitation = targets[index].citation

theorem arrayReferenceMatches_sound {targets : Array Node} {start total documents : Nat}
    {reference : Reference} (h : arrayReferenceMatches targets start total documents reference = true) :
    ArrayTargetIdentity targets start total documents reference := by
  unfold arrayReferenceMatches at h
  split at h
  next hbound =>
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h
    rcases h with ⟨⟨⟨⟨⟨hsource, hsourceDoc⟩, htarget⟩, htargetDoc⟩, hdocument⟩, hcitation⟩
    refine ⟨hsource, hsourceDoc, ⟨reference.targetNodePlusOne - 1 - start, by omega⟩,
      ?_, htarget, htargetDoc, hdocument, hcitation⟩
    change reference.targetNodePlusOne = start + (reference.targetNodePlusOne - 1 - start) + 1
    omega
  next => cases h

/-- The generated batch theorem gives exact-target certificates for every row. -/
theorem array_reference_certificate_sound {targets : Array Node}
    {references : SizedTree Reference count} {start total documents : Nat}
    (h : references.all (arrayReferenceMatches targets start total documents) = true)
    (index : Fin count) :
    ArrayTargetIdentity targets start total documents (references.get index) :=
  arrayReferenceMatches_sound (SizedTree.all_sound h index)


/-- The target is the actual imported constant, not a second copy of expected values. -/
structure LinkedReference where
  reference : Reference
  target : Node

def linkedReferenceMatches (total documents : Nat) (link : LinkedReference) : Bool :=
  decide (link.reference.source < total) &&
  decide (link.reference.sourceDocumentIndex < documents) &&
  decide (link.target.id < total) &&
  decide (link.target.documentIndex < documents) &&
  decide (link.reference.targetNodePlusOne = link.target.id + 1) &&
  decide (link.reference.targetDocumentPlusOne = link.target.documentIndex + 1) &&
  decide (link.reference.targetCitation = link.target.citation)

def LinkedTargetIdentity (total documents : Nat) (link : LinkedReference) : Prop :=
  link.reference.source < total ∧ link.reference.sourceDocumentIndex < documents ∧
  link.target.id < total ∧ link.target.documentIndex < documents ∧
  link.reference.targetNodePlusOne = link.target.id + 1 ∧
  link.reference.targetDocumentPlusOne = link.target.documentIndex + 1 ∧
  link.reference.targetCitation = link.target.citation

theorem linkedReferenceMatches_sound {total documents : Nat} {link : LinkedReference}
    (h : linkedReferenceMatches total documents link = true) :
    LinkedTargetIdentity total documents link := by
  simpa only [linkedReferenceMatches, LinkedTargetIdentity, Bool.and_eq_true,
    decide_eq_true_eq, and_assoc] using h

theorem linked_reference_certificate_sound {links : SizedTree LinkedReference count}
    {total documents : Nat} (h : links.all (linkedReferenceMatches total documents) = true)
    (index : Fin count) : LinkedTargetIdentity total documents (links.get index) :=
  linkedReferenceMatches_sound (SizedTree.all_sound h index)

end CanadaLaw.Corpus
