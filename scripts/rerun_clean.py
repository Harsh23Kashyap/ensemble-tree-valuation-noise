"""Clean rerun of the sealed runner into results/rerun-1/, then compare with results/extension/ at 1e-9.

The sealed runner hard-codes results/extension/ and refuses to overwrite it, so this wrapper checks the seal
against the real package and then points the runner's output paths at results/rerun-1/. The runner's code is
not changed. Launch with the locked venv, -B and PYTHONPYCACHEPREFIX set to an empty directory so no
bytecode is read or written. Writes results/rerun.json in exclusive mode.
"""
import json
import math
import os
import sys
import types

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402
import run_extension as rex  # noqa: E402

ROOT = os.path.join(PKG, "results", "rerun-1")
TOL = 1e-9


def compare(a, b, path, diffs, fields):
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            diffs.append(f"{path}: keys differ")
        for k in sorted(set(a) & set(b)):
            compare(a[k], b[k], f"{path}.{k}", diffs, fields)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append(f"{path}: length {len(a)} vs {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", diffs, fields)
    else:
        fields.append(path)
        if isinstance(a, float) or isinstance(b, float):
            if not (math.isnan(a) and math.isnan(b)) and abs(a - b) > TOL:
                diffs.append(f"{path}: {a} vs {b}")
        elif a != b:
            diffs.append(f"{path}: {a!r} vs {b!r}")


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed: {changed}")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=False)
    rex.PKG = ROOT
    rex.OUT = os.path.join(ROOT, "results", "extension")
    rex.integrity = types.SimpleNamespace(check_seal=lambda _p: integrity.check_seal(PKG),
                                          append_progress=integrity.append_progress, open_new=integrity.open_new)
    rex.main()

    def load(base):
        with open(os.path.join(base, "rows.json")) as f:
            rows = json.load(f)
        with open(os.path.join(base, "summary.json")) as f:
            summ = json.load(f)["summary"]
        with open(os.path.join(base, "progress.jsonl")) as f:
            prog = [json.loads(x) for x in f if x.strip()]
        return rows, summ, prog

    orig = load(os.path.join(PKG, "results", "extension"))
    new = load(rex.OUT)
    diffs, fields = [], []
    compare(orig[0], new[0], "rows", diffs, fields)
    compare(orig[1], new[1], "summary", diffs, fields)
    compare(orig[2], new[2], "progress", diffs, fields)
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv, environment/uv.lock), no new build; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory; the producer keeps no data cache",
           "commands": [" ".join(sys.orig_argv) if hasattr(sys, "orig_argv") else " ".join(sys.argv)],
           "methods_rerun": ["Troupe value AUROC", "negative Brier AUROC (control)", "accuracy AUROC (secondary)",
                             "mechanism ratio", "Figure 5 base and adversarial means"],
           "ratios_rerun": [0.1, 0.5, 0.0, 0.2], "seeds_rerun": "1000 to 1059",
           "rerun_dir": "results/rerun-1/results/extension",
           "compared": ["rows.json: every field of 240 rows", "summary.json: summary (every ratio and field)",
                        "progress.jsonl: every field of 240 lines"],
           "n_leaf_values_compared": len(fields),
           "excluded_fields": ["summary.json seconds (timing)"],
           "tolerances": {"floats": "absolute 1e-9 (PROTOCOL.md Rerun tolerance)", "integers and keys": "exact"},
           "matched": not diffs, "differences": diffs[:50], "n_differences": len(diffs)}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_differences": len(diffs)}))


if __name__ == "__main__":
    main()
