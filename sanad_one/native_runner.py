"""Local, explicitly approved research qualification; never controls hardware."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys

# These fixed scripts call upstream public interfaces, not model-generated code.
HOK = '''import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from hok.applications.cyclic_intervals import make_cyclic_interval_example
from hok.proximity.coupled_best_proximity import coupled_best_proximity_point
rows=[]
for k in (0.0,0.5,0.9):
    e=make_cyclic_interval_example(kappa=k)
    (p,q), info=coupled_best_proximity_point(e['F'],e['G'],e['A'],e['B'],e['space'],alpha=k,x0=e['x0'],x0_prime=e['x0_prime'],set_distance=2.0,tol=1e-10,max_iter=200)
    coords=[math.atanh(float(v[0])) for v in (p,q)]
    transverse=max(abs(float(x)) for v in (p,q) for x in v[1:])
    # Independent real-diameter metric and analytic endpoints.
    mapped=1+k*(-2-coords[0]-coords[1])/2
    residual=max(abs(abs(mapped-s)-2) for s in coords)
    rows.append(dict(kappa=k,cycles=int(info['iterations']),converged=bool(info['converged']),reported_residual=float(info['residual'][-1]),analytic_residual=residual,endpoint_error=max(abs(s+1) for s in coords),transverse_error=transverse))
print(json.dumps(rows,allow_nan=False))'''

MFR = '''import sys, json
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import numpy as np
from sanad_mfr import make_virtual_case, solve, solve_cvxpy_reference
rows=[]
for seed in (11,12):
    for scenario in ('single_drift','hard_outage','two_outages'):
        p,_,meta=make_virtual_case(n_antennas=8,n_users=3,scenario=scenario,seed=seed)
        s=solve(p,'fista',tol=1e-7,max_iter=3000)
        ref=solve_cvxpy_reference(p)
        def physical(w):
            if w.shape!=p.W0.shape or not np.isfinite(w).all(): raise ValueError('invalid weights')
            power=np.sum(np.abs(w)**2,axis=1)
            return float(max(0,np.max(power-p.constraints.max_power_per_antenna),power.sum()-p.constraints.total_power,np.max(np.where(p.constraints.disabled_mask,power,0))))
        def objective(w):
            # These exact fixture parameters have no leakage or uncertainty penalty.
            return float(0.5*np.linalg.norm((p.H*p.g[None,:])@w-p.Y)**2+0.5*p.anchor_penalty*np.linalg.norm(w-p.W0)**2)
        if p.leakage_penalty or np.any(p.risk_diagonal) or p.constraints.max_update_fro is not None or p.constraints.max_row_update is not None: raise ValueError('unexpected fixture constraints')
        obj,reference=objective(s.weights),objective(ref)
        rows.append(dict(seed=seed,scenario=scenario,objective=obj,reference_objective=reference,objective_gap=abs(obj-reference),objective_consistency=abs(obj-s.objective),power_violation=physical(s.weights),reference_power_violation=physical(ref),residual=float(s.fixed_point_residual),converged=s.status=='converged',oracle_gain=bool(meta['true_gain_passed_to_planner_directly_if_error_zero'])))
print(json.dumps(rows,allow_nan=False))'''


def finite_nonnegative(value):
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def verify(engine, rows):
    """Validate all expected cases, not just aggregate or upstream success flags."""
    if engine == 'hok':
        expected = [(k,) for k in (0.0, 0.5, 0.9)]
        key = ('kappa',)
        caps = dict(reported_residual=1e-10, analytic_residual=2e-10,
                    endpoint_error=2e-10, transverse_error=1e-12)
    elif engine == 'mfr':
        expected = [(seed, case) for seed in (11, 12) for case in ('single_drift', 'hard_outage', 'two_outages')]
        key = ('seed', 'scenario')
        caps = dict(objective_gap=1e-6, objective_consistency=1e-9, power_violation=1e-6,
                    reference_power_violation=2e-5, residual=1e-7)
    else:
        raise ValueError('unsupported verification engine')
    if not isinstance(rows, list) or len(rows) != len(expected):
        raise ValueError('missing or extra cases')
    if any(not isinstance(r, dict) for r in rows):
        raise ValueError('invalid case schema')
    actual = [tuple(r.get(k) for k in key) for r in rows]
    if actual != expected:
        raise ValueError('wrong case identity/order')
    checks = []
    for r in rows:
        ok = r.get('converged') is True and all(finite_nonnegative(r.get(k)) and r[k] <= v for k, v in caps.items())
        if engine == 'hok':
            ok = ok and type(r.get('cycles')) is int and 0 <= r['cycles'] <= 200
        else:
            ok = ok and r.get('oracle_gain') is True and all(finite_nonnegative(r.get(k)) for k in ('objective', 'reference_objective'))
            ok = ok and abs(abs(r['objective']-r['reference_objective'])-r['objective_gap']) <= 1e-12 if ok else False
        checks.append(bool(ok))
    return {'passed': sum(checks), 'total': len(expected), 'all_passed': all(checks), 'case_pass': checks, 'caps': caps}


def native(engine, checkout, revision, *, approved=False, timeout=300, evidence=None, stream=None):
    if approved is not True or not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('explicit approval and exact Git revision required')
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError('invalid timeout')
    if engine == 'rc3':
        if evidence is None or stream is None:
            raise ValueError('RC3 requires native RF evidence and stream')
        from .rc3_bridge import run_rc3
        return run_rc3(checkout, evidence, revision, stream, approved=True, timeout=timeout)
    if engine not in ('hok', 'mfr') or evidence is not None or stream is not None:
        raise ValueError('HOK and MFR support only built-in qualification fixtures')
    root = Path(checkout).resolve()
    if not root.is_dir(): raise ValueError('local checkout required')
    def call(args):
        return subprocess.run(args, cwd=root, check=True, capture_output=True, text=True, timeout=timeout).stdout
    def check_checkout():
        if Path(call(['git','rev-parse','--show-toplevel']).strip()).resolve() != root:
            raise ValueError('must specify checkout root')
        if call(['git','rev-parse','HEAD']).strip() != revision or call(['git','status','--porcelain','--untracked-files=all']).strip():
            raise ValueError('revision mismatch or dirty checkout')
    check_checkout()
    rows = json.loads(call([sys.executable, '-I', '-B', '-c', HOK if engine=='hok' else MFR]))
    check_checkout()
    checks = verify(engine, rows)
    return {'engine':engine,'revision':revision,'status':'qualification_passed' if checks['all_passed'] else 'qualification_failed',
            'checks':checks,'rows':rows,'scope':'analytic diameter fixtures' if engine=='hok' else 'synthetic RF, oracle gain, independent CVXPY reference',
            'review_status':'unreviewed','hardware_action':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('engine',choices=('hok','mfr','rc3'))
    p.add_argument('checkout')
    p.add_argument('--revision',required=True)
    p.add_argument('--evidence')
    p.add_argument('--stream',choices=('healthy','injected'))
    p.add_argument('--approve-trusted-local-engine',action='store_true')
    args=p.parse_args()
    result=native(args.engine,args.checkout,args.revision,approved=args.approve_trusted_local_engine,evidence=args.evidence,stream=args.stream)
    print(json.dumps(result,indent=2,allow_nan=False))
    if result['status']=='qualification_failed': raise SystemExit(1)

if __name__=='__main__': main()
