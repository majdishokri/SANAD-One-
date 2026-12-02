# v0.3 — Urban intelligence integration milestone

## Implemented
- BM25 over authorized source records (IDs, source IDs, locators, text).
- Optional single-hop expansion using explicitly supplied links; no inferred links, and both endpoints must be authorized before inclusion.
- GTFS ZIP route-stop lookup with original trips.txt and stop_times.txt row locators; no date filtering, transfer routing or passenger demand claims.
- Paired retrieval diagnostic over three intentionally constructed fixtures. These are not actual city datasets, not unseen generalization and not standard generative RAG.
- Original SANAD engine integration protocol below. No private engine code is distributed.

## Reproduction
```sh
python -m unittest discover -s tests -v
python -m benchmarks.retrieval_eval
```

Falcon: use the existing v0.2 pinned model runner, after model-license and competition review. Live inference could not be executed in the authoring environment (no model weights, Transformers installation, or accessible GPU).
UAE embedding: MBZUAI Omni-Embed-Mini-0.9B is a candidate only; model license and remote-code review are gates. Run separately with its supported Transformers version, never load arbitrary remote code from a mutable branch. Compare against BM25 and original BGE on matched approved held-out sources; record model revision, license, versions, NDCG/recall and latency. No embedding execution claimed.

## Original engine contract
Load each original engine locally in an explicitly configured trusted environment, never from an LLM-generated shell command. Each adapter must declare exact Git commit, input schema and units, supported domain, license clearance, test report and provenance. Outputs must include result, feasibility/residual or calibrated confidence where applicable, source locators and limitations. No automatic action.

| Engine | Required adapter validation |
|---|---|
| HOK | Explicit geometry and theorem assumptions, analytic fixed-point/proximity examples |
| MFR | Supported RF inputs and independent CVXPY objective and feasibility checks |
| RC3 | Frozen qualified preprocessing and held-out RF simulation; not generic urban anomaly detection |
| ANT | Kotlin/JVM interface and independent time-ordered network traces |
| ChangeProof | Explicit documented links and permission-aware traversal; no inferred fact claims |
| v27.5 | Tenant isolation and authorization regression tests |

RC3 has no explicit software license; MFR and ANT have proprietary/private boundaries. License review before incorporation or distribution. Adapter protocol is not a running integration.

## Zindi input and output
Official data: https://zindi.world/competitions/GenAI-for-Good-Challenge/data
Download Train.csv, Test.csv, SampleSubmission.md, SourceManifest.csv, AllowedDatasets.csv, StarterNotebook.ipynb and source materials through your registered account. Keep files local/private; do not commit test data or derived answers. Validate actual headers and template before writing submission. All Test IDs must appear once, with answer and Evidence block. No hard-coded Test answers or learned adaptation on Test sources.

The official assessment requires native readers for additional source families, including IFC, LAZ and WorldCover; these are not implemented here. Reproduce starter baseline, then use identical model and budget for paired retrieval and end-to-end tests. One generative model <=3B parameters, <=15 calls and <=12000 generated tokens per question, with shared preprocessing accounted for.

Official clarifications: https://zindi.world/competitions/GenAI-for-Good-Challenge/discussions/35998
Falcon model: https://huggingface.co/tiiuae/Falcon-H1-1.5B-Deep-Instruct
Omni-Embed model: https://huggingface.co/MBZUAI/Omni-Embed-Mini-0.9B

## Release gates
Actual challenge assets, live Falcon, UAE embeddings, original-engine adapters, complete submission runner, GENIE.AI integration, independent real data benchmarks and deployment remain outstanding. Do not represent this branch as a competition-ready product.

## One-call QA entry point
After approving model licensing and pinning the exact Falcon commit, install requirements-falcon.txt and run:
```sh
python -m sanad_one.urban_qa --records examples/urban_records.json --question "Which stops does Route A serve?" --source synthetic-transit --falcon-revision YOUR_EXACT_MODEL_COMMIT --expand
```
Output cites original record locators and refuses references outside retrieved authorized records. This checks citation membership only; it does not prove semantic entailment or prevent all prompt injection. One model call at most per invocation, with generated tokens logged. The QA entry point has five mocked unit tests; no real model inference has been performed.
