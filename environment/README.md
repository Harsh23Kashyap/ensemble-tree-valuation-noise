# Environment

Fresh machine setup:

1. Install uv (any 0.11 release) and Python 3.12.
2. `cd environment && uv sync --frozen` installs the exact versions in uv.lock into environment/.venv.
3. Fetch Karate Club at commit cb46a91df8dcbeb2570debcf6a9d0c518107a2de and point `DATA_DIR` in src/troupe_pipeline.py at its dataset/graph_level/reddit10k folder. Check the sha256 values in FEASIBILITY.md.
4. `environment/.venv/bin/python -m pytest -q tests` from the package root.

No GPU, no credentials, no network access during runs.
