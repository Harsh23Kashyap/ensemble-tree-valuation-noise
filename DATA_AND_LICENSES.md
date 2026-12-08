# Data and licenses

| Item | Source | Version | License | How it is used |
|---|---|---|---|---|
| reddit10k graphs and labels | https://github.com/benedekrozemberczki/karateclub, dataset/graph_level/reddit10k | commit cb46a91df8dcbeb2570debcf6a9d0c518107a2de; graphs.json sha256 7639a22cdbbee2b45c1009eac3ef855be6c0a68d2bd3ece6ac8e13a48ff1f112, target.csv sha256 97bbd30f7daf30ceb8a42a953c2de1ffe95c17c74bf40df985c8059db6a77fe2 | GPL-3.0 (repository license) | input data; read from a local clone, not redistributed |
| Troupe solver | https://github.com/benedekrozemberczki/shapley | commit 153c987 | MIT | rewritten in src/troupe_pipeline.py; the library is not bundled |
| Paper | https://arxiv.org/abs/2101.02153v2 | arXiv v2 | arXiv non-exclusive distribution license | method and Figure 5 values; the PDF is not redistributed |
| Python packages | PyPI, pinned in environment/uv.lock | numpy 1.26.4, scipy 1.13.1, scikit-learn 1.5.2, networkx 3.3, pytest 8.3.3 | BSD-3-Clause (numpy, scipy, scikit-learn, networkx), MIT (pytest) | installed by uv, not bundled |
| Site build tools | npm, pinned in website/package-lock.json | Vite 7, TypeScript 5 | MIT | development dependencies, not bundled in dist/ as source |
| Our code and results | this repository | | MIT (LICENSE) | |

Derived results in results/ hold per-repetition AUROC values and summaries computed from the reddit10k data; they contain no graph contents. SNAP Twitch and GitHub archives were not downloaded.
