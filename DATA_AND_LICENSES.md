# Data and licenses

| Item | Source | Version | License | How it is used here |
| --- | --- | --- | --- | --- |
| Mariposa benchmark queries (unstable core, stable core) | https://github.com/secure-foundations/mariposa-data | commit 06d0c0a768cca55036cb53aa81e0c94a52aee2a3 | no LICENSE file found | Read locally from a shared cache outside the package. No query file is copied here or published. Only derived counts, verdicts, file names and sha256 values appear in results/ and on the site. |
| Mariposa paper (FMCAD 2023) | https://www.andrew.cmu.edu/user/bparno/papers/mariposa.pdf | 11 pages, sha256 19818e00d89acfcaa2ad4ad391dcefdc930931c9442398674a1e5454965f7d9f | CC BY 4.0 (first-page notice) | Cited for method and setup. The PDF is kept private and not redistributed. |
| Mariposa tool | https://github.com/secure-foundations/mariposa | commit 8646e7b1c601f7154e93d85ebb1083ce1ed47f95 | MIT | Read for the mutation semantics. No code copied; shuffle and rename are reimplemented in src/mutate.py. |
| Z3 solver | https://pypi.org/project/z3-solver/4.12.2.0/ | 4.12.2.0 | MIT | The z3 binary from the wheel runs every query. Installed from environment/uv.lock, not shipped. |
| numpy, scipy, pytest | PyPI | 2.2.6, 1.15.3, 8.3.5 | BSD-3-Clause, BSD-3-Clause, MIT | Analysis and tests. Installed from the lockfile, not shipped. |
| Vite, TypeScript | npm | from website/package-lock.json | MIT | Site build only. |
| Our code and results | this package | 2026-12-06 | MIT (LICENSE) | Everything in src/, scripts/, tests/, validate/, website/ and results/ written for this study. |

To rerun, fetch the benchmark yourself at the commit above with a sparse checkout of benchmarks/unstable_core and benchmarks/stable_core (see environment/README.md).
