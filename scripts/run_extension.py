"""Sealed evaluation run (PROTOCOL.md). Checks the seal, refuses to overwrite, writes JSONL progress."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import troupe_pipeline as tp  # noqa: E402
from prt import integrity  # noqa: E402

SEEDS = list(range(1000, 1060))
R_PRIMARY = (0.1, 0.5)
R_SECONDARY = (0.0, 0.2)
Z = 2.2414  # two-sided 97.5% (Bonferroni over 2 primary ratios)
OUT = os.path.join(PKG, "results", "extension")


def mechanism(P, yv, U, r):
    """Mean Brier increase of adversarial trees from r=0 to r, over the SD of base-tree Brier at r=0."""
    b0 = tp.brier(P, yv)
    br = tp.brier(tp.corrupt(P, r, U), yv)
    adv = slice(tp.N_TREES - tp.N_ADV, tp.N_TREES)
    spread = b0[: tp.N_TREES - tp.N_ADV].std(ddof=1)
    return float((br[adv] - b0[adv]).mean() / spread) if spread > 0 else float("nan")


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(OUT, exist_ok=False)
    progress = os.path.join(OUT, "progress.jsonl")
    _, evalpool = tp.pools()
    rows = []
    t0 = time.time()
    for s in SEEDS:
        X, P, yv, U = tp.prepare(tp.sample_ids(evalpool, s), s)
        for r in R_PRIMARY + R_SECONDARY:
            row = {"seed": s, **tp.scores_at(P, yv, U, r), "mechanism_ratio": mechanism(P, yv, U, r)}
            rows.append(row)
            integrity.append_progress(progress, row)
    with integrity.open_new(os.path.join(OUT, "rows.json"), "x") as f:
        json.dump(rows, f, indent=1)
    summary = {}
    for r in R_PRIMARY + R_SECONDARY:
        d = np.array([x["auroc_neg_brier"] - x["auroc_troupe"] for x in rows if x["r"] == r])
        se = d.std(ddof=1) / np.sqrt(len(d))
        summary[str(r)] = {"n": int(len(d)), "D_mean": float(d.mean()), "D_se": float(se),
                           "ci97_5": [float(d.mean() - Z * se), float(d.mean() + Z * se)],
                           "n_pos": int((d > 0).sum()), "n_neg": int((d < 0).sum()),
                           "mechanism_ratio_mean": float(np.nanmean([x["mechanism_ratio"] for x in rows if x["r"] == r]))}
    with integrity.open_new(os.path.join(OUT, "summary.json"), "x") as f:
        json.dump({"seconds": round(time.time() - t0, 2), "summary": summary}, f, indent=1)
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json"), "x") as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": ["results/extension/rows.json", "results/extension/summary.json",
                                                            "results/extension/progress.jsonl"]}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
