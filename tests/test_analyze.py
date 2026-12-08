import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from analyze import analyze  # noqa: E402


def _rows(q, method, fails, n=10):
    return [{"query": q, "method": method, "success": i >= fails} for i in range(n)]


def test_combined_better_detected():
    rows = []
    for k in range(12):
        q = f"q{k}"
        rows += _rows(q, "shuffle", 3) + _rows(q, "combined", 8) + _rows(q, "rename", 2)
    out = analyze(rows, resamples=500)
    assert out["verdict"] == "combined finds more instability"
    assert abs(out["mean_diff"] - 0.5) < 1e-9


def test_few_discordant_is_inconclusive():
    rows = []
    for k in range(12):
        q = f"q{k}"
        rows += _rows(q, "shuffle", 5) + _rows(q, "combined", 5 + (k < 3)) + _rows(q, "rename", 0)
    assert analyze(rows, resamples=500)["verdict"].startswith("inconclusive")
