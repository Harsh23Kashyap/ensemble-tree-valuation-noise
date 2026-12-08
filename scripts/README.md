# scripts

- `baseline_dev.py`: Figure 5 baseline on development seeds 0 and 1.
- `power_dev.py`: power check on development seeds 2 to 31, used to size the cohort at 60.
- `run_extension.py` (sealed): the preregistered extension, eval seeds 1000 to 1059, 4 noise ratios. Writes results/extension/ and refuses to overwrite it.
- `receipt_extension.py`: wraps the sealed runner and keeps a gzip receipt in results/receipts/.
- `rerun_clean.py`: checks the seal, reruns the sealed runner into results/rerun-1/ and compares every value at 1e-9.
