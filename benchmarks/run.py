"""Synthetic reference graph evaluation. No real-world claims."""
import json, random, time, platform
from sanad_one.core import Evidence, Edge, impact

def main():
    rng=random.Random(42); tp=fp=fn=0; timings=[]
    for case in range(30):
        nodes={str(i) for i in range(50)}
        pairs={(str(rng.randrange(50)),str(rng.randrange(50))) for _ in range(100)}
        evidence=Evidence('fixture','synthetic','generated graph')
        edges=[Edge(a,b,evidence) for a,b in sorted(pairs)]
        # Independent fixed-set transitive closure, not queue traversal.
        expected={'0'}
        while True:
            expanded=expected | {b for a,b in pairs if a in expected}
            if expanded==expected: break
            expected=expanded
        expected.remove('0')
        start=time.perf_counter()
        r=impact(str(case),'0',edges,nodes,{'fixture'},max_hops=50)
        timings.append((time.perf_counter()-start)*1000)
        actual={x.node for x in r.impacts}
        tp+=len(actual&expected); fp+=len(actual-expected); fn+=len(expected-actual)
    report={'scope':'synthetic reference implementation only','seed':42,'cases':30,'python':platform.python_version(),'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'p95_cpu_ms':sorted(timings)[28]}
    print(json.dumps(report,indent=2))
    if fp or fn: raise SystemExit(1)
if __name__=='__main__':main()
