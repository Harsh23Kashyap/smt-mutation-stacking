"""Fixed query selection rules. Development slice and evaluation cohort never overlap."""
import os

BENCH = "../../cache/datasets/mariposa-data/benchmarks"


def _by_size(sub):
    d = os.path.join(BENCH, sub)
    return sorted((os.path.join(d, f) for f in os.listdir(d) if f.endswith(".smt2")),
                  key=lambda p: (os.path.getsize(p), os.path.basename(p)))


def cohort(phase):
    unstable, stable = _by_size("unstable_core"), _by_size("stable_core")
    if phase == "baseline":
        return unstable[:4] + stable[:4]
    if phase == "extension":
        return unstable[4:28]
    raise ValueError(phase)
