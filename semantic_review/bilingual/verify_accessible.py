"""Verify the pinned ACA reference-regression evidence and compile its bounded model.

The model checks literal references and a manually reviewed subject classification.
It does not decide the legal validity of CRTC regulations or accessibility deadlines.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess

from lxml import etree, html

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
NAMESPACE = "CanadaLaw.SemanticReview.AccessibleReference."
THEOREMS = [
    "first_reading_reference_resolves",
    "committee_reference_is_missing_in_reviewed_draft",
    "current_english_reference_is_missing",
    "current_french_reference_resolves",
    "current_literal_targets_differ",
    "original_and_french_targets_agree",
    "hypothetical_repair_restores_current_target",
    "hypothetical_repair_matches_french",
    "english_target_section_has_different_subject",
    "french_target_section_has_plan_subject",
]


def check(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(value: str) -> str:
    return " ".join(value.split())


def lean_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def first_reading_blocks() -> tuple[dict, str]:
    tree = html.fromstring((HERE / "accessible-c81-first-reading.html").read_bytes())
    paragraphs = [p for p in tree.iter("p") if p.get("ext:n", "").startswith("en-")]
    blocks = {}
    for start, end, citation in [("en-833", "en-861", "5"), ("en-1656", "en-1708", "51")]:
        left = next(i for i, p in enumerate(paragraphs) if p.get("ext:n") == start)
        right = next(i for i, p in enumerate(paragraphs) if p.get("ext:n") == end)
        blocks[citation] = {
            "start_anchor": start, "end_anchor_exclusive": end,
            "paragraphs": [{
                "anchor": p.get("ext:n"),
                "labels": ["".join(s.itertext()).strip() for s in p.findall("span")
                           if s.get("lang") == "en-ca"],
                "text": normalized("".join(p.itertext())),
            } for p in paragraphs[left:right]],
        }
    before = next(p for p in paragraphs if p.get("ext:n") == "en-1773")
    return blocks, normalized("".join(before.itertext()))


def reviewed_draft_index(case: dict) -> list[str]:
    citations = []
    blocks = case["historical_trace"]["first_reading"]["relevant_complete_sections"]
    for section, block in blocks.items():
        for paragraph in block["paragraphs"]:
            for label in paragraph["labels"]:
                if re.fullmatch(r"\(\d+\)", label):
                    citations.append(section + label)
    return citations


def render_model(case: dict) -> str:
    def strings(values: list[str]) -> str:
        return "[" + ", ".join(map(lean_string, values)) + "]"

    lines = [
        "import Std", "", "namespace CanadaLaw.SemanticReview.AccessibleReference", "",
        "/- Generated from accessible-evidence.json and checked by verify_accessible.py.",
        "   Historical lookup is closed only over reviewed sections 5 and 51.",
        "   Current indices include every direct-body numbered subsection in each XML.",
        "   Subject labels are human classifications of the pinned section texts.",
        "   No theorem asserts legal invalidity, unenforceability, or an operative contradiction. -/",
        "set_option maxRecDepth 8192", "",
        "structure SourceEntry where",
        "  docId : String", "  nodeId : Nat", "  citation : String", "  text : String",
        "  textSha256 : String", "  sourceSha256 : String", "",
    ]
    for i, evidence in enumerate(case["frozen_evidence"]):
        node, doc = evidence["node"], evidence["document"]
        fields = [lean_string(doc["doc_id"]), str(node["node_id"]), lean_string(node["citation"]),
                  lean_string(node["own_text"]), lean_string(node["text_sha256"]), lean_string(doc["source_sha256"])]
        lines.append(f"def source{i} : SourceEntry := ⟨" + ", ".join(fields) + "⟩")
    lines += ["", "def reviewedDraftSubsections : List String := " + strings(reviewed_draft_index(case)),
              "def currentEnglishSubsections : List String := " + strings(case["current_subsection_indices"]["eng"]),
              "def currentFrenchSubsections : List String := " + strings(case["current_subsection_indices"]["fra"]), ""]
    for name, key in [("englishBefore", "first_reading_english"), ("englishAfter", "current_english"),
                      ("french", "current_french"), ("hypotheticalRepair", "hypothetical_repair")]:
        lines.append(f"def {name} : String := {lean_string(case['stage_targets'][key])}")
    lines += ["", "inductive Subject where", "  | generalPurpose", "  | telecomInitialPlan",
              "  deriving DecidableEq, BEq", "",
              "/-- A deliberately partial, manually classified table for two reviewed sections. -/",
              "def reviewedSubject : Nat → Option Subject",
              "  | 5 => some .generalPurpose", "  | 51 => some .telecomInitialPlan", "  | _ => none", "",
              "def englishAfterSection : Nat := " + case["stage_targets"]["current_english"].split("(")[0],
              "def frenchSection : Nat := " + case["stage_targets"]["current_french"].split("(")[0], ""]
    statements = [
        "reviewedDraftSubsections.contains englishBefore = true",
        "reviewedDraftSubsections.contains englishAfter = false",
        "currentEnglishSubsections.contains englishAfter = false",
        "currentFrenchSubsections.contains french = true",
        "englishAfter ≠ french",
        "englishBefore = french",
        "currentEnglishSubsections.contains hypotheticalRepair = true",
        "hypotheticalRepair = french",
        "reviewedSubject englishAfterSection ≠ some Subject.telecomInitialPlan",
        "reviewedSubject frenchSection = some Subject.telecomInitialPlan",
    ]
    for name, statement in zip(THEOREMS, statements, strict=True):
        lines += [f"theorem {name} : {statement} := by decide", ""]
    lines += [f"#print axioms {name}" for name in THEOREMS]
    lines += ["", "end CanadaLaw.SemanticReview.AccessibleReference", ""]
    return "\n".join(lines)


def verify_sources(case: dict) -> dict:
    for name, record in case["files"].items():
        check(digest(HERE / name) == record["sha256"], f"Evidence hash changed: {name}")
        check((HERE / name).stat().st_size == record["bytes"], f"Evidence size changed: {name}")
    connection = sqlite3.connect((PROJECT / "data/canada-final.sqlite").as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    validated = []
    evidence_records = case["frozen_evidence"] + case["operational_context"]["frozen_evidence"]
    trees = {}
    for record in evidence_records:
        doc, node = record["document"], record["node"]
        source = PROJECT / record["source_file"]
        check(digest(source) == doc["source_sha256"], f"Raw XML hash changed: {source}")
        actual = connection.execute("SELECT * FROM nodes WHERE node_id=?", (node["node_id"],)).fetchone()
        check(actual is not None, f"Node missing: {node['node_id']}")
        for field in ("doc_id", "citation", "source_xpath", "own_text", "text_sha256"):
            check(actual[field] == node[field], f"Node field changed: {node['node_id']} {field}")
        check(hashlib.sha256(node["own_text"].encode()).hexdigest() == node["text_sha256"], "Text hash mismatch")
        tree = trees.setdefault(doc["doc_id"], etree.parse(str(source)))
        elements = tree.xpath(node["source_xpath"])
        check(len(elements) == 1, f"XPath not unique: {node['node_id']}")
        text_element = elements[0].find("Text")
        raw_text = normalized(" ".join(text_element.itertext())) if text_element is not None else ""
        check(raw_text == node["own_text"], f"XML text mismatch: {node['node_id']}")
        validated.append({"node_id": node["node_id"], "doc_id": node["doc_id"],
                          "text_sha256": node["text_sha256"], "source_sha256": doc["source_sha256"]})
    for language in ("eng", "fra"):
        doc_id = f"{language}:act:A-0.6"
        index = [s.getparent().findtext("Label") + s.findtext("Label")
                 for s in trees[doc_id].xpath("/Statute/Body/Section/Subsection")]
        check(index == case["current_subsection_indices"][language], f"Full XML index changed: {language}")
        db_index = [r[0] for r in connection.execute(
            "SELECT citation FROM nodes WHERE doc_id=? AND kind='Subsection' AND region='body' ORDER BY node_id",
            (doc_id,))]
        check(index == db_index, f"Full DB index differs from XML: {language}")
    connection.close()
    blocks, before = first_reading_blocks()
    historical = case["historical_trace"]["first_reading"]
    check(blocks == historical["relevant_complete_sections"], "Historical section blocks changed")
    check(before == historical["text"], "First-reading clause text changed")
    before_target = re.search(r"subsection (\d+\(\d+\))", before).group(1)
    check(before_target == case["stage_targets"]["first_reading_english"], "First-reading target mismatch")
    current_text = {record["document"]["language"]: record["node"]["own_text"]
                    for record in case["frozen_evidence"] if record["node"]["citation"] == "54(1)(a)"}
    for language, key, word in [("eng", "current_english", "subsection"), ("fra", "current_french", "paragraphe")]:
        target = re.search(word + r" (\d+)\s*\((\d+)\)", current_text[language])
        check(target is not None, "Expected reference absent")
        check(target.group(1) + "(" + target.group(2) + ")" == case["stage_targets"][key], "Current target mismatch")
    minutes = normalized(html.fromstring((HERE / "accessible-huma-124-minutes.html").read_bytes()).text_content())
    committee_block = minutes.split("On Clause 54,", 1)[1].split("On Clause 55,", 1)[0]
    replacement = case["historical_trace"]["committee"]["exact_replacement"]
    check(replacement in committee_block, "Committee replacement not present in official clause54 minutes")
    first_motion = committee_block.split("Wayne Long moved", 2)[1]
    check("YEAS: 5; NAYS: 0" in first_motion, "First clause54 amendment adoption changed")
    replacement_target = re.search(r"tion (\d+\(\d+\))", replacement).group(1)
    check(replacement_target == case["stage_targets"]["committee_replacement_english"], "Motion target mismatch")
    check(replacement_target == case["stage_targets"]["current_english"], "Motion and current target differ")
    reconstructed_after = before.removeprefix("(a) ").replace("subsection 51(1)", "subsection 5(1)", 1)
    reconstructed_after = reconstructed_after.replace(" referred to in that subsection", "", 1)
    check(reconstructed_after == current_text["eng"], "Normalized historical replacement does not yield enacted/current clause")
    assented = normalized(html.fromstring((HERE / "accessible-c81-assented.html").read_bytes()).text_content())
    check("fixing or determining, for the purposes of subsection 5(1), a day in respect of a regulated entity;" in assented,
          "Royal-assent English clause is not present")
    check(case["manually_classified_subjects"] == {"5": "general_purpose", "51": "telecom_initial_accessibility_plan"},
          "Reviewed subject assignments changed")
    check(case["stage_targets"]["hypothetical_repair"] == "51(1)", "Hypothetical repair changed")
    return {"evidence_files_checked": len(case["files"]), "validated_frozen_nodes": validated,
            "current_subsections_checked": {k: len(v) for k, v in case["current_subsection_indices"].items()},
            "historical_reviewed_sections": ["5", "51"], "historical_numbered_subsections": reviewed_draft_index(case),
            "normalized_historical_replacement_matches_current_english": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolchain-bin", type=Path)
    parser.add_argument("--write-model", action="store_true", help="Regenerate the deterministic model before compiling")
    args = parser.parse_args()
    lean = str(args.toolchain_bin / "lean") if args.toolchain_bin else shutil.which("lean")
    if not lean:
        raise SystemExit("Lean not found; pass --toolchain-bin or use Lean 4.19.0 on PATH")
    case_path = HERE / "accessible-evidence.json"
    case = json.loads(case_path.read_text())
    source_checks = verify_sources(case)
    source = HERE / "AccessibleReference.lean"
    expected = render_model(case)
    if args.write_model:
        source.write_text(expected)
    check(source.read_text() == expected, "Lean source differs from deterministic reviewed evidence encoding")
    obj = HERE / "AccessibleReference.olean"
    if obj.exists():
        obj.unlink()
    command = [lean, "-o", str(obj), str(source)]
    version = subprocess.run([lean, "--version"], capture_output=True, text=True, check=True).stdout.strip()
    result = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True)
    log_path = HERE / "accessible-lean.log"
    log_path.write_text(result.stdout + result.stderr)
    check(result.returncode == 0 and obj.exists(), f"Lean compilation failed; see {log_path}")
    declarations = []
    for name in THEOREMS:
        full_name = NAMESPACE + name
        check(f"'{full_name}' does not depend on any axioms" in result.stdout,
              f"Expected axiom-free report absent: {full_name}")
        declarations.append({"name": full_name, "axioms": []})
    replay = {
        "case_id": case["case_id"],
        "kind": "focused_historical_clause_replay",
        "source_instruction": case["historical_trace"]["committee"],
        "baseline": {"target": "51(1)", "target_exists_in_reviewed_draft": True, "findings": []},
        "after_actual_LIB_26": {"target": "5(1)", "target_exists_in_reviewed_draft": False,
                                "introduced_findings": [{"kind": "missing_numbered_subsection", "target": "5(1)"}]},
        "after_hypothetical_single_digit_repair": {"target": "51(1)", "target_exists_in_current_english": True,
                                                   "matches_current_french": True, "findings": []},
        "scope": "Manual normalization of one real amendment, using complete reviewed draft sections5 and51. No automatic bill-wide parsing and no legal invalidity conclusion.",
        "evidence_manifest_sha256": digest(case_path),
    }
    replay_path = HERE / "accessible-reference-replay.json"
    replay_path.write_text(json.dumps(replay, indent=2) + "\n")
    receipt = {
        "status": "passed", "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "compiler": version, "command": command, "exit_code": result.returncode,
        "source_sha256": digest(source), "verifier_sha256": digest(Path(__file__)),
        "evidence_manifest_sha256": digest(case_path), "source_checks": source_checks,
        "declarations": declarations, "object_sha256": digest(obj), "log_sha256": digest(log_path),
        "historical_replay_sha256": digest(replay_path),
        "trust_boundary": "Structural lookup and explicit manual subject labels only; legal interpretation, validity, enforcement, harm and novelty are not established.",
    }
    (HERE / "accessible-lean-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": "passed", "theorems": len(declarations),
                      "frozen_nodes_checked": len(source_checks["validated_frozen_nodes"]),
                      "evidence_files_checked": source_checks["evidence_files_checked"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
