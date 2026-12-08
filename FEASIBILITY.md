# Feasibility

Checked 2026-12-06 on an Apple arm64 laptop with 14 cores.

## Tools

- uv 0.11.31, CPython 3.12.13 (fetched by uv).
- z3-solver 4.12.2.0 wheel (py2.py3-none-macosx_11_0_arm64); `.venv/bin/z3 --version` prints "Z3 version 4.12.2 - 64 bit"; binary sha256 979538528800c4bc9a7a434e45c52e36ee89115020d7bbdba488651d3d3116a0.
- numpy 2.2.6, scipy 1.15.3, pytest 8.3.5.

## Install commands used

```
cd environment
uv lock --python 3.12
UV_HTTP_TIMEOUT=300 uv sync --python 3.12
```

The first `uv sync` timed out downloading the z3 wheel; the retry with a 300 s HTTP timeout succeeded. `uv.lock` sha256 badc0073d8a93f16944816d4f9703686285158f76918c1976d9f43264f7a04e8.

## Pinned inputs

- mariposa-data at 06d0c0a768cca55036cb53aa81e0c94a52aee2a3, sparse checkout, held in the shared cache.
- Development slice (8 files, rule in src/cohort.py): concatenated sha256 ec47a3776da8545d012d6d46dca95350c3a3081403d466de72b0c553762045ba.
- Evaluation cohort (24 files, 0.32 MB to 2.2 MB each, 29.5 MB total): concatenated sha256 731576d8daee1fbbf6f4d0d5037668b50431dfa1df5a4bb073c4cc95ff3e83b0.
- Mutation semantics follow mariposa at 8646e7b1c601f7154e93d85ebb1083ce1ed47f95 (MIT); the Python code is a reimplementation, no upstream code is copied.

## Preflight

- `pytest tests`: 9 of 9 passed (mutation multiset, quoted symbol renaming, no Z3 parse errors on renamed and combined mutants of all 8 development files, cohort disjointness, analysis verdict logic).
- First baseline attempt (results/baseline-dev): renamed mutants of 2 Dafny queries failed to parse, 8 of 104 calls, because `|T@U|` and `T@U` name the same symbol and only one spelling was renamed. Fixed in src/mutate.py, test added, rerun as results/baseline-dev-2 with zero parse errors. The failed run is kept.
- Run cost: the development baseline took 104 calls; the evaluation run is 24 queries by 31 calls = 744 calls, at most 744 x 10 s / 8 workers = 930 s. Estimate, unrun.
