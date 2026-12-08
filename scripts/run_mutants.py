"""Run a mutant grid and write per-call JSONL plus a gzip receipt per call.

  --phase baseline   development slice, run before the seal
  --phase extension  evaluation cohort from PROTOCOL.md; refuses to start unless the seal matches
Both phases refuse to write into an existing output directory.
"""
import argparse
import gzip
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

from prt import integrity  # noqa: E402
from cohort import cohort  # noqa: E402
from solve import solve  # noqa: E402

GRID = {
    "baseline": {"methods": ["original", "shuffle", "rename", "reseed"], "mutants": 4, "limit": 10},
    "extension": {"methods": ["original", "shuffle", "rename", "combined"], "mutants": 10, "limit": 10},
}


def _job(args):
    path, method, seed, limit = args
    return solve(path, method, seed, limit)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=GRID, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    if a.phase == "extension":
        if not os.path.exists(os.path.join(PKG, "results/freeze.json")):
            sys.exit("no seal: run prt seal first")
        changed = integrity.check_seal(PKG)
        if changed:
            sys.exit(f"seal mismatch: {changed}")
    out = os.path.join(PKG, a.out)
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    os.makedirs(os.path.join(out, "receipts"))
    g = GRID[a.phase]
    jobs = []
    for path in cohort(a.phase):
        for method in g["methods"]:
            seeds = [0] if method == "original" else range(1, g["mutants"] + 1)
            jobs += [(path, method, s, g["limit"]) for s in seeds]
    with ProcessPoolExecutor(a.workers) as pool:
        for i, rec in enumerate(pool.map(_job, jobs)):
            integrity.append_progress(os.path.join(out, "calls.jsonl"), rec)
            with integrity.open_new(os.path.join(out, "receipts", f"{i:05d}.json.gz"), "xb") as raw, \
                    gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
                gz.write(json.dumps({"job": jobs[i][1:], "input": jobs[i][0],
                                     "input_sha256": integrity.sha256_file(jobs[i][0]), "result": rec}).encode())
    print(f"{len(jobs)} calls written to {out}")


if __name__ == "__main__":
    main()
