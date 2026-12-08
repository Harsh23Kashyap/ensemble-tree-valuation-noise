# Baseline fidelity: Troupe values of base and adversarial trees (Figure 5, Reddit)

Sections Reported, Ours and Tolerance were written on 2026-12-06 before any baseline run. Verdict was added after the run.

## Reported

Figure 5, Section 5.4 of arXiv 2101.02153v2, Reddit panel (values from the plot coordinates in figures/adversarial.tex). Mean Shapley value in ensemble games over the 10 base trees and the 10 adversarial trees of a 20-tree forest:

| noise ratio r | base | adversarial | gap (base minus adversarial) |
|---|---|---|---|
| 0.0 | 0.0506 | 0.0494 | 0.0011 |
| 0.1 | 0.0554 | 0.0447 | 0.0107 |
| 0.2 | 0.0609 | 0.0391 | 0.0218 |
| 0.5 | 0.0626 | 0.0375 | 0.0251 |

Setting in the paper: 1,000 Reddit graphs, WL count features kept if present in at least 5 graphs, 20 trees of depth 4 each on 20 random features, trained on 50% and valued on the other 50%, 10 of 20 trees corrupted as (1 - r) p + r u with u uniform on (0, 1). The authors release no experiment scripts, outputs or logs, so this is a smallest-run check on a development slice, not a released-output replay.

## Ours

- Data: Karate Club reddit10k (10,000 graphs, sha256 of graphs.json 7639a22c...f112). A seeded shuffle (seed 2101) splits the ids into a development pool (first 2,000) and an evaluation pool (other 8,000). The baseline uses only the development pool: 2 samples of 1,000 graphs (seeds 0 and 1). The paper's 1,000-graph subset is not published.
- Features: networkx `weisfeiler_lehman_subgraph_hashes` with 2 iterations and degree as the initial label, counted per graph, kept if present in at least 5 graphs. The paper used Karate Club's Graph2Vec extractor; our hashes differ in form but play the same role.
- Model: 20 sklearn decision trees, depth 4, each on a bootstrap sample and a fixed random set of 20 features. The paper says "random forest"; whether features were drawn per tree or per split is our reading of "each on a random subset of 20 features".
- Corruption: u is drawn once per (tree, point) and reused across r, so the curve over r is not confounded by fresh noise draws. The paper does not say which it did.
- Troupe: gamma = 0.5 (not stated in the paper). The inner solver is our vectorised reimplementation of Fatima's expected marginal contributions as coded in the shapley library at commit 153c987 (`ExpectedMarginalContributions._approximate`, MIT), including the per-point normalisation to sum 1. The pip release pins numpy below 1.21, which does not install on Python 3.12, so we did not install it; tests/test_troupe.py checks our solver against a loop copy of the library formula and against exact enumeration on small games.
- Value per tree: mean of its normalised Shapley value over correctly classified valuation points (Eq. 1).

## Tolerance

Stated before running. For each of the 2 development samples:

1. Ordering: at r = 0.2 and r = 0.5, base mean exceeds adversarial mean.
2. Size: the gap at r = 0.5 lies in [0.0125, 0.0500], within a factor of 2 of the reported 0.0251.
3. No gap without noise: the absolute gap at r = 0.0 is below 0.005.
4. Monotone trend: the gap at r = 0.5 exceeds the gap at r = 0.1.

All four on both samples counts as within tolerance. Ordering met but size outside the band counts as "ordering reproduced, magnitude differs" and the extension may proceed with that stated. Ordering failed on either sample stops the extension.

## Verdict

Run 2026-12-06 on development samples seed 0 and seed 1 (results/baseline/dev-seed0.json, dev-seed1.json; receipt results/baseline-receipt.json.gz; label: actual local execution). 500 valued graphs per sample; the forest classified 341 to 360 of 500 correctly across r.

| r | seed 0 base / adversarial / gap | seed 1 base / adversarial / gap | reported gap |
|---|---|---|---|
| 0.0 | 0.0496 / 0.0504 / -0.0008 | 0.0512 / 0.0488 / 0.0025 | 0.0011 |
| 0.1 | 0.0501 / 0.0499 / 0.0002 | 0.0515 / 0.0485 / 0.0030 | 0.0107 |
| 0.2 | 0.0505 / 0.0495 / 0.0010 | 0.0517 / 0.0483 / 0.0034 | 0.0218 |
| 0.5 | 0.0515 / 0.0485 / 0.0029 | 0.0523 / 0.0477 / 0.0046 | 0.0251 |

Criteria: 1 (ordering at r = 0.2 and 0.5) met on 2 of 2 samples; 2 (gap at r = 0.5 in [0.0125, 0.0500]) failed on 2 of 2 (0.0029 and 0.0046); 3 (absolute gap at r = 0 below 0.005) met on 2 of 2; 4 (gap at 0.5 above gap at 0.1) met on 2 of 2.

Verdict: ordering reproduced, magnitude differs. Our gap at r = 0.5 is 5 to 9 times smaller than the reported 0.0251. In the discriminating-power check on 30 more development samples the gap at r = 0.5 was positive in 29 of 30 (mean 0.0025, SD 0.0017), so the direction is stable. Candidate causes, not tested at quick depth: a different feature extractor (Graph2Vec versus networkx hashes), our per-tree feature draw, gamma, and the unstated forest accuracy in the paper. The extension proceeds with this difference stated; it compares detectors on our pipeline and makes no claim about the paper's magnitude.
