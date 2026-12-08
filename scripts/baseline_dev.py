"""Development-slice baseline for Figure 5 (Reddit). Writes one JSON per sample; refuses to overwrite."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import troupe_pipeline as tp  # noqa: E402

R_GRID = [0.0, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.5]


def main(seeds):
    dev, _ = tp.pools()
    out_dir = os.path.join(PKG, "results", "baseline")
    os.makedirs(out_dir, exist_ok=True)
    for s in seeds:
        path = os.path.join(out_dir, f"dev-seed{s}.json")
        with open(path, "x") as f:
            t0 = time.time()
            X, P, yv, U = tp.prepare(tp.sample_ids(dev, s), s)
            rows = [tp.scores_at(P, yv, U, r) for r in R_GRID]
            json.dump({"pool": "development", "seed": s, "n_features": int(X.shape[1]),
                       "seconds": round(time.time() - t0, 2), "rows": rows}, f, indent=1)
        print(path)


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [0, 1])
