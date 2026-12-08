# Findings: combined shuffle plus rename mutations on Mariposa unstable core queries

Evidence label for the primary result: actual local execution, checked by separately implemented local validation and a clean rerun.

## Primary result

On 24 Mariposa unstable core queries under Z3 4.12.2 with a 10 s limit, stacking a symbol rename on top of an assertion shuffle did not make mutants fail more often than shuffling alone. The mean paired difference d (combined failure share minus shuffle failure share, 10 mutants per arm per query) was -0.042, with a 95% paired bootstrap interval of -0.096 to 0.013. 10 of 24 queries had a nonzero d, above the protocol floor of 8, and the Wilcoxon signed-rank p was 0.18. The whole interval lies inside the sealed equivalence margin of plus or minus 0.10, so the protocol verdict is a tie. The prediction (lower bound above 0) was not met and the hypothesis is not supported.

## Control beside it

The control was shuffle-only mutants with the same seeds and limit. Failures out of 240 mutants per arm: shuffle 118, rename 116, combined 108. Combined failed on 10 fewer mutants than the control, so the point estimate goes the opposite way to the hypothesis, though the interval includes zero. The original, unmutated query failed on 15 of 24.

## Mechanism check

On the 19 queries where rename alone failed at least once, mean d was -0.037. On the 5 where rename never failed, mean d was -0.060. The separate-sources account predicts the first group to be higher, and it was not. With only 5 queries in the second group this comparison is weak.

## What failed

- The hypothesis: composing the two mutations did not raise the failure share.
- Nothing in the run failed. 744 of 744 solver calls completed with exit 0: 387 unsat, 266 timeout, 91 unknown, zero sat, zero parse errors. No amendment was needed.
- An earlier development baseline had 8 of 104 parse errors from a renaming bug (quoted and plain spellings of one symbol). It was fixed and rerun before the protocol was sealed; that run is kept.

## Checks

- Separately implemented validation (validate/validate_extension.py, imports nothing from src/ or scripts/): 18 of 18 checks pass and it recomputes every number above. 4 of 4 corruption tests are rejected.
- Clean rerun into a new directory: same verdict (tie within 0.10), mean d -0.0375 against -0.042 (gap 0.004, tolerance 0.10), interval -0.092 to 0.017. Per call, the verdict matched on 742 of 744 and the success flag on 743 of 744; per-call agreement is reported only, because timeouts near 10 s depend on machine load.

## Limits

- Ceiling: on 6 of 24 queries shuffle already failed 10 of 10, so d there can only be 0 or below. They stay in the analysis as sealed, and they pull the mean toward zero or below.
- Power: the planned minimum detectable effect at 24 queries was about 0.27 failure share. The tie verdict rests on the equivalence margin, not on power to detect small gains.
- Scope: one solver version, a 10 s limit instead of the paper's 60 s, 24 of the 60 unstable core queries chosen by small file size (mostly from the Dafny projects), one laptop. The rename here does not touch datatype constructors, while the paper's renamer covers all symbol kinds. Nothing here tests the paper's Z-test categories, the stable core or other solvers.
- The paper reports each mutation method on its own; this combined arm is a new setup, not a check of a paper claim. The shuffle-first ordering matches the paper's Fig. 5 at the arm level here (118 against 116), but that gap is small and was not a tested claim.

## Unrun

- The secondary timing measures in PROTOCOL.md (mean success time per method, share of successes above 8 s) are not computed by scripts/analyze.py and were not computed here.
- No run at the paper's 60 s limit, on the full 60-query unstable core, or with a constructor-renaming variant.
