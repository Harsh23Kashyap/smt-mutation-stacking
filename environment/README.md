# Environment

Fresh machine setup (macOS arm64; uv 0.x on PATH):

```
cd environment
UV_HTTP_TIMEOUT=300 uv sync --python 3.12
.venv/bin/z3 --version   # expect: Z3 version 4.12.2 - 64 bit
.venv/bin/python -m pytest -q ../tests
```

- Lockfile: `uv.lock` (from `pyproject.toml`). Pins: z3-solver 4.12.2.0, numpy 2.2.6, scipy 1.15.3, pytest 8.3.5.
- The runner calls the `z3` binary shipped in the wheel (`.venv/bin/z3`) as a subprocess. The Python bindings in this wheel import `pkg_resources`, which is absent here, and are not used.
- Queries: clone https://github.com/secure-foundations/mariposa-data at 06d0c0a768cca55036cb53aa81e0c94a52aee2a3 with a sparse checkout of `benchmarks/unstable_core` and `benchmarks/stable_core`, and point `BENCH` in `src/cohort.py` at it. The data repository has no license file, so the queries are not copied into this package.
