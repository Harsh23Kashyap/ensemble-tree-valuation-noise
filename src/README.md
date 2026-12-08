# src

`troupe_pipeline.py`: the pipeline. Weisfeiler-Lehman subgraph hash counts (networkx), a 20-tree random forest (scikit-learn, depth 4), uniform-noise corruption of 10 trees, and the Troupe solver (`emc`, expected marginal contributions) rewritten from the shapley library (MIT, commit 153c987). This file is sealed in results/freeze.json; do not edit it. `DATA_DIR` points at the reddit10k folder of Karate Club commit cb46a91.
