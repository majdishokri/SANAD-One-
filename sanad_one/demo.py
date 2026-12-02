import json
from dataclasses import asdict
from .core import Evidence, Edge, impact

def main():
    source = Evidence('synthetic-schedule', 'row:1', 'Route A serves Stop B')
    result = impact('demo-1', 'route-A', [Edge('route-A', 'stop-B', source)], {'route-A', 'stop-B'}, {'synthetic-schedule'})
    output = asdict(result)
    for item, hit in zip(output['impacts'], result.impacts):
        for edge, original in zip(item['path'], hit.path):
            edge['evidence']['sha256'] = original.evidence.digest
    print(json.dumps(output, indent=2))

if __name__ == '__main__':
    main()
