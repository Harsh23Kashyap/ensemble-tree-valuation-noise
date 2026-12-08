# Protocol: Troupe versus Brier score as detectors of corrupted trees

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal` (results/freeze.json). The evaluation pool has not been read (results/exposure-ledger.md). The baseline reproduced the Figure 5 ordering with a 5 to 9 times smaller gap (BASELINE_FIDELITY.md).

## Question

When 10 of 20 trees in a forest are corrupted by uniform noise mixing at ratio r, does the per-tree Troupe value in ensemble games separate corrupted from clean trees better or worse than the per-tree Brier score computed from the same probabilities and labels, at r = 0.1 and at r = 0.5?

## Hypothesis

Crossover. With D(r) = AUROC(negative Brier) minus AUROC(Troupe value), each AUROC computed over the 20 trees with clean trees as the positive class: D(0.5) > 0 and D(0.1) < 0. Mechanism: Troupe counts only correctly classified points and normalises values per point, so it responds to the relative weight shift near the quota; the Brier noise term grows with r squared and dominates the clean-tree quality spread only at large r.

## Data

Karate Club reddit10k, 10,000 graphs, sha256 in FEASIBILITY.md. A seed-2101 permutation of ids 0 to 9999 gives a development pool (first 2,000) and an evaluation pool (other 8,000).

## Evaluation cohort

Rule fixed now: 60 repetitions, sample seeds 1000 to 1059. Each repetition draws 1,000 graphs without replacement from the evaluation pool, trains on 500 and values on the other 500. Samples overlap by about 1/8 of their graphs on average (1,000 of 8,000). The development pool (seeds 0 to 31 and 99) was used before the seal and is excluded.

## Methods

src/troupe_pipeline.py: networkx WL subgraph hashes (2 iterations, degree start label), counts kept if present in at least 5 graphs; 20 depth-4 decision trees, each on a bootstrap of the training half and a fixed random set of 20 features; trees 11 to 20 corrupted as (1 - r) p + r u with u drawn once per (tree, point); Troupe with gamma = 0.5 and the Fatima expected marginal contributions solver; per-tree value = mean normalised value over correctly classified valuation points. Runner: scripts/run_extension.py, which checks the seal, refuses to overwrite results/extension/, and writes JSONL progress.

## Control

Per-tree Brier score on the same 500 valuation points and the same corrupted probabilities, negated so higher means cleaner. It uses exactly the information Troupe uses (member probabilities and true labels) and needs no game. Per-tree 0.5-threshold accuracy is reported as a secondary detector.

## Primary endpoint

Mean of D(r) over the 60 repetitions at r = 0.5 and at r = 0.1, each with a two-sided 97.5% interval (Bonferroni over the 2 ratios). Target: interval above 0 at r = 0.5 and below 0 at r = 0.1.

## Analysis plan

- Independent unit: the repetition (one 1,000-graph sample and its forest). The 20 trees within a repetition are not independent units; they are pooled into one AUROC.
- Clustering: overlapping graphs across repetitions induce mild positive correlation; the interval treats repetitions as independent and this is stated as a limitation.
- Minimum detectable effect: |D| = 0.05 at power 0.8 with the 97.5% interval. Development SD of D was 0.123 at r = 0.5 and 0.095 at r = 0.1 (30 samples), giving n = 58 and n = 35; 60 clears both. At n = 60 the expected interval half-width is 0.036 at r = 0.5 and 0.027 at r = 0.1, inside the tie margin.
- Discordant floor: at each ratio at least 10 of 60 repetitions must have D nonzero, or the ratio is reported as degenerate.
- Equivalence margin for a tie: the whole 97.5% interval inside plus or minus 0.05.
- Method: mean and normal-approximation interval; sign counts reported alongside.
- Seeds: split 2101; sample, training and noise seeds derive from the repetition seed (s, and s + 10^6 for u).
- Inconclusive: an interval that crosses 0 and is not inside the tie margin.
- Mechanism check: per repetition, the mean Brier increase of corrupted trees from r = 0 to r, divided by the SD of clean-tree Brier at r = 0. Expected mean above 1 at r = 0.5 and below 1 at r = 0.1. If the crossover holds but the mechanism check does not order this way, the mechanism is reported as unsupported.

## Secondary measures

D at r = 0.0 (expected near 0) and r = 0.2; Troupe base and adversarial mean values (the Figure 5 quantities); AUROC of per-tree accuracy; number of correctly classified valuation points.

## Costs

Under 1 minute of laptop CPU for 60 repetitions at 4 ratios (0.18 s per sample measured on the development pool). No GPU, no network.

## Rerun tolerance

The pipeline is deterministic given the seeds. A clean rerun must reproduce every value in results/extension/summary.json to within 1e-9.

## Failure handling

A crash keeps results/extension/ and progress.jsonl as they are; a fix goes in AMENDMENT-1.md and a new run directory. If the Figure 5 ordering (base mean above adversarial mean at r = 0.5) fails in more than 30 of 60 repetitions, the primary result is reported as uninterpretable.

## Validation scope

Validated: the solver against the library formula and exact enumeration on a 10-player game, the corruption step, AUROC, the pool split, and the runner's seal and overwrite refusals (tests/test_troupe.py, 7 tests). Not validated: the gap magnitude against the paper, other datasets, other corruption types, other gamma values.

## Unrun

- The sealed evaluation run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The clean rerun and the Twitch panel (twitch_egos.zip not downloaded).
