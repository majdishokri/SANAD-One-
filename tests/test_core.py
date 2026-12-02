import unittest
from sanad_one.core import Evidence, Edge, impact
from sanad_one.registry import ENGINES

class ProofTests(unittest.TestCase):
    def setUp(self):
        self.e = Evidence('s', 'row:1', 'fixture')
        self.edges = [Edge('a','b',self.e), Edge('b','c',self.e), Edge('c','a',self.e), Edge('a','d',self.e,False)]
    def run_graph(self, **kw):
        args = dict(question_id='q', root='a', edges=self.edges, allowed_nodes={'a','b','c','d'}, allowed_sources={'s'})
        args.update(kw)
        return impact(**args)
    def test_path(self):
        r = self.run_graph()
        self.assertEqual([x.node for x in r.impacts], ['b','c'])
        self.assertEqual(len(r.impacts[1].path),2)
        self.assertEqual(r.coverage,'complete_within_input')
    def test_permissions(self):
        r=self.run_graph(allowed_nodes={'a','b','d'})
        self.assertEqual([x.node for x in r.impacts],['b'])
        self.assertEqual(r.coverage,'partial')
        self.assertEqual(r.warnings, ('unavailable evidence or node',))
        self.assertTrue(all(e.source != 'c' and e.target != 'c' for hit in r.impacts for e in hit.path))
    def test_source_permissions(self):
        self.assertEqual(self.run_graph(allowed_sources=set()).impacts,())
    def test_depth_budget(self):
        self.assertEqual(self.run_graph(max_hops=1).coverage,'partial')
    def test_node_budget(self):
        self.assertEqual(self.run_graph(max_nodes=1).impacts,())
    def test_root(self):
        self.assertEqual(self.run_graph(root='private').impacts,())
    def test_bad_budget(self):
        with self.assertRaises(ValueError): self.run_graph(max_nodes=0)
    def test_missing_evidence(self):
        r=self.run_graph(edges=[Edge('a','b',Evidence('s','',''))])
        self.assertEqual(r.impacts,())
        self.assertEqual(r.coverage,'partial')
    def test_digest(self):
        self.assertEqual(len(self.e.digest),64)
        self.assertNotEqual(self.e.digest,Evidence('s','row:1','changed').digest)
    def test_registry(self):
        self.assertTrue(all(e.status!='validated' for e in ENGINES))
