# SANAD ONE v0.9 — AgentGuard tool routing

Integrates the original Codegeist AgentGuard finite feasibility coordinator from its private development branch via an approved local module. The adapter checks its exact SHA-256 before loading verified bytes. The original solver is not copied into this public repository. AgentGuard's Jira predicates, Forge user context, transition preflight and native Jira validator are domain-specific and are not represented as urban-data verifiers.

The SANAD ONE v0.8 workflow is the execution backend. A trusted operator supplies permitted cities and a pass budget. Typed goals cannot choose executable paths or override policy. Each goal receives a verified single-pass or bounded-retry route through the native finite solver; unchecked routes are explicitly denied. The adapter validates selected route identity and cost, rejects insufficient reserved passes before running any task, and releases a batch only if every final structured result passes the v0.8 evidence verifier. A pass is an abstract maximum workflow attempt, not a model token, actual tool-call count, or monetary cost. The policy does not imply a distributed reservation, independent user authentication, or external transaction authority.

## Run locally

Node.js 22+; obtain authorized local Codegeist source at the audited development revision. The original module's Git blob SHA-1 is `8c1bbe56690f4f40620c6f69c82f396d55ef19d2`. Use only a reviewed copy, in an isolated research environment. The approval flag is an operator declaration; it is not a license or sandbox.

```sh
export SANAD_AGENTGUARD_SOLVER=/path/to/Codegeist/src/agentguard/feasibility-solver.js
export SANAD_AIRQO_CSV="/path/to/Train (1).csv"
node --test tests/agentguard_adapter.test.cjs
node --test tests/agentguard_real_subset.test.cjs
node sanad_one/agentguard_cli.cjs "$SANAD_AGENTGUARD_SOLVER" "$SANAD_AIRQO_CSV" examples/agentguard_goals.json examples/urban_allowed_cities.json examples/agentguard_policy.json --approve-private-engine
```

## Actual local evidence
11 adapter tests and 6 integration tests passed with original solver and exact workflow Git blob identities checked. Integration used 32 actual AirQo observations, eight per city in source-file order for December 2023, transferred as source tuples; local full-CSV download was blocked. The published full-file reproducer and CLI entrypoint have not been run here. Source metadata is not an independently calculated whole-file hash. See [results](../benchmarks/agentguard_router_results.json).

Remaining gates: run full AirQo dataset through the adapter with the original source file, connect and benchmark live LLM planning against equal-budget baselines, and qualify the remaining domain-native engines separately. No Jira mutation, production authorization, deployment, or official competition score.
