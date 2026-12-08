"""Independent validator for the sealed extension run.

Uses only the standard library and the raw outputs (results/extension/rows.json, progress.jsonl,
summary.json, the gzip receipt), PROTOCOL.md and results/freeze.json. It does not import the producer.
Writes results/extension-validation.json in exclusive mode.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "../../cache/repos/karateclub/dataset/graph_level/reddit10k"
OUT = os.path.join(PKG, "results", "extension-validation.json")

# From PROTOCOL.md: 60 repetitions, seeds 1000 to 1059; primary r = 0.1, 0.5; secondary 0.0, 0.2.
SEEDS = list(range(1000, 1060))
RATIOS = [0.1, 0.5, 0.0, 0.2]
N_TREES, N_ADV, N_VALUED = 20, 10, 500
Z = statistics.NormalDist().inv_cdf(1 - 0.025 / 2)  # two-sided 97.5% interval
# Dataset hashes from FEASIBILITY.md.
DATA_SHA = {"graphs.json": "7639a22cdbbee2b45c1009eac3ef855be6c0a68d2bd3ece6ac8e13a48ff1f112",
            "target.csv": "97bbd30f7daf30ceb8a42a953c2de1ffe95c17c74bf40df985c8059db6a77fe2"}
TOL = 1e-12


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load():
    ext = os.path.join(PKG, "results", "extension")
    with open(os.path.join(ext, "rows.json")) as f:
        rows = json.load(f)
    with open(os.path.join(ext, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(ext, "summary.json")) as f:
        summary = json.load(f)["summary"]
    with gzip.open(os.path.join(PKG, "results", "receipts", "extension-run.json.gz")) as f:
        receipt = json.load(f)
    return rows, progress, summary, receipt


def recompute(rows):
    """D(r) = AUROC(neg Brier) - AUROC(Troupe) per repetition; mean, SE (ddof 1), 97.5% interval, sign counts."""
    out = {}
    for r in RATIOS:
        sel = [x for x in rows if x["r"] == r]
        d = [x["auroc_neg_brier"] - x["auroc_troupe"] for x in sel]
        n = len(d)
        mean = sum(d) / n
        se = statistics.stdev(d) / math.sqrt(n)
        mech = [x["mechanism_ratio"] for x in sel if not math.isnan(x["mechanism_ratio"])]
        out[str(r)] = {"n": n, "D_mean": mean, "D_se": se, "ci97_5": [mean - Z * se, mean + Z * se],
                       "n_pos": sum(v > 0 for v in d), "n_neg": sum(v < 0 for v in d),
                       "mechanism_ratio_mean": sum(mech) / len(mech),
                       "n_nonzero": sum(v != 0 for v in d),
                       "fig5_order_fail": sum(x["base_mean"] <= x["adv_mean"] for x in sel)}
    return out


def close(a, b):
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


def check(rows, progress, summary, receipt_summary):
    """Return a list of {name, ok, detail}. Pure function of the inputs so corruptions can be fed through it."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("rows.json equals progress.jsonl line by line", rows == progress, f"{len(rows)} rows, {len(progress)} progress lines")
    expected = [(s, r) for s in SEEDS for r in RATIOS]
    got = [(x["seed"], x["r"]) for x in rows]
    add("membership: 240 rows, seeds 1000 to 1059, each ratio once", sorted(got) == sorted(expected),
        f"{len(set(got))} distinct (seed, r) of {len(expected)}")
    add("order: seed-major, ratios 0.1, 0.5, 0.0, 0.2", got == expected)
    bad_auc = [i for i, x in enumerate(rows) for k in ("auroc_troupe", "auroc_neg_brier", "auroc_accuracy")
               if not (0 <= x[k] <= 1) or abs(x[k] * 200 - round(x[k] * 200)) > 1e-9]
    add("AUROC in [0, 1] on the 1/200 grid of 10 x 10 tree pairs with half-credit ties", not bad_auc, f"{len(bad_auc)} bad values")
    bad_n = [i for i, x in enumerate(rows) if x["n_valued"] != N_VALUED or not (0 <= x["n_correct"] <= N_VALUED)]
    add("n_valued = 500 and 0 <= n_correct <= 500", not bad_n, f"{len(bad_n)} bad rows")
    bad_sum = [i for i, x in enumerate(rows) if abs(N_ADV * x["adv_mean"] + (N_TREES - N_ADV) * x["base_mean"] - 1) > 1e-9]
    add("identity: normalised Troupe values over 20 trees sum to 1 (10 base + 10 adv means)", not bad_sum, f"{len(bad_sum)} rows off")
    bad_m0 = [i for i, x in enumerate(rows) if x["r"] == 0.0 and x["mechanism_ratio"] != 0.0]
    add("identity: mechanism ratio is 0 at r = 0", not bad_m0, f"{len(bad_m0)} rows off")
    if sorted(got) != sorted(expected):
        add("recomputed summary matches summary.json", False, "skipped: membership wrong")
        return checks, None
    rec = recompute(rows)
    diffs, ci_gap = [], []
    for r, v in rec.items():
        s = summary.get(r, {})
        for k in ("n", "n_pos", "n_neg"):
            if s.get(k) != v[k]:
                diffs.append(f"{r}.{k}: {s.get(k)} vs {v[k]}")
        for k in ("D_mean", "D_se", "mechanism_ratio_mean"):
            if k not in s or not close(s[k], v[k]):
                diffs.append(f"{r}.{k}: {s.get(k)} vs {v[k]}")
        # The runner rounds z to 4 decimals (2.2414); allow that rounding, 5e-5 x SE, on each interval end.
        for j in (0, 1):
            got_ci = s.get("ci97_5", [math.nan, math.nan])[j]
            if not abs(got_ci - v["ci97_5"][j]) <= 5e-5 * v["D_se"] + 1e-12:
                diffs.append(f"{r}.ci97_5[{j}]: {got_ci} vs {v['ci97_5'][j]}")
            ci_gap.append(abs(got_ci - v["ci97_5"][j]))
    add("recomputed summary matches summary.json (counts exact, means and SE 1e-12 relative, interval ends within z rounding)",
        not diffs, "; ".join(diffs[:6]) or f"largest interval-end difference {max(ci_gap):.2e} from z = 2.2414 versus {Z:.8f}")
    add("receipt stdout equals summary.json", receipt_summary == summary)
    add("discordant floor: at least 10 of 60 nonzero D at each ratio", all(v["n_nonzero"] >= 10 for v in rec.values()),
        ", ".join(f"r={r}: {v['n_nonzero']}/60" for r, v in rec.items()))
    add("Figure 5 ordering fails in at most 30 of 60 at r = 0.5", rec["0.5"]["fig5_order_fail"] <= 30,
        f"{rec['0.5']['fig5_order_fail']} of 60 fail")
    return checks, rec


