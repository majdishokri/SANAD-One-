"""Synthetic, public, authorized scenario; all values are illustrative."""
from dataclasses import asdict
from .core import Evidence, Edge, impact
from .agent import Tool
from .numerics import Option, optimize, fixed_point

def provenance(e: Evidence) -> dict:
    return {**asdict(e), 'sha256':e.digest}

def build_tools() -> dict[str, Tool]:
    schedule = Evidence('demo-transit','row:1','Route A serves stop B; stop B connects to stop C.')
    cost = Evidence('demo-cost','rows:1-3','Option A costs 7 units, benefit 8; B costs 10, benefit 11; C costs 12, benefit 20; budget 10.')
    math = Evidence('demo-math','row:1','Affine model x = 1/2*x + 3.')
    edges = (Edge('route-A','stop-B',schedule), Edge('stop-B','stop-C',schedule))
    def proof():
        record=impact('demo','route-A',edges,{'route-A','stop-B','stop-C'},{schedule.source_id})
        return {'status':'ok', 'impacts':[{'node':i.node,'path':[{'source':e.source,'target':e.target,
                 'evidence':provenance(e.evidence)} for e in i.path]} for i in record.impacts],
                'coverage':record.coverage,'warnings':record.warnings}
    def solve():
        return {**fixed_point('1/2','3'),'evidence':[provenance(math)]}
    def choose():
        return {**optimize((Option('A',7,8),Option('B',10,11),Option('C',12,20)),10),
                'evidence':[provenance(cost)]}
    def sources():
        return {'status':'ok','evidence':[provenance(e) for e in (schedule,cost,math)],
                'method':'authorized scenario sources, not semantic ranking'}
    return {
        'impact': Tool('Identify documented downstream transit dependencies for Route A.', proof),
        'fixed_point': Tool('Solve the provided affine fixed-point equation.', solve),
        'optimize': Tool('Choose the most beneficial feasible option within the given budget.', choose),
        'sources': Tool('Return the authorized synthetic source records.', sources)
    }
