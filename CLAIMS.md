# Claims

Every sentence and number intended for the site or the email. Machine copy: claims.json.

## C1

At a noise ratio of 0.5, the Brier score separated the 10 corrupted trees from the 10 clean trees better than the Troupe value: the AUROC difference was 0.137 (97.5% interval 0.099 to 0.175), positive in 53 of 60 repetitions.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/0.5/D_mean, results/extension/summary.json#/summary/0.5/ci97_5, results/extension/summary.json#/summary/0.5/n_pos, results/extension-validation.json#/passed

## C2

At a noise ratio of 0.1, the Troupe value separated corrupted trees better: the AUROC difference was -0.058 (97.5% interval -0.083 to -0.033), negative in 45 of 60 repetitions.

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/0.1/D_mean, results/extension/summary.json#/summary/0.1/ci97_5, results/extension/summary.json#/summary/0.1/n_neg

## C3

Mean AUROC at a noise ratio of 0.5 was 0.723 for the Troupe value, 0.861 for the negative Brier score and 0.759 for per-tree accuracy, over 60 repetitions.

- Label: actual local execution
- Evidence: results/extension/rows.json

## C4

With no corruption the AUROC difference was 0.001 (97.5% interval -0.025 to 0.026); at a noise ratio of 0.2 it was -0.071 (97.5% interval -0.098 to -0.044).

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/0.0/D_mean, results/extension/summary.json#/summary/0.0/ci97_5, results/extension/summary.json#/summary/0.2/D_mean, results/extension/summary.json#/summary/0.2/ci97_5

## C5

The preregistered mechanism check averaged 1.62 at a noise ratio of 0.5 and -0.07 at 0.1, ordered as the protocol expected (above 1 and below 1).

- Label: actual local execution
- Evidence: results/extension/summary.json#/summary/0.5/mechanism_ratio_mean, results/extension/summary.json#/summary/0.1/mechanism_ratio_mean

## C6

The Figure 5 ordering, base trees above corrupted trees in mean Troupe value at a noise ratio of 0.5, held in 59 of 60 repetitions (0.0516 versus 0.0484 on average).

- Label: actual local execution
- Evidence: results/extension/rows.json, results/extension-validation.json#/checks

## C7

The gap in mean Troupe value at a noise ratio of 0.5 was 0.0029 and 0.0046 on 2 development samples, 5 to 9 times smaller than the reported 0.0251; this is a difference in setup (feature extractor, per-tree feature draw, gamma 0.5 not stated in the paper), and its causes were not tested.

- Label: actual local execution
- Evidence: results/baseline/dev-seed0.json, results/baseline/dev-seed1.json, BASELINE_FIDELITY.md

## C8

A clean rerun reproduced 4,832 values to within 1e-9 with 0 differences, and an independent validator recomputed every summary value and rejected 5 of 5 planted corruptions.

- Label: clean rerun
- Evidence: results/rerun.json, results/extension-validation.json

## C9

Each repetition drew 1,000 Reddit graphs from a held-out pool of 8,000, trained 20 depth-4 trees on 500 and valued them on the other 500, with 10 trees corrupted.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json

## C10

The Twitch panel of Figure 5 and the causes of the magnitude gap are unrun.

- Label: unrun
- Evidence: PROTOCOL.md

