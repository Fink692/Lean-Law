"""Regression checks for explicit scope correction from original source XML."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from lxml import etree as ET

from canadalaw.corpus import Importer, SCHEMA
from canadalaw.scopes import classify_explicit_scope, preprocess_explicit_scopes


class ExplicitScopeGrammarTests(unittest.TestCase):
    def classify(self, text, index=0, kind="act"):
        node = ET.fromstring(("<Text>" + text + "</Text>").encode())
        marker = node.findall(".//XRefInternal")[index]
        return classify_explicit_scope(marker, kind)

    def test_single_explicit_external_target(self):
        result = self.classify('section <XRefInternal>86</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.')
        self.assertEqual((result["action"], result["target_code"], result["target_label"]), ("external", "OTHER-2", "86"))

    def test_numeric_suffix_outside_markup_is_not_lost(self):
        result = self.classify('subsection <XRefInternal>7</XRefInternal> (2)(a) of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.')
        self.assertEqual(result["action"], "external")
        self.assertEqual(result["target_label"], "7(2)(a)")

    def test_two_marked_numbers_share_following_external_scope(self):
        text = 'sections <XRefInternal>56</XRefInternal> or <XRefInternal>58</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.'
        for i in (0, 1):
            result = self.classify(text, i)
            self.assertEqual((result["action"], result["target_code"]), ("external", "OTHER-2"))

    def test_longer_list_and_relative_subsections_share_external_scope(self):
        text = 'subsections <XRefInternal>5</XRefInternal>(1), (2) and 6(3) of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.'
        result = self.classify(text)
        self.assertEqual(result["action"], "external")
        self.assertEqual(result["target_label"], "5(1)")

    def test_french_scope_and_citation_list(self):
        text = 'articles <XRefInternal>5</XRefInternal> à <XRefInternal>8</XRefInternal> de la <XRefExternal reference-type="act" link="OTHER-2">Loi</XRefExternal>.'
        self.assertEqual(self.classify(text)["target_code"], "OTHER-2")

    def test_french_contracted_scope(self):
        result = self.classify('article <XRefInternal>5</XRefInternal> de l’<XRefExternal reference-type="act" link="OTHER-2">Autre loi</XRefExternal>.')
        self.assertEqual(result["action"], "external")

    def test_of_the_act_is_unsupported_without_unique_link(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of the Act.')["action"], "unsupported")

    def test_of_that_act_is_unsupported_without_unique_link(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of that Act.')["action"], "unsupported")

    def test_named_unlinked_instrument_is_not_assumed_local(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of the Other Act.')["action"], "unsupported")

    def test_explicit_current_act_is_preserved(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of this Act.')["action"], "unchanged")
        self.assertEqual(self.classify('article <XRefInternal>5</XRefInternal> de la présente loi.')["action"], "unchanged")

    def test_act_reference_in_regulation_is_not_assumed_local(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of this Act.', kind="regulation")["action"], "unsupported")

    def test_explicit_current_regulations_are_preserved(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of these Regulations.', kind="regulation")["action"], "unchanged")
        self.assertEqual(self.classify('article <XRefInternal>5</XRefInternal> du présent règlement.', kind="regulation")["action"], "unchanged")

    def test_external_document_with_no_link_is_unsupported(self):
        self.assertEqual(self.classify('section <XRefInternal>5</XRefInternal> of the <XRefExternal reference-type="act">Other Act</XRefExternal>.')["action"], "unsupported")

    def test_multiple_linked_instruments_are_not_arbitrarily_first(self):
        text = 'section <XRefInternal>5</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal> or the <XRefExternal reference-type="act" link="THIRD-3">Third Act</XRefExternal>.'
        self.assertEqual(self.classify(text)["action"], "unsupported")

    def test_unrelated_later_external_reference_does_not_steal_current_scope(self):
        text = 'section <XRefInternal>5</XRefInternal> of this Act, with a report under the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.'
        self.assertEqual(self.classify(text)["action"], "unchanged")

    def test_no_explicit_scope_does_not_claim_scope_verification(self):
        result = self.classify('section <XRefInternal>5</XRefInternal> applies to reports.')
        self.assertEqual(result["action"], "unchanged")
        self.assertIn("supported citation grammar", result["reason"])


class ExplicitScopeDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / "eng" / "acts" / "DEMO-1.xml"
        self.path.parent.mkdir(parents=True)
        self.path.write_text('''<Statute><Identification><ShortTitle>Synthetic Act</ShortTitle></Identification><Body><Section><Label>1</Label><Text>
Under section <XRefInternal>5</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>, report.</Text></Section></Body></Statute>''', encoding="utf-8")
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        Importer(self.db, self.root, {}).import_xml(self.path, "eng", "act")

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def numeric(self):
        return self.db.execute("SELECT * FROM refs WHERE tag='XRefInternal'").fetchone()

    def test_preprocessor_corrects_and_preserves_original_metadata(self):
        before = dict(self.numeric())
        result = preprocess_explicit_scopes(self.db, self.root)
        row = self.numeric()
        self.assertEqual(result["corrected_external"], 1)
        self.assertEqual(row["target_code"], "OTHER-2")
        self.assertEqual(row["scope"], "markup_internal_explicit_external")
        provenance = json.loads(row["attributes_json"])["_explicit_scope_review"]
        self.assertEqual(provenance["original_target_code"], before["target_code"])
        self.assertEqual(provenance["source_xpath"], before["source_xpath"])
        self.assertTrue(provenance["source_sha256_verified"])

    def test_changed_source_hash_fails_closed(self):
        self.path.write_text(self.path.read_text() + "\n", encoding="utf-8")
        result = preprocess_explicit_scopes(self.db, self.root)
        self.assertEqual(result["source_context_failures"], 1)
        self.assertEqual(self.numeric()["scope"], "unsupported_source_context")
        self.assertIn("SHA-256", self.numeric()["note"])

    def test_invalid_xpath_fails_closed(self):
        self.db.execute("UPDATE refs SET source_xpath='/Statute/NoSuchElement' WHERE tag='XRefInternal'")
        result = preprocess_explicit_scopes(self.db, self.root)
        self.assertEqual(result["source_context_failures"], 1)
        self.assertEqual(self.numeric()["scope"], "unsupported_source_context")

    def test_second_run_does_not_overwrite_original_provenance(self):
        preprocess_explicit_scopes(self.db, self.root)
        before = self.numeric()["attributes_json"]
        again = preprocess_explicit_scopes(self.db, self.root)
        self.assertEqual(again["corrected_external"], 0)
        self.assertEqual(self.numeric()["attributes_json"], before)

    def test_old_resolution_is_cleared_after_target_changes(self):
        self.db.execute("UPDATE refs SET resolution='resolved',target_document='eng:act:DEMO-1',target_node=0 WHERE tag='XRefInternal'")
        preprocess_explicit_scopes(self.db, self.root)
        row = self.numeric()
        self.assertEqual(row["resolution"], "pending")
        self.assertIsNone(row["target_document"])
        self.assertIsNone(row["target_node"])


if __name__ == "__main__":
    unittest.main()