def corruptions(rows, summary, receipt_summary):
    """Each corruption is applied to rows and progress together, so only the recomputation can catch it."""
    tests = []

    def run(name, mutate):
        r2 = copy.deepcopy(rows)
        mutate(r2)
        cks, _ = check(r2, copy.deepcopy(r2), summary, receipt_summary)
        tests.append({"name": name, "rejected": not all(c["ok"] for c in cks),
                      "failed_checks": [c["name"] for c in cks if not c["ok"]]})

    def reorder(r):
        r[0], r[4] = r[4], r[0]

    def score_change(r):
        r[1]["auroc_troupe"] = round(r[1]["auroc_troupe"] - 0.005, 3)

    def membership(r):
        for x in r[-4:]:
            x["seed"] = 1060

    def label_flip(r):
        r[5]["auroc_troupe"], r[5]["auroc_neg_brier"] = r[5]["auroc_neg_brier"], r[5]["auroc_troupe"]

    def ratio_flip(r):
        r[0]["r"], r[1]["r"] = r[1]["r"], r[0]["r"]

    run("reorder: swap the first two seeds' r = 0.1 rows", reorder)
    run("score change: one Troupe AUROC lowered by 0.005", score_change)
    run("membership change: seed 1059 replaced by 1060", membership)
    run("label flip: Troupe and Brier AUROC swapped in one row", label_flip)
    run("label flip: r labels 0.1 and 0.5 swapped in one repetition", ratio_flip)
    return tests


def main():
    rows, progress, summary, receipt = load()
    receipt_summary = json.loads(receipt["stdout"])
    checks, rec = check(rows, progress, summary, receipt_summary)
    for name, want in DATA_SHA.items():
        got = sha(os.path.join(DATA, name))
        checks.append({"name": f"dataset hash {name} matches FEASIBILITY.md", "ok": got == want, "detail": got})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        sealed = json.load(f)["files"]
    changed = [p for p, h in sealed.items() if sha(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files unchanged (freeze.json)", "ok": not changed, "detail": ", ".join(changed)})
    rin = {os.path.relpath(p, PKG): h for p, h in receipt["input_sha256"].items()}
    bad = [p for p, h in rin.items() if sealed.get(p) != h]
    checks.append({"name": "receipt input hashes equal sealed hashes", "ok": not bad and bool(rin), "detail": ", ".join(bad)})
    checks.append({"name": "receipt exit code 0", "ok": receipt["returncode"] == 0})
    if rec:
        checks.append({"name": "primary target: 97.5% interval above 0 at r = 0.5 and below 0 at r = 0.1",
                       "ok": rec["0.5"]["ci97_5"][0] > 0 and rec["0.1"]["ci97_5"][1] < 0,
                       "detail": f"r=0.5 {rec['0.5']['ci97_5']}, r=0.1 {rec['0.1']['ci97_5']}"})
    tests = corruptions(rows, summary, receipt_summary)
    inputs = {p: sha(os.path.join(PKG, p)) for p in ("results/extension/rows.json", "results/extension/progress.jsonl",
                                                    "results/extension/summary.json", "results/receipts/extension-run.json.gz",
                                                    "results/freeze.json", "PROTOCOL.md")}
    record = {"validator": "validate/validate_extension.py", "inputs": inputs,
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": {r: {k: rec[r][k] for k in ("D_mean", "ci97_5", "n_pos", "n_neg")}
                                                  for r in ("0.5", "0.1")} if rec else None,
                             "all_ratios": rec, "z": Z},
              "not_checked": ["per-tree values (not saved by the runner); AUROCs are checked for range, grid and the D recomputation only",
                              "the pool split and sampling (the permutation generator is not stated in PROTOCOL.md); covered by the clean rerun"]}
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)}/{len(tests)}"}, indent=1))
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
