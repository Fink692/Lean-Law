import CanadaLaw
import Lean.Data.Json

open CanadaLaw Lean

private def worldJson (world : World n) : Json :=
  Json.arr ((List.ofFn world).toArray.map fun b => toJson b)

private def witnessJson (witness : Witness n m) : Json :=
  Json.mkObj [
    ("world", worldJson witness.world),
    ("required_rule_id", toJson witness.required.id),
    ("required_source", toJson witness.required.sourceUri),
    ("prohibited_rule_id", toJson witness.prohibited.id),
    ("prohibited_source", toJson witness.prohibited.sourceUri),
    ("action", toJson witness.required.action.val)
  ]

private def demoOutput : Json := Json.mkObj [
    ("project", toJson "Canada Law — bounded verified kernel"),
    ("lean_version", toJson Lean.versionString),
    ("proof_scope", toJson "Finite explicitly modeled rules and integer bounds; no automatic proof that natural-language law has been translated correctly."),
    ("synthetic", Json.mkObj [
      ("label", toJson "INVENTED REGRESSION FIXTURES — NOT CANADIAN LAW FINDINGS"),
      ("conflict_found", toJson (hasConflict Synthetic.rules .truth)),
      ("exception_respected", toJson (!(hasConflict Synthetic.rules (.atom ⟨1, by decide⟩)))),
      ("priority_respected", toJson (!(hasConflict [Synthetic.required, Synthetic.higherPriority] .truth))),
      ("disjoint_contexts_consistent", toJson (!(hasConflict [Synthetic.required, Synthetic.disjointProhibition] .truth))),
      ("witnesses", Json.arr ((witnesses Synthetic.rules .truth).toArray.map witnessJson))
    ]),
    ("selected_constitution_model", Json.mkObj [
      ("source", toJson "https://laws.justice.gc.ca/eng/Const/page-12.html#s-4"),
      ("translation_status", toJson "Manually selected simplified model of section 4; no independent legal validation"),
      ("bill_status", toJson "SYNTHETIC plain statute proposing a seven-year term; not an actual bill or constitutional amendment"),
      ("time_origin", toJson "Date fixed for return of general-election writs"),
      ("units", toJson "Integer complete years; not days"),
      ("ordinary_seven_year_term_flagged", toJson (Constitution.hypotheticalTermBillConflict Constitution.ordinaryContext 7)),
      ("exact_one_third_opposition_exception_preserved", toJson (!(Constitution.hypotheticalTermBillConflict Constitution.emergencyOneThirdOpposed 7))),
      ("more_than_one_third_opposition_blocks_exception", toJson (Constitution.hypotheticalTermBillConflict Constitution.emergencyMoreThanOneThirdOpposed 7)),
      ("no_parliamentary_enactment_blocks_exception", toJson (Constitution.hypotheticalTermBillConflict Constitution.emergencyNoEnactment 7))
    ])
  ]
def main (args : List String) : IO UInt32 := do
  match args with
  | [] =>
    IO.println demoOutput.pretty
    return 0
  | [path] =>
    let input ← IO.FS.readFile path
    match Json.parse input >>= parseJsonModel with
    | .ok model =>
      IO.println model.check.pretty
      return 0
    | .error message =>
      (← IO.getStderr).putStrLn s!"Model rejected: {message}"
      return 1
  | _ =>
    (← IO.getStderr).putStrLn "Usage: canada-law-check [explicit-model.json]"
    return 1
