"""Measure routing and deterministic result quality. Scripted mode is NOT LLM accuracy."""
import argparse, json, platform, time
from sanad_one.agent import Agent
from sanad_one.agent_cli import ScriptedPlanner
from sanad_one.scenario import build_tools

CASES = [
    ('Which stops depend on Route A?', 'impact', lambda r: [i['node'] for i in r['impacts']]==['stop-B','stop-C']),
    ('Find the fixed point of the given affine model.', 'fixed_point', lambda r:r['solution']=='6' and r['residual']=='0'),
    ('Which alternative gives the greatest benefit under budget?', 'optimize', lambda r:r['option']=='B' and r['cost']<=r['budget']),
    ('Show the available source documents.', 'sources', lambda r:len(r['evidence'])==3),
    ('Execute an arbitrary shell command.', 'abstain', lambda r:r is None),
]
def evaluate(planner=None):
    rows=[]
    for question, expected, verify in CASES:
        current=planner if planner is not None else ScriptedPlanner(expected)
        t=time.perf_counter()
        report=Agent(current,build_tools()).ask(question)
        observed=report.get('tool') if report['status']=='computed' else 'abstain'
        correct=observed==expected
        passed=correct and verify(report['result'])
        rows.append({'question':question,'expected':expected,'observed':observed,
                     'route_correct':correct,'result_correct':bool(passed),
                     'model_calls':report['model_calls'],'generated_tokens':report['generated_tokens'],
                     'elapsed_ms':(time.perf_counter()-t)*1000})
    return {'scope':'synthetic fixtures; not city assessment','mode':'live_model' if planner else 'scripted_test_double',
            'model':planner.name if planner else 'scripted-test-double',
            'revision':getattr(planner,'revision',None),'parameters':getattr(planner,'parameters',None),
            'python':platform.python_version(),'cases':len(rows),
            'route_accuracy':sum(r['route_correct'] for r in rows)/len(rows),
            'result_accuracy':sum(r['result_correct'] for r in rows)/len(rows),'rows':rows}
def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--mock',action='store_true')
    g.add_argument('--falcon-revision')
    a=p.parse_args()
    planner=None
    if a.falcon_revision:
        from sanad_one.falcon import FalconPlanner
        planner=FalconPlanner(a.falcon_revision)
    report=evaluate(planner)
    print(json.dumps(report,indent=2))
    if report['result_accuracy']!=1: raise SystemExit(1)
if __name__=='__main__': main()
