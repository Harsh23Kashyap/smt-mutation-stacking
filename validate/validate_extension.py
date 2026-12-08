"""Independent validator for an extension run directory.

Written from PROTOCOL.md and the raw outputs only; it imports nothing from src/ or scripts/.
Usage: python -B validate/validate_extension.py <run dir relative to package> <record name>
Example: python -B validate/validate_extension.py results/extension-1 extension
"""
import copy
import gzip
import hashlib
import json
import os
import sys

import numpy as np
from scipy.stats import wilcoxon

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BENCH = "../../cache/datasets/mariposa-data/benchmarks/unstable_core"
COHORT_SHA = "731576d8daee1fbbf6f4d0d5037668b50431dfa1df5a4bb073c4cc95ff3e83b0"
METHODS = ["original", "shuffle", "rename", "combined"]
MUTANTS = 10
LIMIT = 10
MARGIN = 0.10
ALLOWED = {"unsat", "timeout", "unknown"}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def protocol_cohort():
    files = sorted((os.path.join(BENCH, f) for f in os.listdir(BENCH) if f.endswith(".smt2")),
                   key=lambda p: (os.path.getsize(p), os.path.basename(p)))[4:28]
    h = hashlib.sha256()
    for p in files:
        with open(p, "rb") as f:
            h.update(f.read())
    return files, h.hexdigest()


def expected_grid(files):
    grid = []
    for p in files:
        for m in METHODS:
            for s in ([0] if m == "original" else range(1, MUTANTS + 1)):
                grid.append((os.path.basename(p), m, s))
    return grid


def endpoint(rows):
    fails = {}
    for r in rows:
        if r["method"] == "original":
            continue
        fails.setdefault(r["query"], {}).setdefault(r["method"], []).append(0 if r["success"] else 1)
    queries = sorted(fails)
    share = {q: {m: sum(v) / len(v) for m, v in fails[q].items()} for q in queries}
    d = np.array([share[q]["combined"] - share[q]["shuffle"] for q in queries])
    rng = np.random.default_rng(0)
    boots = d[rng.integers(0, len(d), size=(10_000, len(d)))].mean(axis=1)
    lo, hi = (float(x) for x in np.percentile(boots, [2.5, 97.5]))
    disc = int(np.count_nonzero(d))
    if disc < 8:
        verdict = "inconclusive (fewer than 8 discordant queries)"
    elif lo > 0:
        verdict = "combined finds more instability"
    elif hi < 0:
        verdict = "shuffle finds more instability"
    elif lo >= -MARGIN and hi <= MARGIN:
        verdict = "tie within 0.10"
    else:
        verdict = "inconclusive"
    sens = [q for q in queries if share[q]["rename"] > 0]
    insens = [q for q in queries if share[q]["rename"] == 0]
    return {
        "n_queries": len(queries), "mean_diff": float(d.mean()), "ci95": [lo, hi],
        "discordant_queries": disc, "wilcoxon_p": float(wilcoxon(d[d != 0]).pvalue) if disc else None,
        "verdict": verdict,
        "ceiling_queries": sum(1 for q in queries if share[q]["shuffle"] == 1.0),
        "rename_sensitive_n": len(sens), "rename_insensitive_n": len(insens),
        "mean_diff_rename_sensitive": float(np.mean([share[q]["combined"] - share[q]["shuffle"] for q in sens])) if sens else None,
        "mean_diff_rename_insensitive": float(np.mean([share[q]["combined"] - share[q]["shuffle"] for q in insens])) if insens else None,
        "per_query": share,
    }


