"""Local source retrieval, explicit graph expansion and native GTFS stop lookup."""
from collections import Counter
from dataclasses import dataclass
import csv
import io
import math
import re
import zipfile

@dataclass(frozen=True)
class Record:
    id: str
    source: str
    locator: str
    text: str

def tokens(text):
    return re.findall(r'\w+', text.casefold())

class Index:
    def __init__(self, records, links=()):
        records = tuple(records)
        self.records = {r.id:r for r in records}
        if len(self.records)!=len(records) or any(not all((r.id,r.source,r.locator,r.text)) for r in records):
            raise ValueError('invalid or duplicate record')
        self.links = tuple(links)
        if any(a not in self.records or b not in self.records for a,b in self.links):
            raise ValueError('unknown link endpoint')

    def search(self, query, allowed_sources, k=5, expand=False):
        if not 1<=k<=50: raise ValueError('invalid k')
        docs = {i:r for i,r in self.records.items() if r.source in allowed_sources}
        counts = {i:Counter(tokens(r.text)) for i,r in docs.items()}
        avg = sum(sum(c.values()) for c in counts.values())/max(1,len(counts)) or 1
        score = {}
        for i,c in counts.items():
            score[i] = sum(math.log(1+(len(docs)-sum(t in x for x in counts.values())+.5)/(sum(t in x for x in counts.values())+.5))*c[t]*2.2/(c[t]+1.2*(.25+.75*sum(c.values())/avg)) for t in set(tokens(query)) if c[t])
        ranked = sorted((i for i in score if score[i]>0),key=lambda i:(-score[i],i))
        selected = ranked[:k]
        if expand and ranked:
            neighbors = sorted({b for a,b in self.links if a==ranked[0] and b in docs and b!=ranked[0]})
            selected = list(dict.fromkeys([ranked[0]]+neighbors+ranked))[:k]
        return [docs[i] for i in selected]

def gtfs_route_stops(path, route_id, source_id):
    """All stops associated with route trips, NOT service-date routing or journey planning."""
    with zipfile.ZipFile(path) as z:
        def rows(name, required):
            with z.open(name) as raw:
                reader = csv.DictReader(io.TextIOWrapper(raw,encoding='utf-8-sig',newline=''))
                if not set(required)<=set(reader.fieldnames or []): raise ValueError('missing GTFS fields')
                return list(enumerate(reader,2))
        trips = [(n,r) for n,r in rows('trips.txt',('route_id','trip_id')) if r['route_id']==route_id]
        if not trips: return {'status':'unavailable','reason':'no matching trips in feed'}
        lookup = {r['trip_id']:n for n,r in trips}
        stops = {}
        for n,r in rows('stop_times.txt',('trip_id','stop_id')):
            if r['trip_id'] in lookup:
                stops.setdefault(r['stop_id'],(lookup[r['trip_id']],n))
        if not stops: return {'status':'unavailable','reason':'no matching stop times'}
        return {'status':'ok','route_id':route_id,'stop_ids':sorted(stops), 'scope':'all feed trips, not date-filtered', 'evidence':[{'source':source_id,'locator':f'trips.txt row {a}; stop_times.txt row {b}','stop_id':s} for s,(a,b) in sorted(stops.items())]}
