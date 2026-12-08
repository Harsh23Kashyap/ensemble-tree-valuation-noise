# Gap: The Shapley Value of Classifiers in Ensemble Games (arXiv 2101.02153v2)

## Demonstrated

Section 5.4 and Figure 5 show that when 10 of 20 depth-4 trees have their predicted probabilities mixed with uniform noise at ratio r, the mean Troupe value of those trees in ensemble games falls below that of the clean trees, and the gap widens with r (Reddit gap 0.0011 at r = 0.0, 0.0251 at r = 0.5). Data: 1,000-graph subsets of Reddit and Twitch with WL count features, a 50/50 train and valuation split. Assumptions: binary labels, a quota gamma that the paper does not state, one corruption type, and standard errors whose repetition count is not stated.

## Reproducible here

The pipeline runs on a laptop CPU in under 1 second per 1,000-graph sample (0.18 s measured). On 2 development samples the ordering is reproduced and the gap is 5 to 9 times smaller than reported (BASELINE_FIDELITY.md). Twitch data is not downloaded; only the Reddit panel is in scope.

## Weakness

The paper shows that adversarial trees receive lower Troupe values but never compares Troupe as a detector of corrupted members against a plain per-member score computed from the same probabilities and labels, such as the Brier score. Uniform noise mixing raises a member's squared error directly, so a per-member Brier score could find the corrupted trees as well as or better than a game-theoretic value. Figure 5 reports means only, not how well the values separate the two groups of trees.

## Prior work

Within the paper, Section 5.2 compares Troupe with MLE, Monte Carlo and pruning baselines for ensemble building, not for adversarial detection, and Section 5.4 has no baseline at all. At quick depth no later work was searched, so whether a later paper ran this comparison is unknown.

## Outcomes

- Useful: a pre-registered difference in separation (AUROC over the 20 trees) between Troupe and the Brier score at a stated noise ratio, with a 95% interval that excludes zero, in either direction.
- Tie: the 95% interval of the AUROC difference lies inside plus or minus 0.05.
- Failure: the interval is wider than the tie band and includes zero (inconclusive), or the baseline ordering does not hold on the evaluation cohort.
