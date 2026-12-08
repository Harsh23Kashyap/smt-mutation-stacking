# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1

On 24 Mariposa unstable core queries under Z3 4.12.2 with a 10 s limit, stacking a symbol rename on a shuffle did not raise the mutant failure share: mean paired difference -0.042, 95% interval -0.096 to 0.013.

- Label: actual local execution
- Evidence: results/extension-1/analysis.json#/mean_diff, results/extension-1/analysis.json#/ci95, results/extension-validation.json#/recomputed/primary_endpoint
- Display values: 24, 4.12.2, 10, -0.042, 95, -0.096, 0.013

## C2

10 of 24 queries had a nonzero difference, above the floor of 8, and the whole interval sits inside the margin of plus or minus 0.10, so the sealed verdict is a tie; the Wilcoxon p was 0.18.

- Label: actual local execution
- Evidence: results/extension-1/analysis.json#/discordant_queries, results/extension-1/analysis.json#/verdict, results/extension-1/analysis.json#/wilcoxon_p, PROTOCOL.md
- Display values: 10, 24, 8, 0.10, 0.18

## C3

Failures out of 240 mutants per arm: shuffle 118, rename 116, combined 108; the original query failed on 15 of 24.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/arm_failures, results/extension-validation.json#/recomputed/arm_calls, results/extension-validation.json#/recomputed/original_failed
- Display values: 240, 118, 116, 108, 15, 24

## C4

All 744 of 744 solver calls completed: 387 unsat, 266 timeout, 91 unknown, zero sat, zero parse errors.

- Label: actual local execution
- Evidence: results/extension-run.json#/receipts, results/extension-validation.json#/recomputed/verdicts
- Display values: 744, 387, 266, 91

## C5

Mean difference was -0.037 on the 19 queries where rename alone ever failed and -0.060 on the 5 where it never did, opposite to the separate-sources prediction.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/mean_diff_rename_sensitive, results/extension-validation.json#/recomputed/mean_diff_rename_insensitive, results/extension-validation.json#/recomputed/rename_sensitive_n, results/extension-validation.json#/recomputed/rename_insensitive_n
- Display values: -0.037, 19, -0.060, 5

## C6

On 6 of 24 queries shuffle already failed 10 of 10 mutants, so the difference there could only be zero or below.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/ceiling_queries
- Display values: 6, 24, 10

## C7

A separately written validator passed 18 of 18 checks, recomputed every number, and rejected 4 of 4 corrupted inputs.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 18, 4

## C8

A clean rerun gave the same tie verdict with mean difference -0.0375 (interval -0.092 to 0.017); per call the verdict matched on 742 of 744.

- Label: clean rerun
- Evidence: results/rerun.json#/rerun, results/rerun.json#/per_call, results/rerun.json#/matched
- Display values: -0.0375, -0.092, 0.017, 742, 744

## C9

Planned minimum detectable effect at 24 queries was about 0.27 failure share; the tie rests on the equivalence margin, not on power for small gains.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 24, 0.27

## C10

Baseline on an 8-query development slice with 4 mutants per method at 10 s: the 4 stable core queries succeeded on 52 of 52 calls and the 4 unstable core queries on 24 of 52, with zero sat verdicts, the same ordering the paper reports.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline-dev-2/calls.jsonl
- Display values: 8, 4, 10, 52, 24, 0

## C11

Scope: one Z3 version, a 10 s limit where the paper used 60 s, and 24 of the 60 unstable core queries, chosen by small file size and mostly from the Dafny projects; the rename leaves datatype constructors untouched.

- Label: locally frozen
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md, results/freeze.json
- Display values: 10, 60, 24, 60
