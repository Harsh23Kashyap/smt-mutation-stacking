"""Run one mutant through the pinned Z3 binary and classify the outcome."""
import os
import subprocess
import tempfile
import time

from mutate import mutate

Z3 = os.path.join(os.path.dirname(__file__), "..", "environment", ".venv", "bin", "z3")


def solve(path, method, seed, limit_s):
    with open(path) as f:
        text = f.read()
    body = mutate(text, method, seed)
    with tempfile.NamedTemporaryFile("w", suffix=".smt2", delete=False) as tmp:
        tmp.write(body)
        name = tmp.name
    args = [Z3, f"-T:{limit_s}"]
    if method == "reseed":
        args += [f"smt.random_seed={seed}", f"sat.random_seed={seed}"]
    args.append(name)
    started = time.time()
    try:
        proc = subprocess.run(args, capture_output=True, text=True, timeout=limit_s + 5)
        out = proc.stdout.strip().splitlines()
        verdict = out[0] if out else "error"
    except subprocess.TimeoutExpired:
        verdict = "timeout"
    finally:
        os.unlink(name)
    seconds = round(time.time() - started, 3)
    return {"query": os.path.basename(path), "method": method, "seed": seed, "verdict": verdict,
            "seconds": seconds, "success": verdict == "unsat" and seconds < limit_s}
