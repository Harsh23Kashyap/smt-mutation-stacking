# scripts

- run_mutants.py: runs the baseline or extension grid and writes calls.jsonl plus one gzip receipt per call. It refuses an existing output directory and, for the extension, a changed seal.
- analyze.py: computes the primary endpoint (mean paired d, bootstrap interval, Wilcoxon p, verdict) into analysis.json.

Both are sealed in results/freeze.json.
