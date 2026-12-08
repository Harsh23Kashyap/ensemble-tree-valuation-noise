# Findings

Paper: The Shapley Value of Classifiers in Ensemble Games (Rozemberczki and Sarkar, CIKM 2021, arXiv 2101.02153v2). Question: when 10 of 20 trees in a forest are corrupted by mixing their probabilities with uniform noise at ratio r, which per-tree score better separates corrupted from clean trees, the Troupe value or a plain Brier score on the same probabilities and labels?

## Primary result

D(r) is AUROC(negative Brier) minus AUROC(Troupe value), over the 20 trees of one forest, clean trees as the positive class. Cohort: 60 repetitions (seeds 1000 to 1059), each 1,000 Reddit graphs from the held-out evaluation pool, 500 to train and 500 to value. Label: actual local execution, with separately implemented local validation and a clean rerun.

- At r = 0.5, D = 0.137 (97.5% interval 0.099 to 0.175). D was positive in 53 of 60 repetitions. The Brier score separated corrupted trees better.
- At r = 0.1, D = -0.058 (97.5% interval -0.083 to -0.033). D was negative in 45 of 60 repetitions. The Troupe value separated corrupted trees better.

Both intervals exclude 0 and both meet the preregistered targets, so the crossover hypothesis holds on this cohort. The interval half-widths (0.038 and 0.025) are below the planned minimum detectable effect of 0.05.

## Control beside it

The control is the per-tree Brier score, negated so that higher means cleaner. It uses the same member probabilities and true labels as Troupe and needs no game. Mean AUROC over 60 repetitions:

| r | Troupe | negative Brier (control) | accuracy (secondary) |
|---|---|---|---|
| 0.0 | 0.508 | 0.508 | 0.514 |
| 0.1 | 0.549 | 0.491 | 0.534 |
| 0.2 | 0.596 | 0.525 | 0.580 |
| 0.5 | 0.723 | 0.861 | 0.759 |

At r = 0.0, with no corruption, D = 0.001 (interval -0.025 to 0.026), as expected. At r = 0.2, D = -0.071 (interval -0.098 to -0.044), so Troupe was still ahead.

Mechanism check (preregistered): the mean Brier increase of corrupted trees, divided by the spread of clean-tree Brier at r = 0, averaged 1.62 at r = 0.5 and -0.07 at r = 0.1. The protocol expected above 1 and below 1, and that is what we saw. So the Brier noise term outgrows the clean-tree quality spread only at the large ratio.

## Reproduction of Figure 5

The Figure 5 ordering (base trees above adversarial trees in mean Troupe value at r = 0.5) held in 59 of 60 repetitions: base 0.0516 versus adversarial 0.0484 on average. The magnitude differs. On 2 development samples the gap at r = 0.5 was 0.0029 and 0.0046, against the reported 0.0251, which is 5 to 9 times smaller. This is a difference in setup, not a test of the paper's number. Our pipeline uses networkx WL subgraph hash counts where the paper may have used another extractor, draws a feature set per tree, and sets gamma = 0.5, which the paper does not state.

## What failed

- The baseline size criterion failed on 2 of 2 development samples (gap outside 0.0125 to 0.0500). The ordering criteria passed on 2 of 2.
- The pip `shapley` 1.0.3 release did not install on Python 3.12 (it pins numpy below 1.21). The solver was reimplemented from the library source at commit 153c987 and tested against the library formula and exact enumeration (7 tests pass).

## Limits

- One dataset (Reddit), one corruption type (uniform noise mixing), one gamma (0.5), one forest size (20 trees, 10 corrupted).
- The 60 samples share about 1/8 of their graphs on average. The interval treats them as independent, so it may be slightly too narrow.
- The runner rounds z to 2.2414. Interval ends differ from an exact-z recomputation by at most 4.63e-08, which changes no conclusion.
- Per-tree values are not saved and the pool split generator is not named in the protocol. These are covered only by the clean rerun, which matched 4,832 values at 1e-9 with 0 differences.

## Unrun

- Twitch panel of Figure 5: twitch_egos.zip was not downloaded.
- Causes of the magnitude gap (feature extractor, per-tree feature draw, gamma) were not tested.
- Other gamma values, corruption types and datasets.
