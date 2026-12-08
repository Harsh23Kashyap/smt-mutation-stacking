"""Primary endpoint and mechanism check from an extension run directory. Writes analysis.json once."""
import collections
import json
import os
import sys

import numpy as np
from scipy.stats import wilcoxon

MARGIN = 0.10


def failure_shares(rows):
    by = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        if r["method"] != "original":
            by[r["query"]][r["method"]].append(0 if r["success"] else 1)
    return {q: {m: float(np.mean(v)) for m, v in ms.items()} for q, ms in by.items()}


def analyze(rows, resamples=10_000, seed=0):
    shares = failure_shares(rows)
    queries = sorted(shares)
    d = np.array([shares[q]["combined"] - shares[q]["shuffle"] for q in queries])
    rng = np.random.default_rng(seed)
    boots = d[rng.integers(0, len(d), size=(resamples, len(d)))].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    nonzero = int(np.count_nonzero(d))
    if nonzero < 8:
        verdict = "inconclusive (fewer than 8 discordant queries)"
    elif lo > 0:
        verdict = "combined finds more instability"
    elif hi < 0:
        verdict = "shuffle finds more instability"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie within 0.10"
    else:
        verdict = "inconclusive"
    sensitive = [q for q in queries if shares[q]["rename"] > 0]
    insensitive = [q for q in queries if shares[q]["rename"] == 0]
    mech = {
        "rename_sensitive_n": len(sensitive),
        "rename_insensitive_n": len(insensitive),
        "mean_diff_rename_sensitive": float(np.mean([shares[q]["combined"] - shares[q]["shuffle"] for q in sensitive])) if sensitive else None,
        "mean_diff_rename_insensitive": float(np.mean([shares[q]["combined"] - shares[q]["shuffle"] for q in insensitive])) if insensitive else None,
    }
    w = wilcoxon(d[d != 0]).pvalue if nonzero >= 1 else None
    return {"n_queries": len(queries), "mean_diff": float(d.mean()), "ci95": [float(lo), float(hi)],
            "discordant_queries": nonzero, "wilcoxon_p": None if w is None else float(w), "verdict": verdict,
            "mechanism": mech, "per_query": shares}


def main():
    run = sys.argv[1]
    rows = [json.loads(line) for line in open(os.path.join(run, "calls.jsonl"))]
    with open(os.path.join(run, "analysis.json"), "x") as f:
        json.dump(analyze(rows), f, indent=1)


if __name__ == "__main__":
    main()
