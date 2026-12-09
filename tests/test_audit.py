"""Reference resolver regressions: supported evidence versus inferred scope."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from canadalaw.audit import history_for, resolve_references, statistics, structural_findings
from canadalaw.corpus import Importer, SCHEMA
from canadalaw.scopes import preprocess_explicit_scopes


class ReferenceAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.importer = Importer(self.db, self.root, {})

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def add(self, body, *, code="DEMO-1", language="eng", kind="act", extra=""):
        tag = "Statute" if kind == "act" else "Regulation"
        path = self.root / language / kind / (code + ".xml")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f'<{tag} xmlns:lims="http://justice.gc.ca/lims" in-force="yes"><Identification><ShortTitle>Synthetic fixture</ShortTitle></Identification><Body>{body}</Body>{extra}</{tag}>', encoding="utf-8")
        self.importer.import_xml(path, language, kind)

    def refs(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM refs ORDER BY ref_id")]

    def findings(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM findings ORDER BY finding_id")]

    def test_supported_nested_target_resolves_to_exact_node(self):
        self.add('''<Section><Label>1</Label><Text>Under subsection <XRefInternal>2</XRefInternal>(1)(a), act.</Text></Section>
<Section><Label>2</Label><Subsection><Label>(1)</Label><Paragraph><Label>(a)</Label><Text>Target.</Text></Paragraph></Subsection></Section>''')
        resolve_references(self.db)
        ref = self.refs()[0]
        self.assertEqual(ref["resolution"], "resolved")
        target = self.db.execute("SELECT citation FROM nodes WHERE node_id=?", (ref["target_node"],)).fetchone()[0]
        self.assertEqual(target, "2(1)(a)")
        self.assertEqual(self.findings(), [])

    def test_unqualified_missing_reference_cannot_create_hard_finding(self):
        self.add('<Section><Label>1</Label><Text>Apply section 999.</Text></Section>')
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "inferred_missing_provision_in_snapshot")
        self.assertEqual(self.findings(), [])

    def test_explicit_missing_reference_is_only_a_review_candidate(self):
        self.add('<Section><Label>1</Label><Text>Apply section <XRefInternal>999</XRefInternal>.</Text></Section>')
        resolve_references(self.db)
        finding = self.findings()[0]
        self.assertEqual(finding["kind"], "missing_provision_in_snapshot")
        self.assertEqual(finding["severity"], "review")
        self.assertEqual(finding["legal_error_confirmed"], 0)
        self.assertEqual(json.loads(finding["details_json"])["causal_amendment"], "NOT_ESTABLISHED")

    def test_repealed_source_reference_is_not_an_active_fault(self):
        self.add('<Section><Label>1</Label><Repealed>[Repealed]</Repealed><Text>Apply section <XRefInternal>999</XRefInternal>.</Text></Section>')
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "source_inactive")
        self.assertEqual(self.findings(), [])

    def test_related_source_reference_is_not_resolved_against_current_body(self):
        self.add("", extra='<Schedule id="RelatedProvs"><BillPiece><Section><Label>1</Label><Text>Apply section <XRefInternal>999</XRefInternal>.</Text></Section></BillPiece></Schedule>')
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "not_resolved_context")
        self.assertEqual(self.findings(), [])

    def test_external_scope_overrides_misleading_xrefinternal_markup(self):
        # Matches the structure observed in Canadian Radio-television and
        # Telecommunications Commission Act s.13(1.1), among other real sources.
        self.add('<Section><Label>1</Label><Text>Prepared under section <XRefInternal>86</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.</Text></Section>')
        self.add('<Section><Label>86</Label><Text>External target.</Text></Section>', code="OTHER-2")
        preprocess_explicit_scopes(self.db, self.root)
        resolve_references(self.db)
        numeric = next(r for r in self.refs() if r["target_label"] == "86")
        self.assertEqual(numeric["target_document"], "eng:act:OTHER-2")
        self.assertEqual(numeric["resolution"], "resolved")
        self.assertEqual(self.findings(), [])

    def test_shared_external_scope_for_multiple_marked_labels_does_not_become_local(self):
        self.add('<Section><Label>1</Label><Text>Section <XRefInternal>56</XRefInternal> or <XRefInternal>58</XRefInternal> of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>.</Text></Section>')
        self.add('<Section><Label>56</Label><Text>First.</Text></Section><Section><Label>58</Label><Text>Second.</Text></Section>', code="OTHER-2")
        preprocess_explicit_scopes(self.db, self.root)
        resolve_references(self.db)
        numeric = [r for r in self.refs() if r["target_label"] in {"56", "58"}]
        self.assertEqual(len(numeric), 2)
        for ref in numeric:
            self.assertTrue(ref["target_document"] == "eng:act:OTHER-2" or ref["resolution"] in {"unsupported_scope", "not_resolved_context"})
        self.assertEqual(self.findings(), [])

    def test_reserved_designation_markup_does_not_create_missing_provision_faults(self):
        self.add('<Reserved>[<Emphasis><XRefInternal>322</XRefInternal></Emphasis> to <Emphasis><XRefInternal>399</XRefInternal></Emphasis> reserved]</Reserved>')
        resolve_references(self.db)
        self.assertEqual(self.findings(), [])

    def test_footnote_marker_in_section_label_does_not_hide_numeric_target(self):
        self.add('''<Section><Label>1</Label><Text>Apply section <XRefInternal>10</XRefInternal>.</Text></Section>
<Section><Label><FootnoteRef idref="note">*</FootnoteRef>10</Label><Text>Target text.</Text><Footnote id="note"><Text>Source footnote.</Text></Footnote></Section>''')
        resolve_references(self.db)
        ref = self.refs()[0]
        self.assertEqual(ref["resolution"], "resolved")
        self.assertIsNotNone(ref["target_node"])
        self.assertEqual(self.findings(), [])

    def test_french_and_is_not_expanded_as_a_continuous_range(self):
        self.add('''<Section><Label>1</Label><Text>Voir l’article <XRefInternal>3</XRefInternal>.</Text></Section>
<Section><Label>2 et 4</Label><Repealed>[Abrogés]</Repealed></Section>''', language="fra")
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "missing_provision_in_snapshot")

    def test_true_french_repealed_range_is_resolved_as_repealed_range(self):
        self.add('''<Section><Label>1</Label><Text>Voir l’article <XRefInternal>3</XRefInternal>.</Text></Section>
<Section><Label>2 à 4</Label><Repealed>[Abrogés]</Repealed></Section>''', language="fra")
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "repealed_range_target")
        self.assertEqual(self.findings()[0]["legal_error_confirmed"], 0)

    def test_duplicate_target_is_ambiguous_not_arbitrarily_first(self):
        self.add('''<Section><Label>1</Label><Text>Apply section <XRefInternal>2</XRefInternal>.</Text></Section>
<Section><Label>2</Label><Text>Version A.</Text></Section><Section><Label>2</Label><Text>Version B.</Text></Section>''')
        resolve_references(self.db)
        self.assertEqual(self.refs()[0]["resolution"], "ambiguous_target")
        self.assertIsNone(self.refs()[0]["target_node"])
        self.assertEqual(len(json.loads(self.refs()[0]["note"])["matching_node_ids"]), 2)

    def test_sibling_collision_check_respects_different_parents(self):
        self.add('''<Section><Label>1</Label><Paragraph><Label>(a)</Label><Text>First.</Text></Paragraph></Section>
<Section><Label>2</Label><Paragraph><Label>(a)</Label><Text>Second.</Text></Paragraph></Section>''')
        structural_findings(self.db)
        self.assertFalse(any(r["kind"] == "duplicate_sibling_designation" for r in self.findings()))

    def test_bilingual_inventory_uses_one_instrument_and_ignores_paragraph_layout(self):
        self.add('<Section><Label>1</Label><Paragraph><Label>(a)</Label><Text>English.</Text></Paragraph></Section>')
        self.add('<Section><Label>1</Label><Text>Français.</Text></Section>', language="fra")
        structural_findings(self.db)
        self.assertEqual(self.findings(), [])
        stats = statistics(self.db)
        self.assertEqual(stats["documents"], 2)
        self.assertEqual(stats["unique_instruments"], 1)
        self.assertEqual(stats["formally_translated_corpus_semantic_rules"], 0)
        self.assertEqual(stats["confirmed_legal_errors"], 0)

    def test_bilingual_difference_reports_labels_not_conflict_of_meaning(self):
        self.add('<Section><Label>1</Label><Text>English.</Text></Section>')
        self.add('<Section><Label>2</Label><Text>Français.</Text></Section>', language="fra")
        structural_findings(self.db)
        finding = self.findings()[0]
        self.assertEqual(finding["kind"], "bilingual_section_inventory_difference")
        self.assertEqual(finding["legal_error_confirmed"], 0)
        self.assertIn("neither proves a conflict", json.loads(finding["details_json"])["qualification"])

    def test_child_history_uses_nearest_ancestor_without_inventing_causality(self):
        self.add('''<Section><Label>1</Label><Subsection><Label>(1)</Label><Text>Text.</Text></Subsection>
<HistoricalNote><HistoricalNoteSubItem>2001, c. 2, s. 3</HistoricalNoteSubItem></HistoricalNote></Section>''')
        node = self.db.execute("SELECT node_id FROM nodes WHERE citation='1(1)'").fetchone()[0]
        history = history_for(self.db, node)
        self.assertEqual(history[0]["citation_text"], "2001, c. 2, s. 3")
        self.assertNotIn("causal_amendment", history[0])


if __name__ == "__main__":
    unittest.main()
