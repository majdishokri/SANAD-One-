# SANAD ONE v0.2 — bounded tool agent

The public reference branch demonstrates a single model call selecting one authorized tool; deterministic computation returns structured results. It deliberately does not claim to reproduce the private HOK/MFR/ChangeProof algorithms. The source data are synthetic. A model decision is not a certified recommendation.

## Reproduce (Python 3.10+)
```sh
python -m unittest discover -s tests -v
python -m benchmarks.run
python -m benchmarks.agent_eval --mock
python -m sanad_one.agent_cli "Which alternative fits the budget?" --mock-tool optimize
```

The scripted benchmark tests the routing interface and numerical results, not Falcon intelligence. A live run requires hardware and the exact 40-character model revision from https://huggingface.co/tiiuae/Falcon-H1-1.5B-Deep-Instruct. Review the Falcon-LLM license and the contest rules first.

```sh
python -m pip install -r requirements-falcon.txt
python -m benchmarks.agent_eval --falcon-revision YOUR_EXACT_MODEL_COMMIT
```

The runner records actual generated tokens, calls, parameter count, revision and per-case outcomes; it exits nonzero if any case fails. The model chooses only an allowlisted tool, never executable code or mathematical inputs. Invalid output abstains. The reference tools have fixed scenarios and are not arbitrary-question solvers.

## Integration gates
- Mind: evaluate BM25/BGE and licensed UAE candidate on identical held-out data; no embedding model integrated yet.
- Proof: compare reference traversal against independent graph closure; production data access not certified.
- Math: compare exact affine example with analytic solution; HOK adapter awaits release review and applicable theorem assumptions.
- Optimize: finite single-option reference with exact integer budget; MFR adapter awaits release review and independent domain-specific CVXPY validation.
- Sense/Predict: RC3/ANT remain unintegrated; require temporal holdouts and classical baselines.
- Trust: the reference permits only caller-supplied allowlisted tools; no production authentication, audit store or UI.
- Official city datasets, GENIE.AI integration, official scoring and production deployment are NOT completed.

The Falcon adapter is an opt-in research candidate. Neither model license nor challenge eligibility is established merely by adding the adapter. Pin exact runtime versions, dataset hashes, and code commit for publishable live experiments. Never publish private weights, credentials, proprietary algorithms or restricted data.
