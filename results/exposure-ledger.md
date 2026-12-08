# Exposure ledger

What has been seen before the seal, so the evaluation cohort stays unseen.

| Date | Run | Queries | Seen by design | Note |
| --- | --- | --- | --- | --- |
| 2026-12-06 | results/baseline-dev | development slice, 8 files (4 smallest unstable core, 4 smallest stable core) | yes | 8 parse errors from a renaming bug; kept |
| 2026-12-06 | results/baseline-dev-2 | same 8 files | yes | used for the baseline verdict and the power calculation |
| 2026-12-06 | tests (pytest) | same 8 files, parse check only, no check-sat | yes | |

No evaluation cohort file (unstable core ranks 5 to 28 by size) has been passed to Z3. Only file sizes and a combined sha256 were read.
