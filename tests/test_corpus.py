"""Parser regressions for legal scope, provenance, and safe XML ingestion.

Synthetic XML fixtures deliberately isolate structural risks. They are not
representations of actual Canadian law. Real-source regressions are optional
when the pinned source checkout is available.
"""

import hashlib
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from lxml import etree as ET

from canadalaw.corpus import Importer, SCHEMA, canonical_code, effective_status, own_text


class CorpusParserTests(unittest.TestCase):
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

    def add(self, body, *, code="DEMO-1", language="eng", kind="act", extra="", root_attrs="", doctype=""):
        root_tag = "Statute" if kind == "act" else "Regulation"
        path = self.root / language / kind / (code + ".xml")
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = f'''<?xml version="1.0" encoding="UTF-8"?>
{doctype}
<{root_tag} xmlns:lims="http://justice.gc.ca/lims" in-force="yes" {root_attrs}>
<Identification><ShortTitle>Synthetic fixture only</ShortTitle></Identification>
<Body>{body}</Body>
{extra}
</{root_tag}>'''.encode()
        path.write_bytes(raw)
        self.importer.import_xml(path, language, kind)
        return path

    def rows(self, table, where="", params=()):
        return [dict(row) for row in self.db.execute(f"SELECT * FROM {table} {where}", params)]

    def test_repeated_section_labels_in_distinct_schedules_remain_distinct(self):
        self.add('<Section><Label>1</Label><Text>Body.</Text></Section>', extra='''
<Schedule><ScheduleFormHeading><Label>I</Label></ScheduleFormHeading><Section><Label>1</Label><Text>First schedule.</Text></Section></Schedule>
<Schedule><ScheduleFormHeading><Label>II</Label></ScheduleFormHeading><Section><Label>1</Label><Text>Second schedule.</Text></Section></Schedule>''')
        sections = self.rows("nodes", "WHERE kind='Section'")
        self.assertEqual(len(sections), 3)
        self.assertEqual(len({row["citation"] for row in sections}), 3)
        self.assertEqual(len({row["source_xpath"] for row in sections}), 3)
        self.assertEqual({row["region"] for row in sections}, {"body", "schedule"})

    def test_repeated_paragraph_labels_in_definitions_have_different_scopes(self):
        self.add('''<Section><Label>2</Label><Text>Definitions:</Text>
<Definition><Text><DefinedTermEn>apple</DefinedTermEn> means</Text><Paragraph><Label>(a)</Label><Text>A fruit.</Text></Paragraph></Definition>
<Definition><Text><DefinedTermEn>pear</DefinedTermEn> means</Text><Paragraph><Label>(a)</Label><Text>A different fruit.</Text></Paragraph></Definition>
</Section>''')
        paragraphs = self.rows("nodes", "WHERE kind='Paragraph'")
        self.assertEqual(len({row["citation"] for row in paragraphs}), 2)
        self.assertTrue(all(json.loads(row["attributes_json"])["_in_definition"] for row in paragraphs))

    def test_repealed_subsection_does_not_repeal_active_parent(self):
        self.add('''<Section><Label>1</Label>
<Subsection><Label>(1)</Label><Text><Repealed>[Repealed]</Repealed></Text></Subsection>
<Subsection><Label>(2)</Label><Text>A person must report.</Text></Subsection>
</Section>''')
        nodes = {row["citation"]: row for row in self.rows("nodes")}
        self.assertEqual(nodes["1"]["status"], "present")
        self.assertEqual(nodes["1(1)"]["status"], "repealed")
        self.assertEqual(nodes["1(2)"]["status"], "present")
        candidates = {row["node_id"] for row in self.rows("candidates")}
        self.assertNotIn(nodes["1(1)"]["node_id"], candidates)
        self.assertIn(nodes["1(2)"]["node_id"], candidates)

    def test_repealed_parent_status_propagates_to_children(self):
        self.add('''<Section><Label>1</Label><Repealed>[Repealed]</Repealed>
<Subsection><Label>(1)</Label><Text>Formerly, a person must report.</Text></Subsection></Section>''')
        rows = self.rows("nodes", "WHERE kind IN ('Section','Subsection')")
        self.assertTrue(all(row["status"] == "repealed" for row in rows))
        self.assertEqual(self.rows("candidates"), [])

    def test_not_in_force_child_does_not_change_parent_status(self):
        self.add('''<Section><Label>1</Label><Text>Introductory text.</Text>
<Subsection in-force="no"><Label>(1)</Label><Text>A person must report.</Text></Subsection></Section>''')
        nodes = {row["citation"]: row for row in self.rows("nodes")}
        self.assertEqual(nodes["1"]["status"], "present")
        self.assertEqual(nodes["1(1)"]["status"], "not_in_force")
        self.assertEqual(self.rows("candidates"), [])

    def test_quoted_amending_text_is_not_a_current_rule_candidate(self):
        self.add('''<Section><Label>1</Label><Text>Replace the passage as follows.</Text>
<AmendedText><Section><Label>7</Label><Text>A person must report under section <XRefInternal>8</XRefInternal>.</Text></Section></AmendedText>
</Section>''')
        quoted = self.rows("nodes", "WHERE kind='Section' AND label='7'")[0]
        self.assertEqual(quoted["region"], "quoted_amendment")
        self.assertNotIn(quoted["node_id"], {row["node_id"] for row in self.rows("candidates")})
        self.assertEqual(self.rows("refs")[0]["scope"], "nonoperative_context:quoted_amendment")

    def test_schedule_nested_in_quote_does_not_escape_quoted_context(self):
        self.add('''<Section><Label>1</Label><Text>Replace the schedule.</Text><AmendedText>
<Schedule><ScheduleFormHeading><Label>I</Label></ScheduleFormHeading>
<Section><Label>1</Label><Text>A person must report.</Text></Section></Schedule>
</AmendedText></Section>''')
        nested = self.rows("nodes", "WHERE kind='Schedule'")[0]
        self.assertEqual(nested["region"], "quoted_amendment")
        self.assertEqual(self.rows("candidates"), [])

    def test_nested_related_schedule_does_not_become_operative_schedule(self):
        self.add("", extra='''<Schedule id="RelatedProvs"><BillPiece><RelatedOrNotInForce>
<Section><Label>10</Label><Schedule><ScheduleFormHeading><Label>I</Label></ScheduleFormHeading>
<Section><Label>1</Label><Text>A person must report.</Text></Section></Schedule></Section>
</RelatedOrNotInForce></BillPiece></Schedule>''')
        sections = self.rows("nodes", "WHERE kind='Section'")
        self.assertTrue(all(row["region"] == "related_provision" for row in sections))
        self.assertEqual(self.rows("candidates"), [])

    def test_related_and_uncommenced_material_are_retained_but_separate(self):
        self.add('<Section><Label>1</Label><Text>Body text.</Text></Section>', extra='''
<Schedule id="RelatedProvs"><BillPiece><Section><Label>1</Label><Text>A person must report.</Text></Section></BillPiece></Schedule>
<Schedule id="NifProvs"><BillPiece><Section><Label>1</Label><Text>A person must report.</Text></Section></BillPiece></Schedule>''')
        sections = self.rows("nodes", "WHERE kind='Section'")
        self.assertEqual(len(sections), 3)
        self.assertEqual({row["region"] for row in sections}, {"body", "related_provision", "not_in_force_material"})
        self.assertEqual(next(row for row in sections if row["region"] == "not_in_force_material")["status"], "not_in_force")
        self.assertEqual(self.rows("candidates"), [])

    def test_xref_internal_suffix_outside_markup_is_preserved(self):
        self.add('''<Section><Label>1</Label><Text>Under subsection <XRefInternal>7</XRefInternal>(2)(a), provide notice.</Text></Section>''')
        refs = self.rows("refs")
        self.assertEqual(len(refs), 1)
        self.assertEqual(refs[0]["target_label"], "7(2)(a)")
        self.assertEqual(refs[0]["scope"], "markup_internal")

    def test_explicit_external_lexical_citation_keeps_external_instrument(self):
        self.add('''<Section><Label>1</Label><Text>Under subsection 7(2) of the <XRefExternal reference-type="act" link="OTHER-2">Other Act</XRefExternal>, provide notice.</Text></Section>''')
        ref = self.rows("refs", "WHERE extraction='lexical_candidate'")[0]
        self.assertEqual(ref["scope"], "lexical_explicit_external")
        self.assertEqual(ref["target_code"], "OTHER-2")
        self.assertEqual(ref["target_label"], "7(2)")

    def test_citation_inside_external_markup_is_not_reextracted_as_local(self):
        self.add('''<Section><Label>1</Label><Text>See <XRefExternal reference-type="act" link="OTHER-2">section 7 of the Other Act</XRefExternal>.</Text></Section>''')
        local = self.rows("refs", "WHERE extraction='lexical_candidate' AND target_code='DEMO-1'")
        self.assertEqual(local, [])

    def test_french_external_citation_keeps_target_and_canonical_codes(self):
        self.add('''<Section><Label>1</Label><Text>Selon l’article 7 du <XRefExternal reference-type="regulation" link="DORS/2000-1">Règlement</XRefExternal>, un avis est fourni.</Text></Section>''', language="fra")
        ref = self.rows("refs", "WHERE extraction='lexical_candidate'")[0]
        self.assertEqual(ref["scope"], "lexical_explicit_external")
        self.assertEqual(canonical_code(ref["target_code"]), "SOR-2000-1")
        self.assertEqual(canonical_code("TR/1982-1"), "SI-1982-1")
        self.assertEqual(canonical_code("C.R.C., ch. 123"), "C.R.C.,_c._123")

    def test_bilingual_documents_do_not_count_as_two_instruments(self):
        self.add('<Section><Label>1</Label><Text>English.</Text></Section>', kind="regulation", code="SOR-2000-1")
        self.add('<Section><Label>1</Label><Text>Français.</Text></Section>', language="fra", kind="regulation", code="DORS-2000-1")
        docs = self.rows("documents")
        self.assertEqual(len(docs), 2)
        self.assertEqual(len({row["instrument_id"] for row in docs}), 1)
        self.assertEqual({row["language"] for row in docs}, {"eng", "fra"})

    def test_history_subitem_preserves_enactment_id_and_source_node(self):
        self.add('''<Section lims:fid="fid-1" lims:id="id-1" lims:enacted-date="2001-01-01"><Label>1</Label><Text>Text.</Text>
<HistoricalNote><HistoricalNoteSubItem lims:enactId="annual-2001-2" type="amended">2001, c. 2, s. 3</HistoricalNoteSubItem></HistoricalNote>
</Section>''')
        history = self.rows("history")[0]
        node = self.rows("nodes", "WHERE node_id=?", (history["node_id"],))[0]
        self.assertEqual(history["enact_id"], "annual-2001-2")
        self.assertEqual(history["citation_text"], "2001, c. 2, s. 3")
        self.assertEqual(node["citation"], "1")
        self.assertEqual(node["lims_fid"], "fid-1")
        self.assertEqual(node["enacted_date"], "2001-01-01")

    def test_plain_historical_note_is_not_dropped(self):
        self.add('''<Section><Label>1</Label><Text>Text.</Text><HistoricalNote>R.S., c. C-22</HistoricalNote></Section>''')
        histories = self.rows("history")
        self.assertEqual([row["citation_text"] for row in histories], ["R.S., c. C-22"])

    def test_own_text_avoids_child_and_editorial_double_counting(self):
        node = ET.fromstring('''<Section><MarginalNote>Title must not become a rule.</MarginalNote><Label>1</Label><Text>Introductory text.</Text>
<Subsection><Label>(1)</Label><Text>The child must report.</Text></Subsection><HistoricalNote>Old history.</HistoricalNote></Section>''')
        self.assertEqual(own_text(node), "Introductory text.")

    def test_source_hash_and_xpath_are_reproducible(self):
        path = self.add('''<Section><Label>1</Label><Subsection><Label>(1)</Label><Text>First.</Text></Subsection>
<Subsection><Label>(2)</Label><Text>Second.</Text></Subsection></Section>''')
        doc = self.rows("documents")[0]
        self.assertEqual(doc["source_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        tree = ET.parse(str(path), ET.XMLParser(resolve_entities=False, no_network=True))
        for node in self.rows("nodes"):
            self.assertEqual(len(tree.xpath(node["source_xpath"])), 1)
            self.assertEqual(node["text_sha256"], hashlib.sha256(node["own_text"].encode()).hexdigest())

    def test_external_entity_is_not_expanded_or_read(self):
        secret = self.root / "unrelated-secret.txt"
        secret.write_text("MUST_NOT_APPEAR_IN_LEGAL_TEXT", encoding="utf-8")
        doctype = f'<!DOCTYPE Statute [<!ENTITY remote SYSTEM "{secret.as_uri()}">]>'
        self.add('<Section><Label>1</Label><Text>Text &remote;</Text></Section>', doctype=doctype)
        self.assertEqual(self.importer.errors, [])
        corpus_text = " ".join(row["own_text"] for row in self.rows("nodes"))
        self.assertNotIn("MUST_NOT_APPEAR_IN_LEGAL_TEXT", corpus_text)

    def test_external_dtd_is_not_required_to_parse_document(self):
        self.add('<Section><Label>1</Label><Text>Text.</Text></Section>', doctype='<!DOCTYPE Statute SYSTEM "https://example.invalid/never-fetch.dtd">')
        self.assertEqual(self.importer.errors, [])
        self.assertEqual(len(self.rows("documents")), 1)

    def test_malformed_xml_is_recorded_not_silently_skipped(self):
        path = self.root / "eng" / "act" / "BROKEN.xml"
        path.parent.mkdir(parents=True)
        path.write_text("<Statute><Body>")
        self.importer.import_xml(path, "eng", "act")
        self.assertEqual(len(self.importer.errors), 1)
        self.assertEqual(self.rows("source_files")[0]["parse_status"], "error")
        self.assertEqual(self.rows("documents"), [])


if __name__ == "__main__":
    unittest.main()
