# Feasibility

Checked 2026-12-06 on this laptop (Apple silicon, macOS, CPU only).

## Tools

- uv 0.11.31 (Homebrew). Python 3.12.13 in environment/.venv.
- Pinned in environment/pyproject.toml and locked in environment/uv.lock: numpy 1.26.4, scipy 1.13.1, scikit-learn 1.5.2, networkx 3.3, pytest 8.3.3.
- Install commands used: `cd environment && uv lock && uv sync`.
- Not installed: the pip package `shapley` 1.0.3. uv refused it because it requires numpy below 1.21, which conflicts with Python 3.12. The solver is reimplemented in src/troupe_pipeline.py (`emc`) and checked against a loop copy of the library formula (MIT, commit 153c987) and an exact enumeration in tests/test_troupe.py.

## Inputs

| Input | Path | sha256 |
|---|---|---|
| reddit10k graphs | cache/repos/karateclub/dataset/graph_level/reddit10k/graphs.json (Karate Club commit cb46a91) | 7639a22cdbbee2b45c1009eac3ef855be6c0a68d2bd3ece6ac8e13a48ff1f112 |
| reddit10k labels | cache/repos/karateclub/dataset/graph_level/reddit10k/target.csv | 97bbd30f7daf30ceb8a42a953c2de1ffe95c17c74bf40df985c8059db6a77fe2 |

SNAP Twitch and GitHub archives were not downloaded; they are out of scope for this package.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 1.13 s.
- One 1,000-graph sample (features, 20 trees, Troupe at 8 noise ratios) took 0.18 s; the 2-sample baseline with receipt took 1.68 s. The 60-sample evaluation run is estimated at under 1 minute.
