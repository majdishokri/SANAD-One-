import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from sanad_one.competition import audit


class CompetitionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'sources').mkdir()
        content = b'fixture'
        (self.root / 'sources' / 'doc.txt').write_bytes(content)
        self.digest = hashlib.sha256(content).hexdigest()
        files = {'Train.csv': 'id,answer\na,x\n', 'Test.csv': 'id,question\nb,y\n',
                 'SampleSubmission.md': '## b\n\n### Evidence\n',
                 'StarterNotebook.ipynb': json.dumps({'nbformat': 4, 'cells': []}),
                 'SourceManifest.csv': f'filename,sha256\ndoc.txt,{self.digest}\n',
                 'AllowedDatasets.csv': 'name\nfixture\n'}
        for name, value in files.items():
            (self.root / name).write_text(value, encoding='utf-8')

    def check(self):
        return audit(self.root, 'id', 'filename', 'sha256')

    def test_verified(self):
        self.assertEqual(self.check()['status'], 'assets_verified')

    def test_missing(self):
        (self.root / 'Test.csv').unlink()
        self.assertIn('Test.csv', self.check()['missing'])

    def test_schema_review(self):
        self.assertEqual(audit(self.root)['status'], 'schema_review_required')

    def test_hash_mismatch(self):
        (self.root / 'sources' / 'doc.txt').write_text('changed')
        r = self.check()
        self.assertEqual(r['status'], 'blocked')
        self.assertEqual(r['checks']['manifest']['hash_mismatch'], 1)

    def test_path_escape(self):
        (self.root / 'SourceManifest.csv').write_text(f'filename,sha256\n../Test.csv,{self.digest}\n')
        self.assertEqual(self.check()['checks']['manifest']['invalid'], 1)

    def test_duplicate_id(self):
        (self.root / 'Test.csv').write_text('id,question\nb,y\nb,z\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_missing_source(self):
        (self.root / 'sources' / 'doc.txt').unlink()
        self.assertEqual(self.check()['checks']['manifest']['missing'], 1)

    def test_bad_header(self):
        (self.root / 'Test.csv').write_text('id,id\nb,y\n')
        self.assertEqual(self.check()['status'], 'blocked')
