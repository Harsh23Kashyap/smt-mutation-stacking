# src

- mutate.py: assertion shuffle and symbol rename for SMT-LIB queries, written fresh in Python (no Mariposa code copied). The rename skips datatype constructors.
- solve.py: runs the wheel's z3 binary on one mutant with a time limit and records the verdict.
- cohort.py: picks the evaluation cohort (unstable core size ranks 5 to 28). BENCH points at the benchmark checkout.

These files are sealed in results/freeze.json; do not edit them. Corrections go in a numbered AMENDMENT file.
