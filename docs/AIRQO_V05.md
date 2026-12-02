# SANAD ONE v0.5 — AirQo empirical baseline

## Reproduce
Node.js 18+; no third-party packages. Obtain Train (1).csv from the [public mirror](https://github.com/Murasajo/Airqo-African-AirQuality-Challenge) or the original [Zindi dataset](https://zindi.world/competitions/airqo-african-air-quality-prediction-challenge/data). The official [terms](https://zindi.world/competitions/airqo-african-air-quality-prediction-challenge) permit data reuse under MIT. Preserve attribution and license notices. Do not assume independent verification of the mirror against the official download.

```sh
node benchmarks/airqo.cjs "/path/to/Train (1).csv"
```

Expected mirror Git blob SHA-1: `9365f5dc418d0c7ac68be496f4312380d275c08a`. The CLI computes the local blob SHA-1 and SHA-256. The recorded execution used contiguous connector ranges with consistent blob metadata (8072 lines including header), not an independent byte-level hash.

## Frozen evaluation
All 8071 labeled rows were parsed; no invalid labels excluded. First 80% of distinct dates train; remaining dates held out (2023-11-04 to 2024-02-26). 6244 training rows, 1827 holdout rows. Training-only feature standardization and missing-value handling. No tuning on the holdout; fixed ridge penalty 10. Model uses contemporaneous satellite measurements, location and hour. This is retrospective estimation, not future forecasting. Same-date records stay in a single split.

| Model | RMSE | MAE |
|---|---:|---:|
| Global mean | 38.09 | 19.93 |
| City mean | 35.93 | 18.28 |
| Ridge satellite | 32.46 | 17.88 |

Ridge reduces RMSE by 9.66% against the city-mean baseline. However, Nairobi RMSE worsens from 9.18 to 12.70. Bujumbura occurs only in holdout, so city mean uses the global fallback there. Performance varies across cities; pooled improvements are not deployment evidence. The model is a conventional benchmark, not ANT, RC3 or a novel SANAD mathematical algorithm.

## Deployment gates
- Compare to strong tree-based regressors and validate with fixed spatial and temporal folds.
- Report city-level uncertainty and worst-group errors; investigate Nairobi degradation.
- Record source hashes, pinned code revision, split manifest, units and missingness; retain a separate untouched test set before selecting models.
- Run in shadow mode with ground-based sensor validation, data freshness checks and abstention for unsupported locations. No health warnings or public decisions from this prototype alone.
- Original SANAD Predict/ANT adapter, real field validation, and agent integration are still pending. The official Zindi leaderboard is not measured.

[Executable benchmark](../benchmarks/airqo.cjs) | [Results with per-city metrics](../benchmarks/airqo_real_results.json)
