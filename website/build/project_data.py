"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension-1"
ARMS = ("shuffle", "rename", "combined")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def short_name(query):
    stem = query[:-5] if query.endswith(".smt2") else query
    return stem.rsplit(".", 1)[-1].replace("__", "_")


def project_of(query):
    return query.split("-", 1)[0].split("_", 1)[-1]


def build_queries():
    calls = [json.loads(line) for line in open(os.path.join(PKG, RUN, "calls.jsonl"))]
    analysis = json.load(open(os.path.join(PKG, RUN, "analysis.json")))
    order = list(analysis["per_query"].keys())
    out = []
    for q in order:
        rows = [r for r in calls if r["query"] == q]
        orig = next(r for r in rows if r["method"] == "original")
        arms = {}
        for arm in ARMS:
            cells = sorted((r for r in rows if r["method"] == arm), key=lambda r: r["seed"])
            assert [c["seed"] for c in cells] == list(range(1, 11)), f"{q} {arm} seeds"
            arms[arm] = [{"seed": c["seed"], "verdict": c["verdict"], "seconds": c["seconds"], "success": c["success"]} for c in cells]
            share = sum(not c["success"] for c in cells) / 10
            assert abs(share - analysis["per_query"][q][arm]) < 1e-9, f"{q} {arm} share differs from analysis.json"
        out.append({
            "file": q,
            "name": short_name(q),
            "project": project_of(q),
            "original": {"verdict": orig["verdict"], "seconds": orig["seconds"], "success": orig["success"]},
            "arms": arms,
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "source_run": RUN,
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "queries": build_queries(),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["queries"]), "queries")


if __name__ == "__main__":
    main()
