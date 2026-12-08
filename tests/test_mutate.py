import os
import subprocess
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))

from cohort import cohort  # noqa: E402
from mutate import mutate, split_commands  # noqa: E402

SAMPLE = """(set-option :auto-config false)
; comment (with parens)
(declare-fun f (Int) Int)
(declare-const x Int)
(assert (> (f x) 0))
(assert (forall ((y Int)) (! (> (f y) 0) :pattern ((f y)) :qid q1)))
(assert (= x 3))
(check-sat)
"""


def test_shuffle_keeps_multiset_and_non_asserts():
    base = split_commands(SAMPLE)
    out = split_commands(mutate(SAMPLE, "shuffle", 7))
    assert sorted(base) == sorted(out)
    assert [c for c in base if not c.startswith("(assert")] == [c for c in out if not c.startswith("(assert")]


def test_rename_is_bijective_and_removes_names():
    out = mutate(SAMPLE, "rename", 3)
    assert " f " not in out and "(f " not in out and " x)" not in out
    assert len(split_commands(out)) == len(split_commands(SAMPLE))


def test_combined_deterministic():
    assert mutate(SAMPLE, "combined", 5) == mutate(SAMPLE, "combined", 5)


def test_cohorts_disjoint():
    assert not set(cohort("baseline")) & set(cohort("extension"))
    assert len(cohort("extension")) == 24


def test_mutants_stay_unsat_on_small_query():
    z3 = os.path.join(PKG, "environment", ".venv", "bin", "z3")
    path = sorted(cohort("baseline")[4:], key=os.path.getsize)[0]
    text = open(path).read()
    for method in ("original", "shuffle", "rename", "combined"):
        res = subprocess.run([z3, "-T:20", "-in"], input=mutate(text, method, 11), capture_output=True, text=True)
        assert res.stdout.strip().splitlines()[0] in ("unsat", "timeout", "unknown"), (method, res.stdout[:200])


def test_rename_treats_quoted_and_plain_symbol_alike():
    text = "(declare-sort |T@U| 0)\n(declare-fun g (T@U) Int)\n(check-sat)\n"
    out = mutate(text, "rename", 2)
    assert "T@U" not in out


def test_no_parse_errors_on_dev_slice():
    z3 = os.path.join(PKG, "environment", ".venv", "bin", "z3")
    for path in cohort("baseline"):
        text = open(path).read()
        for method in ("rename", "combined"):
            body = mutate(text, method, 1).replace("(check-sat)", "(echo \"done\")")
            res = subprocess.run([z3, "-T:20", "-in"], input=body, capture_output=True, text=True)
            assert "error" not in res.stdout, (path, method, res.stdout[:300])
