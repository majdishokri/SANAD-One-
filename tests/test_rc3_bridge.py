import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from sanad_one.rc3_bridge import run_rc3, validate_output


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.trace = self.root / 'fixture.npz'
        self.trace.write_bytes(b'mock evidence, not a real NPZ')
        self.rev = 'a' * 40
        self.data = {'alerts': [False]*6+[True], 'probabilities': [0.1]*6+[0.5], 'threshold': 0.5}

    def invoke(self, approved=True):
        return run_rc3(self.root, self.trace, self.rev, 'healthy', approved=approved)

    @patch('sanad_one.rc3_bridge.subprocess.run')
    def test_mock_integration(self, run):
        run.side_effect = [SimpleNamespace(stdout=v) for v in [self.rev, '', 'integrity pass', json.dumps(self.data)]]
        r = self.invoke()
        self.assertEqual(r['result'], self.data)
        self.assertEqual(r['status'], 'research_only')
        self.assertEqual(len(r['evidence_sha256']), 64)
        self.assertEqual(run.call_count, 4)

    @patch('sanad_one.rc3_bridge.subprocess.run')
    def test_approval(self, run):
        with self.assertRaises(ValueError): self.invoke(False)
        run.assert_not_called()

    @patch('sanad_one.rc3_bridge.subprocess.run')
    def test_revision(self, run):
        run.return_value = SimpleNamespace(stdout='b'*40)
        with self.assertRaises(ValueError): self.invoke()
        self.assertEqual(run.call_count, 1)

    @patch('sanad_one.rc3_bridge.subprocess.run')
    def test_dirty(self, run):
        run.side_effect = [SimpleNamespace(stdout=self.rev), SimpleNamespace(stdout=' M rc3.py')]
        with self.assertRaises(ValueError): self.invoke()
        self.assertEqual(run.call_count, 2)

    def test_wrong_threshold(self):
        with self.assertRaises(ValueError): validate_output({**self.data, 'threshold': 0.9})

    def test_wrong_length(self):
        with self.assertRaises(ValueError): validate_output({**self.data, 'alerts': []})

    def test_nonfinite(self):
        with self.assertRaises(ValueError): validate_output({**self.data, 'probabilities': [float('nan')]*7})

    def test_inconsistent(self):
        with self.assertRaises(ValueError): validate_output({**self.data, 'alerts': [False]*7})

    def test_valid(self):
        self.assertEqual(validate_output(self.data), self.data)
