"""Regression tests for real constitutional HTML boundary and hierarchy risks."""

import hashlib
import tempfile
import unittest
from pathlib import Path

from canadalaw.constitution import parse_constitution


SOURCE = Path(__file__).resolve().parents[1] / "data" / "source" / "constitution"


@unittest.skipUnless((SOURCE / "eng.html").exists() and (SOURCE / "fra.html").exists(), "constitutional source fixtures absent")
class ConstitutionSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.english = parse_constitution(SOURCE / "eng.html", "eng")
        cls.french = parse_constitution(SOURCE / "fra.html", "fra")

    def section(self, doc_id, label, french=False):
        docs = self.french if french else self.english
        document = next(doc for doc in docs if doc["id"] == doc_id)
        return next(node for node in document["nodes"] if node["kind"] == "Section" and node["label"] == label)

    def test_three_acts_are_distinct_and_hashes_match_source(self):
        for language, docs in [("eng", self.english), ("fra", self.french)]:
            self.assertEqual([doc["id"] for doc in docs], ["constitution-1867", "canada-act-1982", "constitution-1982"])
            digest = hashlib.sha256((SOURCE / f"{language}.html").read_bytes()).hexdigest()
            self.assertTrue(all(doc["source_sha256"] == digest for doc in docs))
            nodes = [node for doc in docs for node in doc["nodes"]]
            self.assertEqual(len(nodes), len({node["id"] for node in nodes}))
            identifiers = {node["id"] for node in nodes}
            self.assertTrue(all(node["parent_id"] is None or node["parent_id"] in identifiers for node in nodes))
        all_ids = [node["id"] for doc in self.english + self.french for node in doc["nodes"]]
        self.assertEqual(len(all_ids), len(set(all_ids)))

    def test_numbered_section_counts_do_not_include_preamble_or_endnotes(self):
        for docs in [self.english, self.french]:
            counts = [sum(node["kind"] == "Section" for node in doc["nodes"]) for doc in docs]
            self.assertEqual(counts, [155, 4, 65])
            self.assertEqual(sum(node["kind"] == "Schedule" for doc in docs for node in doc["nodes"]), 7)
            self.assertTrue(all(node["label"] for doc in docs for node in doc["nodes"] if node["kind"] == "Section"))
            self.assertFalse(any(node["source_anchor"].startswith(("end", "h-64")) for doc in docs for node in doc["nodes"]))
        charter_preambles = [node for node in self.english[2]["nodes"] if node["kind"] == "Preamble"]
        self.assertEqual(len(charter_preambles), 1)
        self.assertIn("supremacy of God", charter_preambles[0]["text"])
        self.assertFalse(any("The enacting clause was repealed" in node["text"] for doc in self.english for node in doc["nodes"]))

    def test_repeated_source_anchor_is_disambiguated_by_act_and_part_page(self):
        sections = [self.section(doc_id, "1") for doc_id in ["constitution-1867", "canada-act-1982", "constitution-1982"]]
        self.assertEqual({node["source_anchor"] for node in sections}, {"s-1"})
        self.assertEqual(len({node["id"] for node in sections}), 3)
        self.assertEqual([node["source_url"].split("/")[-1] for node in sections], ["page-1.html#s-1", "page-11.html#s-1", "page-12.html#s-1"])

    def test_actual_subsection_and_nested_paragraph_structure(self):
        parent = self.section("constitution-1867", "92A")
        nodes = self.english[0]["nodes"]
        subsections = [node for node in nodes if node["parent_id"] == parent["id"] and node["kind"] == "Subsection"]
        self.assertEqual([node["label"] for node in subsections], ["(1)", "(2)", "(3)", "(4)", "(5)", "(6)"])
        first = subsections[0]
        paragraphs = [node for node in nodes if node["parent_id"] == first["id"]]
        self.assertEqual([node["label"] for node in paragraphs], ["(a)", "(b)", "(c)"])
        self.assertNotIn("exploration for", first["text"])
        self.assertIn("exploration for", paragraphs[0]["text"])
        self.assertTrue(all(node["section_label"] == "92A" for node in paragraphs))
        self.assertEqual(parent["text"], "")
        self.assertIn("exploration for", parent["full_text"])

    def test_continuation_after_list_is_not_attached_to_final_paragraph(self):
        section = self.section("constitution-1982", "43")
        nodes = self.english[2]["nodes"]
        continuations = [node for node in nodes if node["parent_id"] == section["id"] and node["kind"] == "Continuation"]
        self.assertEqual(len(continuations), 1)
        self.assertIn("only where so authorized", continuations[0]["text"])
        self.assertIn("only where so authorized", section["full_text"])

    def test_schedule_amendment_table_does_not_create_fake_sections(self):
        rows = [node for node in self.english[2]["nodes"] if node["kind"] == "TableRow"]
        self.assertEqual(len(rows), 30)
        self.assertEqual(rows[0]["label"], "1.")
        self.assertEqual(len(rows[0]["cells"]), 4)
        self.assertIn("Section 1 is repealed", rows[0]["text"])
        self.assertEqual(rows[0]["region"], "schedule")
        self.assertFalse(any(node["kind"] == "Section" and node["region"] == "schedule" for node in self.english[2]["nodes"]))

    def test_repeal_is_local_and_notes_are_separate(self):
        repealed = self.section("constitution-1867", "2")
        self.assertEqual(repealed["status"], "repealed")
        self.assertEqual(repealed["text"], "Repealed.")
        self.assertTrue(repealed["note_references"])
        self.assertEqual(self.section("constitution-1867", "91")["status"], "present_in_consolidation")
        for doc in self.english:
            for node in doc["nodes"]:
                self.assertNotIn("End note", node["text"])
                self.assertNotIn("Marginal note:", node["text"])

    def test_language_authority_and_french_text_are_preserved(self):
        self.assertEqual(self.french[0]["legal_authority"], "translation_not_enacted")
        self.assertEqual(self.french[1]["legal_authority"], "enacted_language_version")
        self.assertEqual(self.french[2]["legal_authority"], "enacted_language_version")
        self.assertIn("droits et libertés", self.section("constitution-1982", "1", french=True)["text"])
        self.assertNotIn("Ã", self.section("constitution-1982", "1", french=True)["text"])


class ConstitutionInputTests(unittest.TestCase):
    def test_wrong_document_and_language_fail_explicitly(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "wrong.html"
            path.write_text("<html><p>Not a constitutional consolidation</p></html>")
            with self.assertRaisesRegex(ValueError, "heading h-1"):
                parse_constitution(path, "eng")
            with self.assertRaisesRegex(ValueError, "language"):
                parse_constitution(path, "de")


if __name__ == "__main__":
    unittest.main()
