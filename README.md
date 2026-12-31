# Combined shuffle and rename mutations on Mariposa unstable queries

[Open the interactive study](https://harsh23kashyap.github.io/smt-mutation-stacking/)

This project reruns part of the Mariposa study of SMT instability (Zhou, Bosamiya, Takashima, Li, Heule and Parno, FMCAD 2023) on a laptop, then tests one new question with a sealed protocol.

## Question

Mariposa changes a verification query in ways that keep its meaning (shuffling assertions, renaming symbols, reseeding the solver) and counts how often Z3 stops proving it. The paper reports each mutation on its own. Here we ask: does applying a rename on top of a shuffle make mutants fail more often than the shuffle alone?

## Finding

No. On 24 Mariposa unstable core queries under Z3 4.12.2 with a 10 s limit and 10 mutants per arm, the mean paired difference d (combined failure share minus shuffle failure share) was -0.042, with a 95% paired bootstrap interval of -0.096 to 0.013. The interval sits inside the sealed margin of plus or minus 0.10, so the verdict is a tie, and the hypothesis (lower bound above 0) is not supported.

Control beside it: shuffle-only mutants with the same seeds and limit. Failures out of 240 mutants per arm were shuffle 118, rename 116, combined 108. The unmutated query failed on 15 of 24.

Main limit: on 6 of 24 queries the shuffle already failed 10 of 10 mutants, so those queries could not show a gain.

## What was done

- Reproduced: the paper's split between stable and unstable queries at small scale. In a development run, 52 of 52 stable core calls succeeded against 24 of 52 unstable core calls (BASELINE_FIDELITY.md). Evidence label: actual local execution.
- Extended and measured: the combined arm, 744 solver calls under PROTOCOL.md, sealed in results/freeze.json before the run. Evidence labels: locally frozen, actual local execution, separately implemented local validation (18 of 18 checks), clean rerun (same verdict, mean d -0.0375).
- Application: the site lets a reader pick any of the 24 queries, read its 31 verdicts, compare the combined arm against shuffle or rename, and download the comparison. A separate checker (website/tools/check_export.py) accepts the download. Evidence label: locally QA checked (39 of 39 checks). Hosting: awaiting deployment.

## Install and run

Requires macOS arm64, Python 3.12 and uv. The benchmark queries are not included; see environment/README.md and DATA_AND_LICENSES.md.

```
cd environment && UV_HTTP_TIMEOUT=300 uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
```

- Extension run (about 10 minutes): `environment/.venv/bin/python scripts/run_mutants.py --phase extension --out results/<new-dir>`, then `environment/.venv/bin/python scripts/analyze.py results/<new-dir>`. The runner refuses an existing output directory and refuses to start if the sealed files changed.
- Validator: `python3 validate/validate_extension.py results/<dir> <name>`.
- Rerun comparison: `python3 validate/compare_rerun.py results/extension-1 results/<new-dir>`.
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Limits

One solver version; a 10 s limit instead of the paper's 60 s; 24 of the 60 unstable core queries, chosen by small file size; one laptop. The rename here leaves datatype constructors alone, while the paper's renamer covers all symbol kinds. The planned minimum detectable effect at 24 queries was about 0.27, so the tie rests on the equivalence margin, not on power. Timing measures listed in PROTOCOL.md were not computed (unrun).

## Licenses and credits

Our code is MIT (LICENSE). The Mariposa tool is MIT; its benchmark has no license file, so no query is included. Z3 is MIT. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written with AI assistance; every number was checked against the saved outputs. This is an independent study, not affiliated with or endorsed by the paper's authors or Carnegie Mellon University.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
