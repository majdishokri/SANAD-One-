import tempfile
import unittest
import zipfile
from pathlib import Path
from sanad_one.urban import Index, Record, gtfs_route_stops

class UrbanTests(unittest.TestCase):
    def setUp(self):
        self.a=Record('a','public','row 1','route access')
        self.b=Record('b','public','row 2','interchange')
        self.c=Record('c','private','row 3','restricted route')
        self.index=Index([self.a,self.b,self.c],[('a','b'),('a','c')])
    def test_bm25(self):
        self.assertEqual(self.index.search('route',{'public'}),[self.a])
    def test_expansion(self):
        self.assertEqual(self.index.search('route',{'public'},expand=True),[self.a,self.b])
    def test_scope(self):
        self.assertEqual(self.index.search('restricted',{'public'}),[])
    def test_k(self):
        self.assertEqual(self.index.search('route',{'public'},k=1,expand=True),[self.a])
    def test_duplicate(self):
        with self.assertRaises(ValueError): Index([self.a,self.a])
    def test_unknown_link(self):
        with self.assertRaises(ValueError): Index([self.a],[('a','z')])
    def test_gtfs(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'feed.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('trips.txt','route_id,trip_id\nR,T\nX,U\n')
                z.writestr('stop_times.txt','trip_id,stop_id\nT,A\nT,B\nU,C\nT,A\n')
            r=gtfs_route_stops(p,'R','fixture')
            self.assertEqual(r['stop_ids'],['A','B'])
            self.assertEqual(r['evidence'][0]['locator'],'trips.txt row 2; stop_times.txt row 2')
            self.assertEqual(gtfs_route_stops(p,'Z','fixture')['status'],'unavailable')
