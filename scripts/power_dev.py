"""Discriminating-power check on the development pool: spread of the paired AUROC difference across samples."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import troupe_pipeline as tp  # noqa: E402


def main():
    dev, _ = tp.pools()
    seeds = list(range(2, 32))
    rows = []
    for s in seeds:
        X, P, yv, U = tp.prepare(tp.sample_ids(dev, s), s)
        for r in (0.1, 0.5):
            rows.append({"seed": s, **tp.scores_at(P, yv, U, r)})
    summary = {}
    for r in (0.1, 0.5):
        d = np.array([x["auroc_neg_brier"] - x["auroc_troupe"] for x in rows if x["r"] == r])
        g = np.array([x["base_mean"] - x["adv_mean"] for x in rows if x["r"] == r])
        summary[str(r)] = {"n": len(d), "diff_mean": float(d.mean()), "diff_sd": float(d.std(ddof=1)),
                           "n_diff_positive": int((d > 0).sum()), "n_diff_negative": int((d < 0).sum()),
                           "gap_mean": float(g.mean()), "gap_sd": float(g.std(ddof=1)), "n_gap_positive": int((g > 0).sum())}
    with open(os.path.join(PKG, "results", "power", "dev-power.json"), "x") as f:
        json.dump({"pool": "development", "seeds": seeds, "summary": summary, "rows": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
