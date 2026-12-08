"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))["summary"]
    for r, s in data["summary"].items():
        for k, v in s.items():
            if summary[r][k] != v:
                problems.append(f"summary {r} {k} differs from results/extension/summary.json")
    if set(data["summary"]) != set(summary):
        problems.append("summary ratios differ from results/extension/summary.json")
    rows = json.load(open(os.path.join(PKG, "results", "extension", "rows.json")))
    if len(rows) != len(data["rows"]):
        problems.append("row count differs from results/extension/rows.json")
    for src, got in zip(rows, data["rows"]):
        for k, v in got.items():
            if src[k] != v:
                problems.append(f"row seed {src['seed']} r {src['r']} {k} differs")
    if hashlib.sha256(open(os.path.join(PKG, "results", "extension", "rows.json"), "rb").read()).hexdigest() != data["rows_sha256"]:
        problems.append("rows_sha256 differs")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
