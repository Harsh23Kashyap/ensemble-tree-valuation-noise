# Paper selection: Rik Sarkar, University of Edinburgh

Checked 2026-12-06. Quick depth: two candidates shortlisted, the first one was gated, it passed, so the second was not gated. No paper was named or offered by the professor.

## Candidate 1: The Shapley Value of Classifiers in Ensemble Games

- Venue and year: CIKM 2021 (Proceedings of the 30th ACM International Conference on Information and Knowledge Management, pages 1558 to 1567, per the repository citation). arXiv 2101.02153v2.
- Authors: Benedek Rozemberczki (The University of Edinburgh) and Rik Sarkar (The University of Edinburgh), last author of 2. Affiliations are in the author block of the arXiv source (main.tex).
- Open access: https://arxiv.org/abs/2101.02153 (PDF and LaTeX source downloaded).
- Code: https://github.com/benedekrozemberczki/shapley at commit 153c987a3d46c961b45bbfb6a68454946b91e1d6, MIT License (LICENSE file read). Pip package `shapley`; depends on numpy, scipy, six, numba. The Troupe inner solver is `ExpectedMarginalContributions` (88 lines). The repository holds the solvers only, not the experiment scripts, so the experiment pipeline must be written fresh from the paper's description.
- Data: the paper uses 1,000-graph subsets of Reddit, Twitch and GitHub graph classification sets from Karate Club (Table 3: Reddit 521 positive / 479 negative). Public sources: Karate Club `reddit10k` (https://github.com/benedekrozemberczki/karateclub, commit cb46a91df8dcbeb2570debcf6a9d0c518107a2de, GPL-3.0 repository; 2.3 MB), and SNAP `twitch_egos.zip` and `github_stargazers.zip` (both returned HTTP 200; no license stated on SNAP). The exact 1,000-graph subsets are not published, so we resample balanced subsets of the same size.
- Feasibility gate:
  - Authorship: pass (verified in the paper source).
  - Access: pass (arXiv PDF and source).
  - Artifact: pass (MIT, pip, pure numpy and scipy).
  - Data: pass with a stated difference (public parents, our own 1,000-graph samples).
  - Compute fit: pass. The primary experiment (Section 5.4, Figure 5) trains a 20-tree random forest of depth 4 on Weisfeiler-Lehman count features from 500 graphs and runs Troupe on 500 graphs for 51 noise ratios. Estimated under 5 minutes per run on a laptop CPU, so the run plus its clean rerun fits in 30 minutes. No GPU, no compiled toolchain, no wall-clock timing claim.
  - Scale: pass. The paper's own scale (1,000 graphs, 20 trees) is already laptop scale.
- Substance scores: scientific value 20/30 (model valuation and adversarial detection in ensembles, a clean, checkable claim), centrality 20/25 (Shapley explanation is one of his listed lines of work; he is one of 2 authors), headroom 15/20 (the adversarial result is shown for one corruption type, uniform noise mixing, on 2 of 3 datasets; other corruption types and a plain accuracy baseline are untested), scale invariance 14/15, application and fit 8/10. Total 77/100.

## Candidate 2: Approximating Metric Magnitude of Point Sets

- arXiv 2409.04411v1 (2024). Authors on arXiv: Rayna Andreeva, James Ward, Primoz Skraba, Jie Gao, Rik Sarkar. Affiliations and code license not checked, because Candidate 1 passed the gate first. Not gated and not scored.

## Chosen paper

Chosen paper: The Shapley Value of Classifiers in Ensemble Games (Rozemberczki and Sarkar, CIKM 2021, arXiv 2101.02153v2).

Why it won: it was the first candidate to pass every gate item. Its primary experiment (Figure 5: adversarial models get lower Troupe Shapley values as the noise ratio rises) uses pip code under the MIT license, public graph data, and a 20-tree forest that runs in minutes on a CPU.

Primary result to reproduce: Figure 5, Reddit panel. Mean Shapley value in ensemble games of the 10 base trees rises from 0.0506 at noise ratio 0.0 to 0.0626 at 0.5, and of the 10 adversarial trees falls from 0.0494 to 0.0375 (values read from the plot coordinates in the arXiv source, figures/adversarial.tex).
