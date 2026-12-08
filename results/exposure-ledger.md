# Exposure ledger

Which data each look used, before the seal. The evaluation pool (8,000 reddit10k ids after the seed-2101 shuffle, sample seeds 1000 to 1059) has not been read by any run.

| Date | Run | Pool | Sample seeds | What was looked at |
|---|---|---|---|---|
| 2026-12-06 | smoke test of the pipeline | development | 99 (first 200 ids) | shapes, one score row at r = 0.5 |
| 2026-12-06 | scripts/baseline_dev.py | development | 0, 1 | baseline table in BASELINE_FIDELITY.md; detector AUROCs at 8 noise ratios |
| 2026-12-06 | scripts/power_dev.py | development | 2 to 31 | spread of the AUROC difference at r = 0.1 and 0.5 (results/power/dev-power.json); used to choose the endpoint and cohort size |
