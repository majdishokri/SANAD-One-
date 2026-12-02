# SANAD ONE — v0.1.0 foundation

Evidence-grounded decision intelligence. A public research starter for a modular agent combining retrieval, evidence graphs, mathematical reasoning, detection, prediction and constrained optimization.

## Run
Python 3.10+; no external dependencies for the foundation.

```sh
python -m unittest discover -s tests -v
python -m benchmarks.run
python -m sanad_one.demo
```

The foundation implements documented graph traversal, evidence hashes, access scoping, bounded coverage and an explicit registry of unintegrated tools. This is a clean reference implementation, **not** the original ChangeProof code. It does not yet perform natural-language reasoning, optimization or predictions. Subsequent adapters must pin source versions and pass independent tests before activation. The baseline benchmark is synthetic, not a municipal accuracy claim.

## First release gates
- Proof: independent reference traversal; 99% precision / 95% recall on fully accessible fixtures; never label inferred edges documented.
- Mind: BM25/BGE vs UAE model on matched held-out data; license clearance before use.
- Math/Optimize: analytical fixtures and independent solver; 100% hard constraint feasibility on test set.
- Sense/Predict: temporal holdout with classical baseline, false alarms and decision cost; shadow-only.
- Trust: no observed unauthorized disclosures, explicit incomplete coverage, fail closed.
- Integrated agent: same generator and budgets across ablations; cite source locations and independently check calculations.

No proprietary engine code or model weights are included. Public visibility does not itself establish an open-source license. Competition rights and model licenses remain subject to review. Historical engine metrics are domain-specific, not product performance.

## v0.2 development branch
A bounded tool agent and optional Falcon adapter are available in this branch. See [agent instructions](docs/AGENT_V02.md). Live model results are not yet measured. The mock benchmark is not an LLM accuracy test.

## v0.3 urban milestone
See [Urban integration](docs/URBAN_V03.md) for native GTFS lookup, BM25 + documented graph retrieval, reproducibility, model and engine gates. No official challenge data or live-model results yet.

## v0.4 competition intake
See [data readiness](docs/COMPETITION_V04.md). Local source manifest and file audit implemented; official assets and actual scoring remain unavailable.
