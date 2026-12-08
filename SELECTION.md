# Paper selection

Checked 2026-12-06. Quick depth: two candidates, take the first that passes the gate. Gate: CPU-only Apple laptop, free tools, no Docker, pip or npm code, public data, primary experiment plus its clean rerun under about 30 minutes, at a scale where the effect still shows.

Chosen paper: Mariposa: Measuring SMT Instability in Automated Program Verification (FMCAD 2023).

## Candidate 1: Scaling Instruction-Selection Verification against Authoritative ISA Semantics

- Venue and year: OOPSLA 2025.
- Authors: Michael McLoughlin (CMU), Ashley Sheng (Wellesley College), Chris Fallin (F5 Networks), Bryan Parno (CMU), Fraser Brown (CMU), Alexa VanHattum (Wellesley College). Parno is fourth of six. Source: Zenodo record metadata, https://doi.org/10.5281/zenodo.15788020 (latest version record 16929954).
- Open access: the artifact guide PDF is on Zenodo; the paper PDF was not fetched (gate failed first).
- Code: Arrival artifact zip (66.6 MB) on Zenodo, license Apache-2.0 per the record metadata. LICENSE file inside the zip not read, because the gate failed before download.
- Data: the Cranelift AArch64 lowering rules and cached verification runs ship inside the artifact.
- Feasibility gate: FAIL.
  - Toolchain: the artifact guide says "We provide our artifact as a Docker file" and every later step runs inside the container. Docker is not allowed here.
  - Compute: the guide reports the CI-mode run takes "~4 hours" on an AArch64 M2 MacBook under Docker and "~10-60 minutes" on x86 hosts, and recommends at least 8 cores. Both exceed the 30 minute budget.
  - Build: the verifier builds from Rust source against a Cranelift fork, and the ISA pipeline uses a fork of ASLp. Compile-from-source toolchains are to be avoided.
- Substance scores (out of 100): scientific value 26/30, centrality 22/25, headroom 10/20, scale invariance 6/15, application and fit 5/10. Total 69. Not eligible because the gate failed.

## Candidate 2: Mariposa: Measuring SMT Instability in Automated Program Verification

- Venue and year: Formal Methods in Computer-Aided Design (FMCAD) 2023. Full version: CMU technical report, https://doi.org/10.1184/R1/23905905.
- Authors: Yi Zhou, Jay Bosamiya, Yoshiki Takashima, Jessica Li, Marijn Heule, Bryan Parno, all listed as Carnegie Mellon University on the paper's first page. Parno is last author. The paper PDF is hosted on his homepage.
- Open access: https://www.andrew.cmu.edu/user/bparno/papers/mariposa.pdf (11 pages, CC BY 4.0 per the first-page notice).
- Code: https://github.com/secure-foundations/mariposa at commit 8646e7b1c601f7154e93d85ebb1083ce1ed47f95, MIT License (LICENSE file read: "Copyright (c) 2023 Secure Foundations Lab").
- Data: https://github.com/secure-foundations/mariposa-data at commit 06d0c0a768cca55036cb53aa81e0c94a52aee2a3. No LICENSE file on the default branch (raw LICENSE returns 404; the GitHub API reports no license). The queries are used locally from the shared cache and are not redistributed; only derived counts and rates are published.
- Feasibility gate: PASS, with two caveats.
  - Authorship: verified above.
  - Access: paper, code and benchmark are public.
  - Artifact: the categorizer is Python (numpy, statsmodels). The mutator is a Rust crate (shuffle_commands, rename_symbols in src/smt2action/src/query_mutate.rs). To avoid a Rust build, the plan is to reimplement assertion shuffling and symbol renaming in Python; reseeding needs only a Z3 option. Z3 4.12.2 installs from pip (z3_solver-4.12.2.0 has a macosx_11_0_arm64 wheel). The paper used Z3 4.12.1 as the latest version.
  - Data: the benchmark core sets are already in the shared cache (60 unstable core and 180 stable core queries; file sizes from 775 bytes to 23 MB, median about 2 MB).
  - Compute fit: the paper ran 60 mutants per method with a 60 s limit. A scaled run of 8 unstable core plus 8 stable core queries, 3 methods by 10 mutants, a 10 s limit and 8 parallel processes is at most 16 x 30 x 10 s / 8 = 600 s in the worst case, so about 20 minutes with the clean rerun. Estimate only; unrun.
  - Scale: with 10 mutants per method the Z-test cannot reach the paper's 95% confidence for the stable and unsolvable calls (the paper needs 60). The scaled run should compare per-method success rates and the agreement of a simple cutoff rule with the benchmark labels, not the full Z-test categories.
  - Caveat 1: a timeout is a wall-clock bound, so labels near the limit depend on this laptop's speed. The paper's tolerance test (mean success time at least 0.8 of the limit) addresses this and will be kept.
  - Caveat 2: the stable core set was selected for run-time standard deviation under 1 s on the authors' Intel i9-9900K, so stable queries should stay stable; the unstable labels are the ones at risk of shifting.
- Substance scores (out of 100): scientific value 24/30, centrality 22/25, headroom 15/20, scale invariance 11/15, application and fit 8/10. Total 80.

## Why the winner won

Candidate 1 fails the gate on Docker, a Rust source build and a run time of 10 minutes to 4 hours. Candidate 2 passes: pip-installable Z3, public queries already cached, Python categorization, and a mutation experiment that scales down by query count and mutant count while still testing the paper's central claim that semantically irrelevant mutations change Z3's verdict on a measurable share of verification queries. It matches the field hint (proof stability on released Dafny and F* query benchmarks).
