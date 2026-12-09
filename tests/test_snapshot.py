import hashlib,json,tempfile,unittest
from pathlib import Path
from canadalaw.snapshot import source_revision

class ArchiveProvenanceTests(unittest.TestCase):
    def setup_archive(self,folder):
        src=Path(folder)/'justice';src.mkdir();p=src/'law.xml';p.write_text('<Statute/>')
        manifest={'revision':'1'*40,'files':[{'path':'law.xml','sha256':hashlib.sha256(p.read_bytes()).hexdigest()}]}
        (Path(folder)/'justice-snapshot.json').write_text(json.dumps(manifest));return src
    def test_exact_archived_source_retains_revision(self):
        with tempfile.TemporaryDirectory() as tmp:self.assertEqual(source_revision(self.setup_archive(tmp)),'1'*40)
    def test_changed_source_cannot_claim_pinned_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=self.setup_archive(tmp);(src/'law.xml').write_text('<Different/>')
            with self.assertRaises(ValueError):source_revision(src)
    def test_extra_source_file_fails_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            src=self.setup_archive(tmp);(src/'extra.xml').write_text('<Extra/>')
            with self.assertRaises(ValueError):source_revision(src)
    def test_unrecorded_archive_is_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(source_revision(Path(tmp)),'UNRECORDED')

if __name__=='__main__':unittest.main()
