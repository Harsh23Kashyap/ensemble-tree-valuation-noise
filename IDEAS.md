# Ideas

## Candidates

1. Troupe versus per-tree Brier score as detectors of corrupted trees, at a low and a high noise ratio (chosen).
2. Other corruption types: label-flipping trees or trees that output a constant 0.5, to test whether the Troupe value drop depends on the noise being uniform.
3. Sensitivity of Figure 5 to the unstated quota gamma (0.3, 0.5, 0.7).
4. Dual-game (misclassified point) values as a detector, which Figure 5 does not plot.
5. The Twitch panel of Figure 5 on SNAP twitch_egos.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself: its Section 5.2 compares Troupe with MLE, Monte Carlo and pruning baselines for forward ensemble building, but no section compares it with a per-member accuracy or calibration score for adversarial detection.

## Chosen hypothesis

Mechanism: Troupe normalises each point's values to sum 1 and counts only correctly classified points, so a corrupted tree loses value only through its weight relative to the others near the quota. The Brier score counts every point and its noise term grows with r squared. At small r the Brier change is small next to the quality spread between trees, while at large r it dominates. Prediction, read from 30 development samples before the seal: at r = 0.5 the Brier score separates corrupted from clean trees better than Troupe (development AUROC difference, Brier minus Troupe, mean 0.215, SD 0.123, positive in 28 of 30), and at r = 0.1 Troupe separates better (mean -0.100, SD 0.095, negative in 23 of 30). Outcomes that can be told apart: a crossover (D positive at 0.5, negative at 0.1), Brier dominance (D positive at both), Troupe dominance (D negative at both), or ties at one or both ratios. A mechanism check records whether the corrupted trees' Brier increase exceeds the clean trees' Brier spread at r = 0.5 and falls short of it at r = 0.1.
