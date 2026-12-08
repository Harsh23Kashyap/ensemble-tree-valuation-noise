"""Run the sealed runner once under a gzip receipt, then add command, times and receipt count to extension-run.json.

The runner's own extension-run.json is copied to results/extension/runner-extension-run.json before the record is extended.
"""
import datetime
import json
import os
import shutil
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "scripts", "run_extension.py")
RECEIPT = os.path.join(PKG, "results", "receipts", "extension-run.json.gz")


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def main():
    os.makedirs(os.path.dirname(RECEIPT), exist_ok=True)
    cmd = [PY, RUNNER]
    started = now()
    rec = integrity.run_with_receipt(cmd, RECEIPT, cwd=PKG, timeout=1800,
                                     inputs=[os.path.join(PKG, f) for f in ("PROTOCOL.md", "src/troupe_pipeline.py", "scripts/run_extension.py")])
    finished = now()
    print(rec["stdout"][-4000:])
    print(rec["stderr"][-4000:], file=sys.stderr)
    run_json = os.path.join(PKG, "results", "extension-run.json")
    base = {}
    if os.path.exists(run_json):
        shutil.copy2(run_json, os.path.join(PKG, "results", "extension", "runner-extension-run.json"))
        with open(run_json) as f:
            base = json.load(f)
    base.update({"ran": rec["returncode"] is not None, "command": " ".join(cmd), "started": started, "finished": finished,
                 "exit_code": rec["returncode"], "receipts": 1, "receipt_paths": ["results/receipts/extension-run.json.gz"]})
    if rec["returncode"] != 0:
        base["failure_kept"] = True
        base.setdefault("outputs", [p for p in ("results/extension/progress.jsonl",) if os.path.exists(os.path.join(PKG, p))])
    with open(run_json, "w") as f:
        json.dump(base, f, indent=1)
    sys.exit(0 if rec["returncode"] == 0 else 1)


if __name__ == "__main__":
    main()
