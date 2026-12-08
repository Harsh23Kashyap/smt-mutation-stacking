"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim id sets differ")

    run = data["source_run"]
    calls = {(r["query"], r["method"], r["seed"]): r for r in map(json.loads, open(os.path.join(PKG, run, "calls.jsonl")))}
    analysis = json.load(open(os.path.join(PKG, run, "analysis.json")))
    if [q["file"] for q in data["queries"]] != list(analysis["per_query"]):
        problems.append("query list or order differs from analysis.json")
    seen = 0
    for q in data["queries"]:
        o = calls.get((q["file"], "original", 0))
        if not o or {k: o[k] for k in ("verdict", "seconds", "success")} != q["original"]:
            problems.append(f"{q['name']}: original differs")
        seen += 1
        for arm, cells in q["arms"].items():
            for cell in cells:
                r = calls.get((q["file"], arm, cell["seed"]))
                seen += 1
                if not r or any(r[k] != cell[k] for k in ("verdict", "seconds", "success")):
                    problems.append(f"{q['name']} {arm} seed {cell['seed']} differs")
            share = sum(not c["success"] for c in cells) / 10
            if abs(share - analysis["per_query"][q["file"]][arm]) > 1e-9:
                problems.append(f"{q['name']} {arm}: failure share differs")
    if seen != len(calls):
        problems.append(f"projected {seen} calls, results hold {len(calls)}")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({seen} calls compared)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
