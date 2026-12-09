import sqlite3,tempfile,unittest
from pathlib import Path
from canadalaw.corpus import Importer,SCHEMA,canonical_citation
from canadalaw.audit import resolve_references
from canadalaw.scopes import classify_explicit_scope
from lxml import etree

class CitationPunctuationTests(unittest.TestCase):
    def test_french_hierarchy_punctuation(self):
        self.assertEqual(canonical_citation('12(1)a)(iii)'), '12(1)(a)(iii)')
        self.assertEqual(canonical_citation('12(1)/a)/iii)'), '12(1)(a)(iii)')
    def test_definition_names_are_opaque(self):
        self.assertEqual(canonical_citation('12{Definition:a)/b)}/c)'), '12{Definition:a)/b)}(c)')
    def test_star_is_metadata_not_designation(self):
        self.assertEqual(canonical_citation('*10(1)'), '10(1)')
    def test_real_french_bare_paragraph_tail_resolves(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'A-1.xml'
            p.write_text('<Statute><Identification><ShortTitle>Essai</ShortTitle></Identification><Body>'
              '<Section><Label>1</Label><Text>Le sous-alinéa <XRefInternal>2</XRefInternal>(1)a)(i) et le sous-alinéa 2(1)a)(i) de la présente loi.</Text></Section>'
              '<Section><Label>2</Label><Subsection><Label>(1)</Label><Paragraph><Label>a)</Label><Subparagraph><Label>i)</Label><Text>Texte.</Text></Subparagraph></Paragraph></Subsection></Section>'
              '</Body></Statute>')
            c=sqlite3.connect(':memory:');c.row_factory=sqlite3.Row;c.executescript(SCHEMA)
            Importer(c,Path(tmp),{}).import_xml(p,'fra','act');resolve_references(c)
            refs=c.execute('select target_label,resolution from refs').fetchall()
            self.assertEqual(len(refs),2)
            self.assertTrue(all(r['target_label']=='2(1)(a)(i)' and r['resolution']=='resolved' for r in refs))
    def test_external_french_scope_keeps_bare_letter_suffix(self):
        root=etree.fromstring('<Text>L’alinéa <XRefInternal>14</XRefInternal>(1)b) de la <XRefExternal reference-type="act" link="B-1">Loi B</XRefExternal>.</Text>')
        d=classify_explicit_scope(root.find('XRefInternal'),'act')
        self.assertEqual(d['action'],'external');self.assertEqual(d['target_label'],'14(1)(b)')

if __name__=='__main__':unittest.main()
