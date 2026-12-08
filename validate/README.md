# validate

- validate_extension.py: a second implementation that rechecks a run from PROTOCOL.md and the raw outputs, importing nothing from src/ or scripts/. Usage: `python3 validate/validate_extension.py results/<dir> <name>`. It writes results/<name>-validation.json, so give a new name.
- compare_rerun.py: compares two runs (verdict exact, mean d within 0.10, call grid exact) and writes results/rerun.json.

Both read the benchmark checkout to hash the input queries.
