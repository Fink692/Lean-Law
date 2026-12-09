import CanadaLaw.Logic
import Lean.Data.Json

/-!
A strict JSON adapter for small, manually modeled problems. Parsing does not
validate whether the source text was translated correctly. Index bounds are
checked before constructing Fin values. Explicit resource limits prevent
accidental exponential searches over a whole legislative corpus.
-/
namespace CanadaLaw
open Lean

structure JsonModel where
  atomNames : Array String
  actionNames : Array String
  assumptions : Formula atomNames.size
  rules : List (Rule atomNames.size actionNames.size)

private def parseFormula (n : Nat) : Nat → Json → Except String (Formula n)
  | 0, _ => .error "Formula exceeds maximum depth 64"
  | fuel + 1, json => do
    let op ← json.getObjValAs? String "op"
    match op with
    | "true" => return .truth
    | "false" => return .not .truth
    | "atom" =>
      let i ← json.getObjValAs? Nat "index"
      if h : i < n then return .atom ⟨i, h⟩
      else throw s!"Atom index {i} is outside the {n}-atom table"
    | "not" => return .not (← parseFormula n fuel (← json.getObjVal? "arg"))
    | "and" =>
      let left ← parseFormula n fuel (← json.getObjVal? "left")
      let right ← parseFormula n fuel (← json.getObjVal? "right")
      return .and left right
    | "or" =>
      let left ← parseFormula n fuel (← json.getObjVal? "left")
      let right ← parseFormula n fuel (← json.getObjVal? "right")
      return .or left right
    | _ => throw s!"Unsupported formula operator: {op}"

private def parseRule (n m : Nat) (json : Json) : Except String (Rule n m) := do
  let id ← json.getObjValAs? String "id"
  let sourceUri ← json.getObjValAs? String "source_uri"
  if id.isEmpty || sourceUri.isEmpty then throw "Rule id and source_uri must be nonempty"
  let action ← json.getObjValAs? Nat "action_index"
  let effectName ← json.getObjValAs? String "effect"
  let effect ← match effectName with
    | "obligatory" => pure Effect.obligatory
    | "forbidden" => pure Effect.forbidden
    | _ => throw "effect must be obligatory or forbidden; permissions are not represented by this model"
  let scope ← parseFormula n 64 (← json.getObjVal? "scope")
  let condition ← parseFormula n 64 (← json.getObjVal? "condition")
  let exception ← parseFormula n 64 (← json.getObjVal? "exception")
  let priority ← json.getObjValAs? Nat "priority"
  if h : action < m then
    return { id, sourceUri, action := ⟨action, h⟩, effect, scope, condition, exception, priority }
  else throw s!"Action index {action} is outside the {m}-action table"

def parseJsonModel (json : Json) : Except String JsonModel := do
  let schema ← json.getObjValAs? String "schema"
  if schema != "canada-law-model/v1" then throw "Unsupported schema; expected canada-law-model/v1"
  let atomNames ← json.getObjValAs? (Array String) "atoms"
  let actionNames ← json.getObjValAs? (Array String) "actions"
  if atomNames.size > 20 then throw "At most 20 Boolean atoms can be enumerated"
  if atomNames.toList.eraseDups.length != atomNames.size then throw "Atom names must be unique"
  if actionNames.toList.eraseDups.length != actionNames.size then throw "Action names must be unique"
  if atomNames.any String.isEmpty || actionNames.any String.isEmpty then throw "Names must be nonempty"
  let assumptions ← parseFormula atomNames.size 64 (← json.getObjVal? "assumptions")
  let rawRules ← json.getObjValAs? (Array Json) "rules"
  if rawRules.size > 1000 then throw "At most 1000 rules are accepted by this small-model adapter"
  let estimatedWork := (2 ^ atomNames.size) * (rawRules.size + 1)^3
  if estimatedWork > 10000000 then
    throw s!"Explicit finite search exceeds 10,000,000 estimated steps ({estimatedWork}); partition the model or use a scalable solver with separately checked certificates"
  let rules ← rawRules.toList.mapM (parseRule atomNames.size actionNames.size)
  let ruleIds := rules.map Rule.id
  if ruleIds.eraseDups.length != ruleIds.length then throw "Rule IDs must be unique"
  return { atomNames, actionNames, assumptions, rules }

private def worldJson (world : World n) : Json :=
  Json.arr ((List.ofFn world).toArray.map fun b => toJson b)

private def diagnosticJson (witness : Witness n m) : Json :=
  Json.mkObj [
    ("world", worldJson witness.world),
    ("required_rule_id", toJson witness.required.id),
    ("required_source", toJson witness.required.sourceUri),
    ("prohibited_rule_id", toJson witness.prohibited.id),
    ("prohibited_source", toJson witness.prohibited.sourceUri),
    ("action_index", toJson witness.required.action.val)
  ]

def JsonModel.check (model : JsonModel) : Json :=
  let diagnostics := witnesses model.rules model.assumptions
  let admittedWorlds := ((allWorlds model.atomNames.size).filter fun world => model.assumptions.eval world).length
  let conflict := hasConflict model.rules model.assumptions
  let status := if admittedWorlds == 0 then "inconsistent_assumptions"
    else if conflict then "modeled_conflict" else "no_conflict_in_admitted_worlds"
  Json.mkObj [
    ("status", toJson status),
    ("admitted_world_count", toJson admittedWorlds),
    ("assumptions_satisfiable", toJson (decide (admittedWorlds > 0))),
    ("schema", toJson "canada-law-model-result/v1"),
    ("semantic_scope", toJson "Explicit finite model only; source interpretation was not proved"),
    ("atoms", toJson model.atomNames),
    ("actions", toJson model.actionNames),
    ("worlds_enumerated", toJson (2 ^ model.atomNames.size)),
    ("rules_checked", toJson model.rules.length),
    ("has_conflict", toJson conflict),
    ("witnesses", Json.arr (diagnostics.toArray.map diagnosticJson))
  ]

end CanadaLaw
