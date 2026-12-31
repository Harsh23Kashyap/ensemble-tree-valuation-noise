# Troupe value versus Brier score for spotting corrupted trees

[Open the interactive study](https://harsh23kashyap.github.io/ensemble-tree-valuation-noise/)

This project reproduces one experiment from The Shapley Value of Classifiers in Ensemble Games (Rozemberczki and Sarkar, CIKM 2021, arXiv 2101.02153v2) and tests one follow-up question on the same setup.

## Question

When 10 of 20 trees in a random forest are corrupted by mixing their predicted probabilities with uniform noise at ratio r, which per-tree score separates corrupted from clean trees better: the Troupe value from the paper, or a plain Brier score on the same probabilities and labels?

## Finding

D(r) is AUROC(negative Brier) minus AUROC(Troupe value) over the 20 trees of one forest. Cohort: 60 repetitions (seeds 1000 to 1059), each 1,000 Reddit graphs, 500 to train and 500 to value.

- r = 0.5: D = 0.137 (97.5% interval 0.099 to 0.175), positive in 53 of 60 repetitions. The Brier score was better.
- r = 0.1: D = -0.058 (97.5% interval -0.083 to -0.033), negative in 45 of 60 repetitions. The Troupe value was better.
- Control at r = 0.0 (no corruption): D = 0.001 (interval -0.025 to 0.026).

Mean AUROC at r = 0.5 over 60 repetitions: Troupe 0.723, negative Brier 0.861, per-tree accuracy 0.759. Full table and the mechanism check are in FINDINGS.md; every number on the site is listed in CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced: the Figure 5 ordering on the Reddit panel (base trees above adversarial trees in mean Troupe value at r = 0.5), which held in 59 of 60 repetitions. The size of the gap was not reproduced: 0.0029 and 0.0046 on 2 development samples against the reported 0.0251. This is a difference in setup; its causes were not tested.
- Extended and measured: the Troupe versus Brier comparison above, preregistered in PROTOCOL.md and sealed in results/freeze.json before the run.
- Application: a static site in website/ that shows the verdict per noise ratio, the 60 values behind each verdict, a case viewer per repetition and an exportable case card.

## Run it

Requires uv and Python 3.12, and Karate Club at commit cb46a91 for the reddit10k graphs (see environment/README.md; the data path is set in src/troupe_pipeline.py and validate/validate_extension.py).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python validate/validate_extension.py
environment/.venv/bin/python -B scripts/rerun_clean.py
```

The runner refuses to overwrite results/extension/. The validator uses only the standard library and does not import the producer. The rerun writes to results/rerun-1/ and compares against the first run at 1e-9.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves website/dist/ on 127.0.0.1. SITE_BASE sets the base path (default `./`).

## Evidence labels

- actual local execution: the 60-repetition extension run and the 2 baseline development samples.
- separately implemented local validation: validate/validate_extension.py, passed, and it rejected 5 of 5 planted corruptions.
- clean rerun: matched 4,832 values at 1e-9 with 0 differences.
- locally QA checked: the site passed 40 of 40 QA checks.
- unrun: the Twitch panel of Figure 5, the causes of the magnitude gap, other gamma values, corruption types and datasets.

## Limits

- One dataset (Reddit), one corruption type, one gamma (0.5, not stated in the paper), one forest size (20 trees, 10 corrupted).
- The 60 samples share about 1/8 of their graphs on average; the intervals treat them as independent, so they may be slightly too narrow.
- The pip `shapley` 1.0.3 release did not install on Python 3.12, so the Troupe solver was rewritten from the library source (commit 153c987) and tested against the library formula and exact enumeration (7 tests pass).
- Per-tree values are not saved by the runner; they are covered only by the clean rerun.

## Licenses and credits

Our code is MIT (LICENSE). Data and third-party licenses are in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The method and Figure 5 are from the paper above; the shapley library and Karate Club are by Benedek Rozemberczki.

This study was done independently with AI assistance and is not affiliated with or endorsed by the paper's authors or the University of Edinburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
