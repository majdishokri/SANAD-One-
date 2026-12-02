"""Read-only bridge to an operator-approved local RC3 checkout; no engine code bundled."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys


def validate_output(data):
    if not isinstance(data, dict) or set(data) != {'alerts', 'probabilities', 'threshold'}:
        raise ValueError('unexpected RC3 output schema')
    alerts, probs = data['alerts'], data['probabilities']
    if type(data['threshold']) not in (int, float) or data['threshold'] != 0.5:
        raise ValueError('frozen threshold mismatch')
    if not isinstance(alerts, list) or not isinstance(probs, list) or len(alerts) != 7 or len(probs) != 7:
        raise ValueError('expected seven arrays')
    if any(type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1 for v in probs):
        raise ValueError('invalid RC3 probability')
    if any(type(a) is not bool or a != (p >= 0.5) for a, p in zip(alerts, probs)):
        raise ValueError('inconsistent alerts')
    return data


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def run_rc3(checkout, evidence, revision, stream, *, approved=False, timeout=120):
    if approved is not True:
        raise ValueError('explicit trusted-checkout and license approval required')
    if not re.fullmatch(r'[0-9a-f]{40}', revision) or stream not in ('healthy', 'injected'):
        raise ValueError('exact revision and supported stream required')
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError('invalid timeout')
    checkout, evidence = Path(checkout).resolve(), Path(evidence).resolve()
    if not checkout.is_dir() or not evidence.is_file() or evidence.suffix.lower() != '.npz':
        raise ValueError('local checkout and RF evidence NPZ required')

    def command(args):
        return subprocess.run(args, cwd=checkout, check=True, capture_output=True,
                              text=True, timeout=timeout).stdout

    if command(['git', 'rev-parse', 'HEAD']).strip() != revision:
        raise ValueError('checkout revision mismatch')
    if command(['git', 'status', '--porcelain', '--untracked-files=all']).strip():
        raise ValueError('checkout must be clean')
    before = digest(evidence)
    command([sys.executable, '-B', 'verify_freeze.py'])
    raw = command([sys.executable, '-B', 'rc3.py', str(evidence), '--stream', stream])
    if digest(evidence) != before:
        raise ValueError('input changed during inference')
    result = validate_output(json.loads(raw))
    return {'status': 'research_only', 'engine': 'original-frozen-rc3', 'revision': revision,
            'evidence_sha256': before, 'stream': stream, 'result': result,
            'scope': 'native compatible RF trace only; not air quality or field certification',
            'review_status': 'unreviewed'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('checkout')
    p.add_argument('evidence')
    p.add_argument('--revision', required=True)
    p.add_argument('--stream', choices=('healthy', 'injected'), required=True)
    p.add_argument('--approve-trusted-local-engine', action='store_true')
    a = p.parse_args()
    print(json.dumps(run_rc3(a.checkout, a.evidence, a.revision, a.stream,
                             approved=a.approve_trusted_local_engine), indent=2))


if __name__ == '__main__':
    main()
