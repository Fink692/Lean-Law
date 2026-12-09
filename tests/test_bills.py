"""Semantic regression tests for atomic normalized amendment linting."""

import copy
import unittest

from canadalaw.bills import lint_amendment


def registry():
    return {
        "documents": [
            {"id": "DEMO-A", "title": "Synthetic Act A", "sections": ["1", "2", "3"],
             "texts": {"1": "A report must be filed within 30 days.", "2": "See section 1."}},
            {"id": "DEMO-B", "title": "Synthetic Act B", "sections": ["1"]},
        ],
        "references": [
            {"id": "r1", "source_document": "DEMO-A", "source_section": "2",
             "target_document": "DEMO-A", "target_section": "1",
             "quote": "See section 1.", "source_url": "https://example.invalid/demo-a#s-2"},
            {"id": "r2", "source_document": "DEMO-B", "source_section": "1",
             "target_document": "DEMO-A", "target_section": "1"},
        ],
    }


def proposal(*operations):
    return {"id": "DEMO-BILL", "title": "Synthetic amendment", "synthetic": True, "operations": list(operations)}


class BillLintTests(unittest.TestCase):
    def test_repeal_has_precise_incoming_reference_provenance(self):
        report = lint_amendment(registry(), proposal({"op": "remove", "document": "DEMO-A", "section": "1", "clause": "2"}))
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["counts"]["introduced"], 2)
        finding = report["introduced_findings"][0]
        self.assertEqual(finding["source"]["quote"], "See section 1.")
        self.assertEqual(finding["introduced_by"][0]["clause"], "2")
        self.assertEqual(finding["target"], {"document": "DEMO-A", "section": "1"})

    def test_repeal_removes_outgoing_references(self):
        report = lint_amendment(registry(), proposal({"op": "remove", "document": "DEMO-A", "section": "2"}), include_state=True)
        self.assertEqual(report["counts"]["after"]["references"], 1)
        self.assertEqual(report["counts"]["introduced"], 0)

    def test_existing_fault_is_not_attributed_to_new_bill(self):
        base = registry()
        base["references"][0]["target_section"] = "999"
        report = lint_amendment(base, proposal({"op": "remove", "document": "DEMO-A", "section": "1"}))
        self.assertEqual(report["counts"]["existing"], 1)
        self.assertEqual(report["counts"]["introduced"], 1)
        self.assertEqual(report["introduced_findings"][0]["reference_id"], "r2")

    def test_unknown_document_target_is_a_baseline_review_item(self):
        base = registry()
        base["references"][0]["target_document"] = "EXTERNAL"
        report = lint_amendment(base, proposal())
        self.assertEqual(report["existing_findings"][0]["reason"], "document_absent")
        self.assertEqual(report["counts"]["introduced"], 0)

    def test_duplicate_add_rejects_without_any_applied_changes(self):
        report = lint_amendment(registry(), proposal(
            {"op": "remove", "document": "DEMO-A", "section": "1"},
            {"op": "add", "document": "DEMO-A", "section": "2"}), include_state=True)
        self.assertFalse(report["applied"])
        self.assertEqual(report["validation_errors"][0]["code"], "duplicate_section")
        self.assertEqual(report["counts"]["before"], report["counts"]["after"])
        self.assertEqual(report["changes"], [])
        self.assertNotIn("proposed_state", report)

    def test_missing_replace_target_rejected(self):
        report = lint_amendment(registry(), proposal({"op": "replace", "document": "DEMO-A", "section": "404", "references": []}))
        self.assertEqual(report["validation_errors"][0]["code"], "unknown_section")

    def test_replace_requires_explicit_complete_reference_inventory(self):
        report = lint_amendment(registry(), proposal({"op": "replace", "document": "DEMO-A", "section": "2"}))
        self.assertEqual(report["validation_errors"][0]["code"], "missing_reference_inventory")

    def test_rename_does_not_silently_rewrite_incoming_citations(self):
        report = lint_amendment(registry(), proposal({"op": "rename", "document": "DEMO-A", "section": "1", "new_section": "10"}), include_state=True)
        self.assertEqual(report["counts"]["introduced"], 2)
        self.assertIn("10", report["proposed_state"]["documents"][0]["sections"])
        self.assertEqual(report["proposed_state"]["documents"][0]["texts"]["10"], "A report must be filed within 30 days.")

    def test_rename_moves_source_location_and_explicit_retarget_repairs(self):
        report = lint_amendment(registry(), proposal(
            {"op": "rename", "document": "DEMO-A", "section": "2", "new_section": "20"},
            {"op": "rename", "document": "DEMO-A", "section": "1", "new_section": "10"},
            {"op": "retarget", "reference": "r1", "target_document": "DEMO-A", "target_section": "10"},
            {"op": "retarget", "reference": "r2", "target_document": "DEMO-A", "target_section": "10"}), include_state=True)
        self.assertEqual(report["counts"]["introduced"], 0)
        self.assertEqual(report["proposed_state"]["references"][0]["source_section"], "20")

    def test_occupied_rename_target_rejects(self):
        report = lint_amendment(registry(), proposal({"op": "rename", "document": "DEMO-A", "section": "1", "new_section": "2"}))
        self.assertEqual(report["validation_errors"][0]["code"], "occupied_rename_target")

    def test_replacement_can_add_new_dangling_reference(self):
        report = lint_amendment(registry(), proposal({"op": "replace", "document": "DEMO-A", "section": "2", "references": [
            {"target_document": "DEMO-A", "target_section": "999", "quote": "See section 999."}]}))
        self.assertEqual(report["counts"]["introduced"], 1)
        self.assertEqual(report["introduced_findings"][0]["introduced_by"][0]["operation"], "replace")

    def test_adding_missing_target_resolves_existing_finding(self):
        base = registry()
        base["references"][0]["target_section"] = "999"
        report = lint_amendment(base, proposal({"op": "add", "document": "DEMO-A", "section": "999"}))
        self.assertEqual(report["counts"]["resolved"], 1)
        self.assertEqual(report["resolved_findings"][0]["resolution_reason"], "target_now_present")

    def test_repealing_bad_source_clears_without_claiming_target_was_fixed(self):
        base = registry()
        base["references"][0]["target_section"] = "999"
        report = lint_amendment(base, proposal({"op": "remove", "document": "DEMO-A", "section": "2"}))
        self.assertEqual(report["resolved_findings"][0]["resolution_reason"], "reference_removed")

    def test_document_namespaces_are_distinct(self):
        report = lint_amendment(registry(), proposal({"op": "remove", "document": "DEMO-B", "section": "1"}))
        self.assertEqual(report["counts"]["introduced"], 0)

    def test_original_inputs_never_mutated(self):
        base = registry()
        bill = proposal({"op": "rename", "document": "DEMO-A", "section": "1", "new_section": "10"})
        saved = copy.deepcopy((base, bill))
        lint_amendment(base, bill, include_state=True)
        self.assertEqual((base, bill), saved)

    def test_unknown_reference_source_invalidates_base(self):
        base = registry()
        base["references"][0]["source_section"] = "404"
        report = lint_amendment(base, proposal())
        self.assertEqual(report["status"], "invalid_base")
        self.assertEqual(report["validation_errors"][0]["code"], "missing_reference_source")

    def test_duplicate_reference_ids_reject(self):
        base = registry()
        base["references"][1]["id"] = "r1"
        report = lint_amendment(base, proposal())
        self.assertEqual(report["validation_errors"][0]["code"], "duplicate_reference")

    def test_synthetic_status_must_be_explicit(self):
        report = lint_amendment(registry(), {"id": "unknown-origin", "operations": []})
        self.assertEqual(report["validation_errors"][0]["code"], "missing_synthetic_flag")

    def test_unknown_fields_do_not_silently_change_semantics(self):
        report = lint_amendment(registry(), proposal({"op": "rename", "document": "DEMO-A", "section": "1", "new_section": "10", "retarget_all": True}))
        self.assertEqual(report["validation_errors"][0]["code"], "unexpected_field")

    def test_malformed_input_returns_rejection_not_exception(self):
        for base, bill in [(None, None), ({"documents": [{}]}, proposal()), (registry(), proposal({"op": []})),
                           (registry(), proposal({"op": "replace", "document": "DEMO-A", "section": "1", "references": [None]}))]:
            with self.subTest(base=base, bill=bill):
                self.assertFalse(lint_amendment(base, bill)["applied"])

    def test_text_change_matches_exactly_once_and_records_hashes(self):
        report = lint_amendment(registry(), proposal({"op": "replace_text", "document": "DEMO-A", "section": "1",
                               "old_text": "30 days", "new_text": "15 days", "references_unchanged": True}), include_state=True)
        self.assertTrue(report["applied"])
        self.assertEqual(report["proposed_state"]["documents"][0]["texts"]["1"], "A report must be filed within 15 days.")
        self.assertEqual(len(report["changes"][0]["before_text_sha256"]), 64)
        self.assertNotEqual(report["changes"][0]["before_text_sha256"], report["changes"][0]["after_text_sha256"])
        self.assertEqual(report["analysis_gaps"], [])

    def test_text_change_missing_phrase_rejects_all_previous_operations(self):
        report = lint_amendment(registry(), proposal(
            {"op": "remove", "document": "DEMO-A", "section": "3"},
            {"op": "replace_text", "document": "DEMO-A", "section": "1", "old_text": "90 days", "new_text": "15 days"}))
        self.assertFalse(report["applied"])
        self.assertEqual(report["validation_errors"][0]["code"], "old_text_not_found")
        self.assertEqual(report["counts"]["before"], report["counts"]["after"])

    def test_text_change_rejects_ambiguous_including_overlapping_matches(self):
        for text, needle in [("same and same", "same"), ("aaa", "aa")]:
            base = registry()
            base["documents"][0]["texts"]["1"] = text
            report = lint_amendment(base, proposal({"op": "replace_text", "document": "DEMO-A", "section": "1", "old_text": needle, "new_text": "x"}))
            self.assertEqual(report["validation_errors"][0]["code"], "ambiguous_old_text")

    def test_text_change_rejects_unavailable_text(self):
        report = lint_amendment(registry(), proposal({"op": "replace_text", "document": "DEMO-A", "section": "3", "old_text": "old", "new_text": "new"}))
        self.assertEqual(report["validation_errors"][0]["code"], "section_text_unavailable")

    def test_text_change_leaves_explicit_reference_analysis_gap_unless_reviewed(self):
        report = lint_amendment(registry(), proposal({"op": "replace_text", "document": "DEMO-A", "section": "2", "old_text": "1", "new_text": "999"}))
        self.assertTrue(report["applied"])
        self.assertEqual(report["analysis_gaps"][0]["code"], "text_change_reference_inventory_not_supplied")
        self.assertEqual(report["changes"][0]["reference_inventory_status"], "not_recomputed")

    def test_text_change_with_new_inventory_lints_new_target(self):
        report = lint_amendment(registry(), proposal({"op": "replace_text", "document": "DEMO-A", "section": "2", "old_text": "1", "new_text": "999",
                               "references": [{"id": "r1", "target_document": "DEMO-A", "target_section": "999"}]}))
        self.assertEqual(report["counts"]["introduced"], 1)
        self.assertEqual(report["analysis_gaps"], [])

    def test_text_change_cannot_claim_both_changed_and_unchanged_inventory(self):
        report = lint_amendment(registry(), proposal({"op": "replace_text", "document": "DEMO-A", "section": "1", "old_text": "30", "new_text": "15",
                               "references": [], "references_unchanged": True}))
        self.assertFalse(report["applied"])
        self.assertEqual(report["validation_errors"][0]["code"], "ambiguous_reference_update")

    def test_replacement_cannot_leave_stale_original_text(self):
        report = lint_amendment(registry(), proposal(
            {"op": "replace", "document": "DEMO-A", "section": "1", "references": []},
            {"op": "replace_text", "document": "DEMO-A", "section": "1", "old_text": "30", "new_text": "15"}))
        self.assertEqual(report["validation_errors"][0]["code"], "section_text_unavailable")

    def test_operations_are_ordered_but_final_diff_has_no_transient_fault(self):
        report = lint_amendment(registry(), proposal(
            {"op": "remove", "document": "DEMO-A", "section": "1"},
            {"op": "add", "document": "DEMO-A", "section": "1"}))
        self.assertEqual(report["counts"]["introduced"], 0)
        self.assertEqual(len(report["changes"]), 2)


if __name__ == "__main__":
    unittest.main()
