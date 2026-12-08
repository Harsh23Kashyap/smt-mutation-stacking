"""Check a downloaded comparison against the published data.json. Exit 0 only if every field recomputes.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
ARMS = {"shuffle", "rename", "combined"}


def main():
    if len(sys.argv) < 2:
        print("usage: check_export.py <export.json> [data.json]")
        return 2
    exp = json.load(open(sys.argv[1]))
    data_path = sys.argv[2] if len(sys.argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own sha256")
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export was made from a different data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package version differs")
    claim_ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim ids missing or unknown")
    if exp.get("source_run") != data.get("source_run"):
        problems.append("source run differs")

    q = next((x for x in data["queries"] if x["file"] == exp.get("query_file")), None)
    pair = exp.get("compare", [])
    if q is None:
        problems.append("query not in data.json")
    elif len(pair) != 2 or pair[0] != "combined" or pair[1] not in ARMS - {"combined"}:
        problems.append(f"comparison {pair} is not combined against shuffle or rename")
    else:
        fails = {arm: sum(not c["success"] for c in q["arms"][arm]) for arm in pair}
        if exp.get("failures") != fails:
            problems.append(f"failures {exp.get('failures')} != {fails}")
        if exp.get("mutants_per_arm") != 10 or any(len(q["arms"][a]) != 10 for a in pair):
            problems.append("mutants per arm is not 10")
        d = (fails["combined"] - fails[pair[1]]) / 10
        if abs(exp.get("d", 99) - d) > 1e-9:
            problems.append(f"d {exp.get('d')} != {d}")
        verdicts = {arm: [c["verdict"] for c in q["arms"][arm]] for arm in pair}
        if exp.get("verdicts") != verdicts:
            problems.append("verdict lists differ")

    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", exp.get("query_file", "?"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
