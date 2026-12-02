import unittest
from types import SimpleNamespace
from sanad_one.urban import Index, Record
from sanad_one.urban_qa import answer

class Planner:
    name='test-double'
    def __init__(self,text,tokens=10): self.text,self.tokens=text,tokens
    def generate(self,prompt,budget): return SimpleNamespace(text=self.text,tokens=self.tokens)

class QATests(unittest.TestCase):
    def setUp(self):
        self.index=Index([Record('a','public','row 2','Route 1 serves stop A'),Record('b','private','row 3','Route 1 serves stop B')])
    def run_case(self,raw,tokens=10):
        return answer(Planner(raw,tokens),self.index,'Route 1','',{'public'})
    def test_valid(self):
        r=self.run_case('{"answer":"Stop A","evidence":["a"]}')
        self.assertEqual(r['status'],'cited_unverified')
        self.assertEqual(r['evidence'][0]['locator'],'row 2')
        self.assertEqual(r['calls'],1)
    def test_private(self):
        self.assertEqual(self.run_case('{"answer":"Stop B","evidence":["b"]}')['status'],'abstained')
    def test_bad_json(self):
        self.assertEqual(self.run_case('invalid')['status'],'abstained')
    def test_budget(self):
        self.assertEqual(self.run_case('{"answer":"Stop A","evidence":["a"]}',2049)['status'],'abstained')
    def test_no_sources(self):
        self.assertEqual(answer(Planner(''),self.index,'Route 1','',set())['calls'],0)