def run_checks(rows, receipts, files, cohort_sha, analysis):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    grid = expected_grid(files)
    add("cohort hash matches PROTOCOL.md", cohort_sha == COHORT_SHA, cohort_sha)
    add("row count 744", len(rows) == len(grid) == 744, f"{len(rows)} rows, {len(grid)} expected")
    got = [(r["query"], r["method"], r["seed"]) for r in rows]
    add("rows follow protocol grid order (query by size rank, method, seed)", got == grid)
    add("no duplicate (query, method, seed)", len(set(got)) == len(got))
    add("query set equals cohort ranks 5 to 28", {r["query"] for r in rows} == {os.path.basename(p) for p in files},
        f"{len({r['query'] for r in rows})} distinct queries")
    add("receipt count equals row count", len(receipts) == len(rows), f"{len(receipts)} receipts")
    mism = [i for i, (r, rc) in enumerate(zip(rows, receipts)) if rc["result"] != r
            or list(rc["job"]) != [r["method"], r["seed"], LIMIT] or os.path.basename(rc["input"]) != r["query"]]
    add("receipt i equals row i (result, job, input)", not mism and len(receipts) == len(rows), f"{len(mism)} mismatches")
    hashes = {os.path.basename(p): sha_file(p) for p in files}
    bad_hash = [i for i, rc in enumerate(receipts) if rc["input_sha256"] != hashes.get(os.path.basename(rc["input"]))]
    add("receipt input sha256 equals cached query file", not bad_hash, f"{len(bad_hash)} mismatches")
    bad_id = [i for i, r in enumerate(rows) if r["success"] != (r["verdict"] == "unsat" and r["seconds"] < LIMIT)]
    add("success == (unsat and seconds < 10)", not bad_id, f"{len(bad_id)} rows break the identity")
    bad_v = [r["verdict"] for r in rows if r["verdict"] not in ALLOWED]
    add("no sat, parse error or other verdict", not bad_v, f"{len(bad_v)} disallowed verdicts")

    verdicts = {v: sum(1 for r in rows if r["verdict"] == v) for v in sorted(ALLOWED)}
    arm_fail = {m: sum(1 for r in rows if r["method"] == m and not r["success"]) for m in METHODS[1:]}
    arm_n = {m: sum(1 for r in rows if r["method"] == m) for m in METHODS[1:]}
    orig_fail = sum(1 for r in rows if r["method"] == "original" and not r["success"])
    counts = {"verdicts": verdicts, "arm_failures": arm_fail, "arm_calls": arm_n, "original_failed": orig_fail}
    add("each arm has 240 calls", all(n == 240 for n in arm_n.values()), json.dumps(arm_n))

    rec = endpoint(rows)
    a = analysis
    add("mean d equals analysis.json", abs(rec["mean_diff"] - a["mean_diff"]) < 1e-12,
        f"{rec['mean_diff']} vs {a['mean_diff']}")
    add("95% interval equals analysis.json", all(abs(x - y) < 1e-12 for x, y in zip(rec["ci95"], a["ci95"])),
        f"{rec['ci95']} vs {a['ci95']}")
    add("discordant count equals analysis.json", rec["discordant_queries"] == a["discordant_queries"],
        f"{rec['discordant_queries']} vs {a['discordant_queries']}")
    add("verdict equals analysis.json", rec["verdict"] == a["verdict"], rec["verdict"])
    add("Wilcoxon p equals analysis.json", rec["wilcoxon_p"] is not None and abs(rec["wilcoxon_p"] - a["wilcoxon_p"]) < 1e-12,
        f"{rec['wilcoxon_p']}")
    m = a["mechanism"]
    add("mechanism split equals analysis.json",
        rec["rename_sensitive_n"] == m["rename_sensitive_n"] and rec["rename_insensitive_n"] == m["rename_insensitive_n"]
        and abs(rec["mean_diff_rename_sensitive"] - m["mean_diff_rename_sensitive"]) < 1e-12
        and abs(rec["mean_diff_rename_insensitive"] - m["mean_diff_rename_insensitive"]) < 1e-12,
        f"{rec['rename_sensitive_n']} vs {rec['rename_insensitive_n']}")
    add("per-query shares equal analysis.json",
        set(rec["per_query"]) == set(a["per_query"]) and all(
            abs(rec["per_query"][q][k] - a["per_query"][q][k]) < 1e-12 for q in rec["per_query"] for k in ("shuffle", "rename", "combined")))
    return checks, rec, counts


def load(run):
    rows = [json.loads(line) for line in open(os.path.join(run, "calls.jsonl"))]
    rdir = os.path.join(run, "receipts")
    receipts = [json.loads(gzip.open(os.path.join(rdir, f)).read()) for f in sorted(os.listdir(rdir))]
    with open(os.path.join(run, "analysis.json")) as f:
        analysis = json.load(f)
    return rows, receipts, analysis


def corruptions(rows, receipts, files, cohort_sha, analysis):
    def swap(rs):
        rs[1], rs[12] = rs[12], rs[1]

    def score(rs):
        r = next(r for r in rs if r["method"] == "combined" and not r["success"])
        r["verdict"], r["success"], r["seconds"] = "unsat", True, 1.0

    def member(rs):
        old = rs[0]["query"]
        for r in rs:
            if r["query"] == old:
                r["query"] = "not-in-cohort.smt2"

    def label(rs):
        r = next(r for r in rs if r["method"] == "shuffle")
        r["method"] = "combined"

    out = []
    for name, fn in [("reorder: swap two rows", swap), ("score change: one failed combined mutant set to unsat", score),
                     ("membership change: one query replaced by a name outside the cohort", member),
                     ("label flip: one shuffle row relabelled combined", label)]:
        rs = copy.deepcopy(rows)
        fn(rs)
        checks, _, _ = run_checks(rs, receipts, files, cohort_sha, analysis)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main():
    run, name = sys.argv[1], sys.argv[2]
    run_abs = os.path.join(PKG, run)
    rows, receipts, analysis = load(run_abs)
    files, cohort_sha = protocol_cohort()
    checks, rec, counts = run_checks(rows, receipts, files, cohort_sha, analysis)
    corr = corruptions(rows, receipts, files, cohort_sha, analysis)
    passed = all(c["ok"] for c in checks) and all(c["rejected"] for c in corr)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.join(run, "calls.jsonl"): sha_file(os.path.join(run_abs, "calls.jsonl")),
                   os.path.join(run, "analysis.json"): sha_file(os.path.join(run_abs, "analysis.json"))},
        "passed": passed, "checks": checks, "corruption_tests": corr,
        "recomputed": {"primary_endpoint": rec["mean_diff"], "ci95": rec["ci95"],
                       "discordant_queries": rec["discordant_queries"], "wilcoxon_p": rec["wilcoxon_p"],
                       "verdict": rec["verdict"], "ceiling_queries": rec["ceiling_queries"],
                       "rename_sensitive_n": rec["rename_sensitive_n"], "rename_insensitive_n": rec["rename_insensitive_n"],
                       "mean_diff_rename_sensitive": rec["mean_diff_rename_sensitive"],
                       "mean_diff_rename_insensitive": rec["mean_diff_rename_insensitive"], **counts},
    }
    out = os.path.join(PKG, "results", f"{name}-validation.json")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions": {c["name"]: c["rejected"] for c in corr}, "recomputed": record["recomputed"]}, indent=1))


if __name__ == "__main__":
    main()
