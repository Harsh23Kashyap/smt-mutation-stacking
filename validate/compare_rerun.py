"""Compare the clean rerun with the first extension run by the PROTOCOL.md rerun rule.

Rule: same verdict, mean d within 0.10 of the first run. Per-call agreement is reported, not required.
Reads results/<first>-validation.json, results/<rerun>-validation.json and both calls.jsonl files.
Usage: python -B validate/compare_rerun.py results/extension-1 results/extension-rerun
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOL = 0.10


def calls(run):
    with open(os.path.join(PKG, run, "calls.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    first, rerun = sys.argv[1], sys.argv[2]
    v1 = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    v2 = json.load(open(os.path.join(PKG, "results", "extension-rerun-validation.json")))
    r1, r2 = v1["recomputed"], v2["recomputed"]
    a, b = calls(first), calls(rerun)
    key = lambda r: (r["query"], r["method"], r["seed"])
    same_grid = [key(r) for r in a] == [key(r) for r in b]
    verdict_same = sum(x["verdict"] == y["verdict"] for x, y in zip(a, b))
    success_same = sum(x["success"] == y["success"] for x, y in zip(a, b))
    d_gap = abs(r1["primary_endpoint"] - r2["primary_endpoint"])
    differences = []
    if not v2["passed"]:
        differences.append("rerun validation did not pass")
    if not same_grid:
        differences.append("call grid differs")
    if r1["verdict"] != r2["verdict"]:
        differences.append(f"verdict {r1['verdict']!r} vs {r2['verdict']!r}")
    if d_gap > TOL:
        differences.append(f"mean d gap {d_gap:.4f} above {TOL}")
    record = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, z3-solver 4.12.2.0), no new build; "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, python -B -s; new output directory",
        "commands": [
            "cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 "
            "python3 -m prt heavy -- ./environment/.venv/bin/python "
            "-B -s ./scripts/run_mutants.py --phase extension --out results/extension-rerun",
            "PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python -B "
            "./scripts/analyze.py "
            "./results/extension-rerun",
            "python -B validate/validate_extension.py results/extension-rerun extension-rerun",
            "python -B validate/compare_rerun.py results/extension-1 results/extension-rerun",
        ],
        "compared": ["recomputed/verdict (exact)", "recomputed/primary_endpoint (tolerance 0.10)", "call grid order (exact)"],
        "excluded_fields": ["seconds", "per-call verdict (reported only, timeouts near 10 s depend on load)"],
        "tolerances": {"recomputed/primary_endpoint": TOL},
        "first": {"verdict": r1["verdict"], "mean_d": r1["primary_endpoint"], "ci95": r1["ci95"]},
        "rerun": {"verdict": r2["verdict"], "mean_d": r2["primary_endpoint"], "ci95": r2["ci95"],
                  "validation_passed": v2["passed"]},
        "mean_d_gap": d_gap,
        "per_call": {"n": len(a), "verdict_equal": verdict_same, "success_equal": success_same},
        "matched": not differences,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
