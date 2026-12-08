# Protocol: combined shuffle plus rename mutations on Mariposa unstable core queries

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `prt seal` (results/freeze.json). The baseline on the development slice has run (BASELINE_FIDELITY.md, within tolerance). No evaluation cohort query has been given to Z3.

## Question

On queries the Mariposa benchmark labels unstable, does a mutant that is both assertion-shuffled and symbol-renamed fail more often under Z3 4.12.2 than a mutant that is only shuffled?

## Hypothesis

Assertion order and symbol names are separate sources of search-order change in Z3, so composing them raises the per-mutant failure share above shuffling alone. Prediction: mean paired difference (combined failure share minus shuffle failure share) above zero, with the 95% interval excluding zero. The rival account (one shared channel through term creation order) predicts a difference inside plus or minus 0.10.

## Data

mariposa-data at 06d0c0a768cca55036cb53aa81e0c94a52aee2a3, benchmarks/unstable_core (60 SMT-LIB2 files). The data repository has no license file; queries stay in the shared cache and are not redistributed. Only per-query counts are published.

## Evaluation cohort

Rule (src/cohort.py, fixed now): sort the 60 unstable core files by byte size, ties by file name; take ranks 5 to 28, so 24 queries. Ranks 1 to 4 plus the 4 smallest stable core files form the development slice used before the seal and are excluded. The size rule exists to fit the run budget; it biases toward smaller queries, mostly from the Dafny projects. Combined input sha256 731576d8daee1fbbf6f4d0d5037668b50431dfa1df5a4bb073c4cc95ff3e83b0.

## Methods

- Solver: `.venv/bin/z3` from z3-solver 4.12.2.0, flag `-T:10`, 8 parallel workers, scripts/run_mutants.py `--phase extension`.
- Per query: the original (seed 0), 10 shuffle mutants (seeds 1 to 10), 10 rename mutants (seeds 1 to 10), 10 combined mutants (seeds 1 to 10; shuffle with seed s, then rename with seed s + 1000003). 31 calls per query, 744 in total.
- Mutations: src/mutate.py. Shuffle permutes asserts within contiguous runs of top-level asserts. Rename applies one random bijection over every symbol from a top-level declaration; datatype constructors are not renamed.
- Success: Z3 prints unsat and wall time is under 10 s. Failure: timeout, unknown, or any other output. A sat verdict, or any parse error, triggers failure handling.

## Control

Shuffle-only mutants of the same query with the same seeds count and time limit: the strongest single method in the paper (Fig. 5) and the strongest on the development slice (11 of 16 failures). Both arms get 10 solver calls per query.

## Primary endpoint

Per query, d = (failed combined mutants / 10) minus (failed shuffle mutants / 10). Endpoint: the mean of d over the 24 queries, with a 95% paired bootstrap interval. Numerical target for "combined finds more instability": interval lower bound above 0.

## Analysis plan

- Independent unit: the query (24). Mutants are nested within queries; no pooling across queries at the mutant level.
- Method: scripts/analyze.py. Paired bootstrap over queries, 10,000 resamples, numpy seed 0, percentile interval. Wilcoxon signed-rank on nonzero d as a secondary check.
- Minimum detectable effect: from the development slice, the between-query SD of a paired method difference is 0.54 at 4 mutants per arm. Removing binomial noise (0.35) leaves about 0.41 between-query spread; at 10 mutants per arm the SD of d is about 0.47. With 24 queries the minimum detectable mean difference at alpha 0.05 and power 0.8 is about 2.8 x 0.47 / sqrt(24) = 0.27. 12 queries would give 0.38, so 24 is the smallest cohort that brings the detectable effect under 0.30 failure share inside the run budget.
- Discordant-pair floor: if fewer than 8 of 24 queries have d not equal to 0, the result is inconclusive.
- Equivalence margin for a tie: the whole 95% interval inside plus or minus 0.10.
- Verdicts: combined better (lower bound above 0); shuffle better (upper bound below 0); tie (inside the margin); otherwise inconclusive.
- Ceiling: queries where shuffle already fails 10 of 10 can only give d of 0 or below. They stay in the analysis; their count is reported.

## Secondary measures

- Mechanism check: mean d on queries where rename alone fails at least once, against mean d on queries where rename alone never fails. The separate-sources account predicts the first is larger.
- Per-method failure shares (shuffle, rename, combined) and the original query's verdict.
- Mean success time per method, and the share of successes above 8 s (0.8 of the limit, the paper's tolerance rule).

## Costs

744 calls, at most 744 x 10 s / 8 workers = 930 s wall time, run through `prt heavy`. The clean rerun costs the same. Disk: under 5 MB of JSONL and receipts.

## Rerun tolerance

A clean rerun with identical seeds into a new directory must give the same verdict, and a mean d within 0.10 of the first run. Timeouts near 10 s depend on machine load, so per-call agreement is reported but not required.

## Failure handling

- Any sat verdict or Z3 parse error: stop, keep the run directory, write AMENDMENT-1.md with the cause, fix, and rerun in a new directory.
- A run interrupted part way: keep it; rerun the full grid in a new directory, never append to the old one.
- The runner refuses to start if results/freeze.json does not match, and refuses to write into an existing directory.

## Validation scope

Validates only Z3 4.12.2 at a 10 s limit on 24 smaller Mariposa unstable core queries, on one laptop. It does not test the paper's Z-test categories, other solvers, the stable core, or the full 60 s setting. The rename here omits datatype constructors.

## Unrun

- Extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_mutants.py --phase extension --out results/extension-1`
- Analysis: `./environment/.venv/bin/python ./scripts/analyze.py ./results/extension-1`
- Clean rerun: the same two commands with `results/extension-rerun`.
