# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-06 before the baseline ran. Verdict was filled after.

## Reported

- Source: Mariposa (FMCAD 2023), Section V and Table III; settings in Section IV (T_limit 60 s, 60 mutants per method, r_solvable 5%, r_stable 95%, alpha 0.05, omega 0.8).
- The unstable core holds 60 queries that the paper's categorizer calls unstable under both the artifact Z3 and Z3 4.12.1. The stable core holds 180 queries (30 per project) called stable, with mutant time standard deviation under 1 s.
- The ordering to reproduce: under shuffling, renaming and reseeding, stable core queries succeed on at least 95% of mutants, and unstable core queries succeed on a clearly smaller share, with both successes and failures across mutants.
- The authors release the benchmark queries but no per-mutant outputs for these core sets in the part of the data repository fetched here (experiment databases were not downloaded), so this is a small fresh run, not a replay of released outputs.

## Ours

- Solver: Z3 4.12.2 from the z3-solver 4.12.2.0 pip wheel (paper: 4.12.1). Apple arm64 laptop with 14 cores, 8 parallel workers (paper: Intel i9-9900K).
- Time limit 10 s (paper: 60 s). 4 mutants per method plus the original, so 13 calls per query (paper: 60 per method).
- Mutations: Python reimplementation (src/mutate.py). Shuffle permutes asserts within contiguous assert runs, as the upstream default. Rename maps every symbol from a top-level declaration through one bijection; datatype constructors and selectors are not renamed (upstream renames them). Reseed passes smt.random_seed and sat.random_seed to Z3.
- Development slice: the 4 smallest unstable core files and the 4 smallest stable core files by byte size (src/cohort.py). This slice is excluded from the evaluation cohort.
- No Z-test categories: 4 mutants cannot reach the paper's confidence. We compare raw success shares.

## Tolerance

Stated before running. The baseline counts as reproducing the ordering if all three hold:
1. No mutant of any query returns sat (the mutations preserve meaning).
2. Stable slice: at least 49 of the 52 calls (94%) succeed (unsat within 10 s).
3. Unstable slice: pooled success share at least 20 percentage points below the stable slice, or at least 2 of the 4 unstable queries show both a success and a failure across their 13 calls.

If 1 fails, the mutator is wrong and must be fixed before any seal. If 2 or 3 fail, the shorter limit or this machine has moved the labels; record the per-query numbers and change the design before the seal.

## Verdict

Within tolerance (actual local execution, results/baseline-dev-2, 104 calls, 2026-12-06).

| Slice | Calls succeeded | sat verdicts | Queries with both outcomes |
| --- | --- | --- | --- |
| Stable (4 queries) | 52 of 52 | 0 | 0 of 4 |
| Unstable (4 queries) | 24 of 52 (46%) | 0 | 4 of 4 |

1. No sat verdict in 104 calls: holds.
2. Stable slice 52 of 52, above the floor of 49: holds.
3. Unstable pooled 46% against 100%, a 54 point gap; all 4 unstable queries show both outcomes: holds.

Per unstable query, failures out of 4 mutants (shuffle, rename, reseed): s_komodo-1504.4 4, 1, 2; s_komodo-1509.4 4, 2, 1; the Nonlinear div_denom query 1, 0, 0; the Marshalling lemma_2toX query 2, 4, 4. Shuffle fails on 11 of 16, rename 7 of 16, reseed 7 of 16: shuffle first as in the paper's Fig. 5, with rename and reseed tied where the paper has rename ahead. At 4 mutants this ordering is not a tested claim. The two original Komodo queries time out at 10 s.

A first attempt (results/baseline-dev) is kept: 8 of 104 calls were parse errors from a renaming bug (quoted and plain spellings of one symbol), fixed before this run. Neither run changed a sealed file; the seal came after.
