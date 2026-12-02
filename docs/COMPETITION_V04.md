# v0.4 Competition data readiness

Status: BLOCKED ON OFFICIAL ASSETS. This is an intake audit, not a working submission or an official benchmark. No restricted competition data or answers are included.

Download through your registered Zindi account: https://zindi.world/competitions/GenAI-for-Good-Challenge/data

Keep the six files and the extracted sources directory outside the public repository. Required: Train.csv, Test.csv, SampleSubmission.md, StarterNotebook.ipynb, SourceManifest.csv, AllowedDatasets.csv. Obtain the individual source files if the source ZIP is unavailable. Do not share restricted test assets publicly.

Run `python -m sanad_one.competition /path/to/private/assets` to enumerate file hashes, CSV headers, row counts and starter notebook structure. After inspecting the actual official schemas, rerun with --id-column, --filename-column and --sha-column set to the verified column names. Manifest checking assumes source-relative paths and SHA-256 hex digests; adapt only after inspecting the actual manifest. The audit is intentionally not a submission format validator; the template has not been accessed. No notebook cells are executed. The 8 new tests use synthetic files only.

Competition constraints as described on the official rules page on 2 December 2026: one generative model <=3 billion parameters, <=15 calls and <=12000 generated tokens per question; publicly available open-source packages; no custom packages in the submitted notebook; no learning on Test materials. Separate permissively licensed contest code from private engines. Model and source licenses need review. Narrative funding application is also required. Deadline: 13 December 2026.

Rules: https://zindi.world/competitions/GenAI-for-Good-Challenge

Remaining gates: inspect actual starter and submission template, audit all assets, implement native readers for needed source types, run actual model on Train, build and measure reproducible compliant notebook, verify output and submit through registered account. Falcon inference not measured (no accessible GPU, no Transformers or model weights).
