import json
import unittest
from sanad_one.agent import Agent, Generation, Tool
from sanad_one.agent_cli import ScriptedPlanner
from sanad_one.scenario import build_tools
from sanad_one.numerics import Option, optimize, fixed_point
from sanad_one.falcon import FalconPlanner

class Fake:
    name='fake'
    def __init__(self, text, tokens=1): self.text,self.tokens=text,tokens
    def generate(self,prompt,max_new_tokens): return Generation(self.text,self.tokens)

class AgentTests(unittest.TestCase):
    def ask(self, raw, tokens=1):
        return Agent(Fake(raw,tokens),build_tools(),32).ask('What should we do?')
    def test_impact(self):
        r=self.ask('{"tool":"impact"}')
        self.assertEqual(r['status'],'computed')
        self.assertEqual([i['node'] for i in r['result']['impacts']],['stop-B','stop-C'])
        self.assertEqual(len(r['result']['impacts'][1]['path']),2)
        self.assertEqual(len(r['result']['impacts'][0]['path'][0]['evidence']['sha256']),64)
    def test_optimize(self):
        r=self.ask('{"tool":"optimize"}')
        self.assertEqual(r['result']['option'],'B')
        self.assertTrue(r['result']['feasible'])
    def test_math(self):
        r=self.ask('{"tool":"fixed_point"}')
        self.assertEqual((r['result']['solution'],r['result']['residual']),('6','0'))
    def test_sources(self):
        self.assertEqual(len(self.ask('{"tool":"sources"}')['result']['evidence']),3)
    def test_unknown(self):
        self.assertEqual(self.ask('{"tool":"shell"}')['status'],'abstained')
    def test_duplicate(self):
        self.assertEqual(self.ask('{"tool":"impact","tool":"optimize"}')['status'],'abstained')
    def test_extra_keys(self):
        self.assertEqual(self.ask('{"tool":"impact","params":{"root":"private"}}')['status'],'abstained')
    def test_malformed(self):
        for value in ['no JSON','[]','{"tool":[]}','{"tool":"impact"} garbage']:
            self.assertEqual(self.ask(value)['status'],'abstained')
    def test_token_budget(self):
        self.assertEqual(self.ask('{"tool":"impact"}',33)['status'],'abstained')
    def test_no_model_on_invalid_question(self):
        a=Agent(Fake('{}'),build_tools())
        self.assertEqual(a.ask('')['model_calls'],0)
    def test_failing_tool(self):
        def fail(): raise RuntimeError('private detail')
        r=Agent(Fake('{"tool":"x"}'),{'x':Tool('fail',fail)}).ask('x')
        self.assertEqual(r['status'],'abstained')
        self.assertNotIn('private detail',json.dumps(r))
    def test_failed_model(self):
        class Failed:
            name='failed'
            def generate(self,*args): raise RuntimeError('secret')
        r=Agent(Failed(),build_tools()).ask('x')
        self.assertEqual(r['reason'],'model failure')
    def test_invalid_revision(self):
        with self.assertRaises(ValueError): FalconPlanner('main')
    def test_contractivity(self):
        with self.assertRaises(ValueError): fixed_point('1','3')
    def test_no_action(self):
        self.assertEqual(optimize((Option('a',100,2),),10)['option'],'no-action')
    def test_tie(self):
        self.assertEqual(optimize((Option('a',5,2),Option('b',4,2)),10)['option'],'b')
    def test_negative_cost(self):
        with self.assertRaises(ValueError): optimize((Option('a',-1,3),),10)
    def test_scripted_label(self):
        r=Agent(ScriptedPlanner('impact'),build_tools()).ask('route')
        self.assertEqual(r['model'],'scripted-test-double')
