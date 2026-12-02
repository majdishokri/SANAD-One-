import json
import tempfile
from types import SimpleNamespace
from pathlib import Path
import unittest
from unittest.mock import patch
from sanad_one.native_runner import verify, native, HOK, MFR


def hok_rows():
    return [dict(kappa=k,cycles=10,converged=True,reported_residual=0,analytic_residual=0,endpoint_error=0,transverse_error=0) for k in (0.0,0.5,0.9)]


def mfr_rows():
    return [dict(seed=s,scenario=c,objective=0.01,reference_objective=0.01,objective_gap=0,objective_consistency=0,power_violation=0,reference_power_violation=0,residual=0,converged=True,oracle_gain=True) for s in (11,12) for c in ('single_drift','hard_outage','two_outages')]


class NativeTests(unittest.TestCase):
    def test_hok(self): self.assertTrue(verify('hok',hok_rows())['all_passed'])
    def test_mfr(self): self.assertEqual(verify('mfr',mfr_rows())['passed'],6)
    def test_scripts_syntax(self):
        compile(HOK,'hok','exec'); compile(MFR,'mfr','exec')
    def test_missing(self):
        with self.assertRaises(ValueError): verify('hok',hok_rows()[:-1])
    def test_duplicate(self):
        r=hok_rows();r[1]=r[0]
        with self.assertRaises(ValueError): verify('hok',r)
    def test_nonfinite(self):
        r=hok_rows();r[0]['endpoint_error']=float('nan')
        self.assertFalse(verify('hok',r)['all_passed'])
    def test_hok_wrong_endpoint(self):
        r=hok_rows();r[0]['endpoint_error']=0.1
        self.assertEqual(verify('hok',r)['passed'],2)
    def test_mfr_constraint(self):
        r=mfr_rows();r[0]['power_violation']=0.01
        self.assertFalse(verify('mfr',r)['all_passed'])
    def test_mfr_gap(self):
        r=mfr_rows();r[0]['objective']=0.02
        self.assertFalse(verify('mfr',r)['all_passed'])
    def test_mfr_oracle_label(self):
        r=mfr_rows();r[0]['oracle_gain']=False
        self.assertFalse(verify('mfr',r)['all_passed'])
    @patch('sanad_one.native_runner.subprocess.run')
    def test_no_approval(self,run):
        with self.assertRaises(ValueError): native('hok','.', 'a'*40)
        run.assert_not_called()
    @patch('sanad_one.native_runner.subprocess.run')
    def test_mocked_execution(self,run):
        with tempfile.TemporaryDirectory() as d:
            root=str(Path(d).resolve()); rev='a'*40
            run.side_effect=[SimpleNamespace(stdout=x) for x in (root,rev,'',json.dumps(hok_rows()),root,rev,'')]
            r=native('hok',root,rev,approved=True)
            self.assertEqual(r['status'],'qualification_passed')
            self.assertEqual(run.call_count,7)
            self.assertIn('-I',run.call_args_list[3].args[0])
            self.assertFalse(r['hardware_action'])
    @patch('sanad_one.native_runner.subprocess.run')
    def test_dirty_checkout(self,run):
        with tempfile.TemporaryDirectory() as d:
            root=str(Path(d).resolve()); rev='a'*40
            run.side_effect=[SimpleNamespace(stdout=x) for x in (root,rev,' M file')]
            with self.assertRaises(ValueError): native('mfr',root,rev,approved=True)
            self.assertEqual(run.call_count,3)
    def test_rc3_requires_trace(self):
        with self.assertRaises(ValueError): native('rc3','.', 'a'*40,approved=True)
