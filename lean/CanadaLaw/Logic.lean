import Std

/-!
A finite, explicit model of conditional obligations and prohibitions. The checker
is not a natural-language interpreter and makes no claim about unmodelled law.
Priority and exceptions must be supplied by the person constructing the model.
-/
namespace CanadaLaw

abbrev World (n : Nat) := Fin n → Bool

inductive Formula (n : Nat) where
  | truth
  | atom (index : Fin n)
  | not (p : Formula n)
  | and (p q : Formula n)
  | or (p q : Formula n)
  deriving Repr, DecidableEq

def Formula.eval : Formula n → World n → Bool
  | .truth, _ => true
  | .atom i, w => w i
  | .not p, w => !(p.eval w)
  | .and p q, w => p.eval w && q.eval w
  | .or p q, w => p.eval w || q.eval w

/-- All Boolean assignments, with no assumptions silently omitted. -/
def allWorlds : (n : Nat) → List (World n)
  | 0 => [fun i => Fin.elim0 i]
  | n + 1 => (allWorlds n).flatMap fun tail =>
      [Fin.cases false tail, Fin.cases true tail]

theorem mem_allWorlds (w : World n) : w ∈ allWorlds n := by
  induction n with
  | zero =>
    have h : w = (fun i : Fin 0 => Fin.elim0 i) := by
      funext i
      exact Fin.elim0 i
    simp [allWorlds, h]
  | succ n ih =>
    let tail : World n := fun i => w i.succ
    have reconstruct : Fin.cases (w 0) tail = w := by
      funext i
      refine Fin.cases ?_ (fun j => ?_) i
      · rfl
      · rfl
    simp only [allWorlds, List.mem_flatMap]
    refine ⟨tail, ih tail, ?_⟩
    cases h : w 0 with
    | false =>
      have hw : w = Fin.cases false tail := by rw [← h]; exact reconstruct.symm
      simp [hw]
    | true =>
      have hw : w = Fin.cases true tail := by rw [← h]; exact reconstruct.symm
      simp [hw]

inductive Effect where
  | obligatory
  | forbidden
  deriving Repr, DecidableEq, BEq

structure Rule (n m : Nat) where
  id : String
  sourceUri : String
  action : Fin m
  effect : Effect
  scope : Formula n
  condition : Formula n
  exception : Formula n
  priority : Nat := 0
  deriving Repr, DecidableEq

/-- Scope, triggering condition, and exception are all evaluated explicitly. -/
def Rule.active (r : Rule n m) (w : World n) : Bool :=
  r.scope.eval w && r.condition.eval w && !(r.exception.eval w)

/-- Only a strictly higher, active, opposing rule suppresses a rule. -/
def Rule.overrides (higher lower : Rule n m) (w : World n) : Bool :=
  higher.active w && decide (higher.action = lower.action) &&
  decide (higher.effect ≠ lower.effect) && decide (lower.priority < higher.priority)

def Rule.effective (rules : List (Rule n m)) (w : World n) (r : Rule n m) : Bool :=
  r.active w && !(rules.any fun higher => higher.overrides r w)

/-- An identified pair, with equal action, obligation and prohibition. -/
def pairConflict (rules : List (Rule n m)) (w : World n)
    (required prohibited : Rule n m) : Bool :=
  required.effective rules w && prohibited.effective rules w &&
  decide (required.action = prohibited.action) &&
  decide (required.effect = .obligatory) && decide (prohibited.effect = .forbidden)

def ConflictAt (rules : List (Rule n m)) (w : World n)
    (required prohibited : Rule n m) : Prop :=
  required ∈ rules ∧ prohibited ∈ rules ∧ pairConflict rules w required prohibited = true

/-- The action assignment says whether each action occurs. -/
def Compliant (rules : List (Rule n m)) (w : World n) (actions : Fin m → Bool) : Prop :=
  ∀ r ∈ rules, r.effective rules w = true →
    match r.effect with
    | .obligatory => actions r.action = true
    | .forbidden => actions r.action = false

/-- Exhaustive finite checker, restricted to explicit admissible-world assumptions. -/
def hasConflict (rules : List (Rule n m)) (assumptions : Formula n) : Bool :=
  (allWorlds n).any fun w => assumptions.eval w &&
    rules.any fun required => rules.any fun prohibited => pairConflict rules w required prohibited

theorem pairConflict_spec (rules : List (Rule n m)) (w : World n)
    (required prohibited : Rule n m) :
    pairConflict rules w required prohibited = true ↔
    required.effective rules w = true ∧ prohibited.effective rules w = true ∧
    required.action = prohibited.action ∧ required.effect = .obligatory ∧
    prohibited.effect = .forbidden := by
  simp [pairConflict, Bool.and_eq_true, and_assoc]

/-- A flagged pair makes every action assignment fail compliance at that world. -/
theorem conflict_no_compliant {rules : List (Rule n m)} {w : World n}
    {required prohibited : Rule n m} (h : ConflictAt rules w required prohibited) :
    ¬ ∃ actions, Compliant rules w actions := by
  rcases h with ⟨hr, hp, hpair⟩
  rcases (pairConflict_spec rules w required prohibited).mp hpair with
    ⟨her, hep, haction, hre, hpe⟩
  rintro ⟨actions, hc⟩
  have hyes := hc required hr her
  have hno := hc prohibited hp hep
  simp only [hre] at hyes
  simp only [hpe] at hno
  rw [haction] at hyes
  rw [hyes] at hno
  cases hno

