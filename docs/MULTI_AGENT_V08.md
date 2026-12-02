# SANAD ONE v0.8 — cooperative urban decision workflow

## Scope
Five deterministic software roles cooperate on bounded structured goals: orchestrator, knowledge, reasoning, optimization, verification. This is a rule-based agentic workflow, not five autonomous LLMs. The original SANAD engines and Falcon/MBZUAI models are not invoked here. The goal is to qualify a concrete product behavior before adding a language-model planner.

Supported tasks: monthly observed PM2.5 sample summaries, comparisons of sample means, and illustrative equal-cost allocation of city-level audit slots to maximize the number of observed records covered. This is not a health risk ranking, actual audit cost model, policy recommendation, forecast, or a city-wide exposure estimate. The optimization uses a new discrete reference procedure, not original MFR. Source authorization is a local operator-supplied allowlist, not production authentication.

## Execute
Node.js 18+; obtain the AirQo training CSV using the source and licensing instructions in [AIRQO_V05.md](AIRQO_V05.md). Do not commit the dataset.

```sh
node sanad_one/multi_agent.cjs "/path/to/Train (1).csv"
node sanad_one/urban_agent_cli.cjs "/path/to/Train (1).csv" examples/urban_audit_goal.json examples/urban_allowed_cities.json
```

The CLI wrapper has not been independently executed in the authoring environment. The shared workflow and benchmark were actually executed in a JavaScript runtime on all 8071 source rows fetched in contiguous ranges; consistent Git blob metadata, not an independent byte hash. The standalone CLI computes the byte-level Git hash.

## Measured comparison
Both variants share the same planner, data access, analytical and optimization routines. The unverified baseline returns the first candidate; the verified workflow independently recomputes aggregates and evidence membership, exhaustively checks the allocation objective, and allows one retry before abstaining. This isolates verification/retry behavior, not the superiority of multiple LLMs over one. The diagnostic verifier is also the benchmark oracle, so the exercise is not independent external certification.

- Clean tasks: 28/28 correct in both variants, including seven appropriate abstentions.
- Twelve deliberate fault cases (six transient, six persistent): unverified baseline emitted twelve incorrect computed reports. Verified workflow repaired six transient corruptions and withheld six persistently corrupted results. Zero observed incorrect releases in these twelve cases; do not generalize to all adversarial failures.
- All computed results include source identity and exact row IDs/locators. Missing data is not imputed as a measured value. Extra output fields, inconsistent costs, suboptimal allocations, and tampered evidence are rejected in tested cases.

## Next product gate
Add a pinned, licensed Falcon planner and evaluate structured goal selection on a locked natural-language question set. Compare equal-budget single-LLM and multi-role pipelines with independently authored answer keys, latency, token use, correctness, coverage and unsupported-output rates. Integrate native HOK/MFR/RC3/ANT only for their documented domains and measure their actual execution. The earlier v0.2-v0.4 draft branches remain unmerged. No production deployment or official competition score is claimed.
