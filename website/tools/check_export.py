"""Check a case card exported from the site against the bundled data.json. Exit 0 when it matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <case-card.json> [data.json]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
CASE_KEYS = ("auroc_troupe", "auroc_neg_brier", "auroc_accuracy", "base_mean", "adv_mean", "mechanism_ratio")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    card = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if card.get("schema") != 1:
        problems.append("schema is not 1")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    if card.get("rows_sha256") != data["rows_sha256"]:
        problems.append("rows_sha256 does not match")
    claim_ids = {c["id"] for c in data["claims"]}
    if not card.get("claim_ids") or not set(card["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or unknown")
    case = card.get("case", {})
    row = next((r for r in data["rows"] if r["seed"] == case.get("seed") and r["r"] == case.get("r")), None)
    if row is None:
        problems.append("no repetition with this seed and noise ratio")
    else:
        for k in CASE_KEYS:
            if case.get(k) != row[k]:
                problems.append(f"case {k} differs from the bundled row")
        if abs(case.get("D", 0) - (row["auroc_neg_brier"] - row["auroc_troupe"])) > 1e-12:
            problems.append("D is not AUROC(negative Brier) minus AUROC(Troupe)")
    cohort = card.get("cohort", {})
    s = data["summary"].get(f"{case['r']:.1f}") if isinstance(case.get("r"), (int, float)) else None
    if s is None or cohort.get("D_mean") != s["D_mean"] or cohort.get("ci97_5") != s["ci97_5"] or cohort.get("n") != s["n"]:
        problems.append("cohort summary differs from the bundled summary")
    for p in problems:
        print("FAIL", p)
    print("case card", "FAIL" if problems else "PASS", f"(seed {case.get('seed')}, noise ratio {case.get('r')})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
