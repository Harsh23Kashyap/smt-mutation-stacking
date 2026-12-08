# Ideas

## Candidates

1. Combined mutation: apply shuffle and rename to the same mutant and compare its failure share with shuffle alone on unstable core queries. Directly targets the limitation in Section VI.
2. Limit sensitivity at small scale: rerun the unstable core at 5 s, 10 s and 20 s to see whether the unstable share stays flat as the limit grows, as Fig. 4 reports between 10 s and 150 s.
3. Newer solver drift: compare the core sets under Z3 4.12.2 against a newer pip release, testing whether the stability gap the paper found between 4.8.5 and 4.8.8 keeps growing.

Quick depth: three candidates, not five.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Mariposa itself: Section IV-D measures the overlap of queries found by each mutation method, and Section VI lists combined mutations as unexplored. No search of later work was run.

## Chosen hypothesis

Candidate 1. Mechanism: Z3's term creation order follows the order of assertions, and symbol names feed hash-based orderings. If these are two separate sources of search-order change, a mutant that perturbs both reaches more distinct search paths than one that perturbs only the order, so combined mutants fail more often than shuffle-only mutants on unstable queries. If both mutations act through one shared channel (term creation order), combined equals shuffle within noise.

Outcomes that can be told apart:
- Combined failure share minus shuffle failure share, paired per query, has a 95% interval above zero: separate sources.
- The interval lies inside plus or minus 0.10: one shared channel, or a ceiling.
- Mechanism check: if separate sources drive the gain, it should concentrate on queries where rename alone causes at least one failure, and be near zero where rename alone never fails.