/-- Every reported conflict and every possible conflict correspond exactly. -/
theorem hasConflict_iff (rules : List (Rule n m)) (assumptions : Formula n) :
    hasConflict rules assumptions = true ↔
    ∃ w required prohibited, assumptions.eval w = true ∧
      ConflictAt rules w required prohibited := by
  simp only [hasConflict, List.any_eq_true, Bool.and_eq_true, ConflictAt]
  constructor
  · rintro ⟨w, _, hw, required, hr, prohibited, hp, hpair⟩
    exact ⟨w, required, prohibited, hw, hr, hp, hpair⟩
  · rintro ⟨w, required, prohibited, hw, hr, hp, hpair⟩
    exact ⟨w, mem_allWorlds w, hw, required, hr, prohibited, hp, hpair⟩

/-- Soundness includes an admissible witness, not only a bare Boolean. -/
theorem hasConflict_sound {rules : List (Rule n m)} {assumptions : Formula n}
    (h : hasConflict rules assumptions = true) :
    ∃ w, assumptions.eval w = true ∧ ¬ ∃ actions, Compliant rules w actions := by
  rcases (hasConflict_iff rules assumptions).mp h with ⟨w, required, prohibited, hw, hc⟩
  exact ⟨w, hw, conflict_no_compliant hc⟩

/-- Assign every effectively required action true; all other actions false. -/
def canonicalActions (rules : List (Rule n m)) (w : World n) (action : Fin m) : Bool :=
  rules.any fun r => r.effective rules w && decide (r.effect = .obligatory) &&
    decide (r.action = action)

/-- Within this model, absence of a conflict is sufficient for compliance. -/
theorem no_conflict_compliant {rules : List (Rule n m)} {w : World n}
    (h : ∀ required prohibited, ¬ ConflictAt rules w required prohibited) :
    Compliant rules w (canonicalActions rules w) := by
  intro r hr heff
  cases heffect : r.effect with
  | obligatory =>
    apply List.any_eq_true.mpr
    exact ⟨r, hr, by simp [heff, heffect]⟩
  | forbidden =>
    cases hactions : canonicalActions rules w r.action with
    | false => rfl
    | true =>
      rcases List.any_eq_true.mp hactions with ⟨required, hrequired, hconditions⟩
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hconditions
      rcases hconditions with ⟨⟨heffective, hrequiredEffect⟩, hsame⟩
      exact False.elim (h required r ⟨hrequired, hr,
        (pairConflict_spec rules w required r).mpr
          ⟨heffective, heff, hsame, hrequiredEffect, heffect⟩⟩)

/-- The finite Boolean decision procedure is sound and complete for this model. -/
theorem hasConflict_false_iff_compliant (rules : List (Rule n m)) (assumptions : Formula n) :
    hasConflict rules assumptions = false ↔
    ∀ w, assumptions.eval w = true → ∃ actions, Compliant rules w actions := by
  constructor
  · intro hfalse w hw
    refine ⟨canonicalActions rules w, no_conflict_compliant ?_⟩
    intro required prohibited hpair
    have htrue := (hasConflict_iff rules assumptions).mpr
      ⟨w, required, prohibited, hw, hpair⟩
    rw [hfalse] at htrue
    cases htrue
  · intro hall
    cases hc : hasConflict rules assumptions with
    | false => rfl
    | true =>
      rcases hasConflict_sound hc with ⟨w, hw, hnone⟩
      exact False.elim (hnone (hall w hw))

/-- Diagnostic witnesses retain the rule IDs and source URIs in each rule. -/
structure Witness (n m : Nat) where
  world : World n
  required : Rule n m
  prohibited : Rule n m

def witnesses (rules : List (Rule n m)) (assumptions : Formula n) : List (Witness n m) :=
  (allWorlds n).flatMap fun w => if assumptions.eval w then
    rules.flatMap fun required => rules.filterMap fun prohibited =>
      if pairConflict rules w required prohibited then some ⟨w, required, prohibited⟩ else none
    else []

/-- Every displayed diagnostic is backed by an admissible contradictory pair. -/
theorem witnesses_sound {rules : List (Rule n m)} {assumptions : Formula n}
    {witness : Witness n m} (h : witness ∈ witnesses rules assumptions) :
    assumptions.eval witness.world = true ∧
      ConflictAt rules witness.world witness.required witness.prohibited := by
  simp only [witnesses, List.mem_flatMap] at h
  rcases h with ⟨w, _, h⟩
  split at h
  next hworld =>
    simp only [List.mem_flatMap] at h
    rcases h with ⟨required, hr, h⟩
    simp only [List.mem_filterMap] at h
    rcases h with ⟨prohibited, hp, h⟩
    split at h
    next hpair =>
      have heq := Option.some.inj h
      cases heq
      exact ⟨hworld, hr, hp, hpair⟩
    next => simp at h
  next => simp at h

end CanadaLaw
