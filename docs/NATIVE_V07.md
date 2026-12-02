# SANAD ONE v0.7 — native research qualification

The unified runner connects to explicitly trusted local Git checkouts. It does not bundle original HOK/MFR/RC3 source, credentials, or weights. It never actuates RF hardware. Original repositories remain unchanged.

## Run (operator's local environment)
Install each upstream project's documented dependencies in the environment from which this runner is invoked. For MFR, install the optional CVXPY/Clarabel reference dependencies as well. Check out the exact reviewed revision and retain a clean worktree. License approval is required; the approval flag is an operator declaration, not an automatic legal or security check.

```sh
python -m sanad_one.native_runner hok /path/to/HOK --revision EXACT_40_HEX_SHA --approve-trusted-local-engine
python -m sanad_one.native_runner mfr /path/to/MFR --revision EXACT_40_HEX_SHA --approve-trusted-local-engine
python -m sanad_one.native_runner rc3 /path/to/RC3 --revision EXACT_40_HEX_SHA --evidence /path/to/native_rf.npz --stream injected --approve-trusted-local-engine
```

The approval flag does not sandbox arbitrary checkout code. Use an isolated, nonprivileged, offline research environment without credentials. Never let a language model select a path, revision or executable. The HOK/MFR runner currently accepts only built-in qualification scenarios, not arbitrary user mathematical inputs or recovery plans.

## Numerical qualification gates
- HOK: 3 continuous-diameter contraction cases (kappa 0, 0.5, 0.9); analytic endpoints, independent scalar distance residual, transverse error and cycle budget. Maximum reported residual 1e-10.
- MFR: 6 native virtual complex RF scenarios (two seeds, three fault families); independent CVXPY/Clarabel objective comparison, recomputed objective and power constraints, disabled element power, residual and convergence. Maximum objective gap 1e-6, power violation 1e-6, residual 1e-7. Synthetic generator supplies oracle gain; this does not validate field calibration or actual RF correction.
- RC3: delegates to existing pinned bridge; validates native compatible 7-array trace output and frozen 0.50 decision threshold. RC3 alerts do not determine MFR gain or supply calibration evidence. No automatic coupling of detector to recovery.

## Local verification
14/14 new Python 3.13.5 unit tests passed (mocked subprocess and fixture-based output checks). Source blob hashes of both tested files match GitHub. Original HOK/MFR/RC3 native numerical inference has not been executed through this new runner. The existing upstream research reports are not new integrated test results. CVXPY and approved private checkouts are unavailable in the authoring environment. No end-to-end agent or deployment certification.

```sh
python -m unittest discover -s tests -p test_native_runner.py -v
```

The historical v0.2-v0.4 agent/urban/competition branches are not merged into main; this runner is on main alongside the real-data AirQo benchmarks and RC3 bridge.
