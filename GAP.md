# Gap

## Demonstrated

Mariposa (FMCAD 2023) shows that three semantics-preserving mutations (assertion shuffling, symbol renaming, solver reseeding) change Z3's verdict on a measurable share of program-verification queries. On 17,043 queries from six Dafny and F* projects, Z3 4.12.1 is unstable on 2.6% overall and up to 5.0% in one project (Komodo_D), using 60 mutants per method, a 60 s limit and Z-tests at alpha 0.05 (Section IV, Table I). Shuffling finds the most unstable queries, then renaming, then reseeding (Fig. 5); 36.9% of Komodo_D unstable queries at 60 s are found only by shuffling. The assumptions: a Z3-only study, mutations applied one at a time, and the final cleaned versions of each project.

## Reproducible here

- The benchmark core sets (60 unstable, 180 stable queries) are public and cached locally.
- Z3 4.12.2 installs from a pip wheel with an arm64 binary; the mutations are short enough to reimplement in Python.
- The categorizer's ordering (stable core succeeds on nearly all mutants, unstable core on far fewer) is checkable on a small slice in about 2 minutes at a 10 s limit. The full Z-test categories are not reproducible here: they need 60 mutants per method.

## Weakness

The paper's own limitations section says combined mutations (for example shuffle plus rename) were not explored. Each method is reported alone, and the methods' union is the only combination (Section IV-D). So it is unknown whether composing two perturbations exposes more failures per mutant than the strongest single method, or whether they act through one shared channel and add nothing.

## Prior work

The paper names combined mutations as future work (Section VI). The closest work met in the reading is the paper's own RQ4 overlap analysis, which counts queries found by one method, several, or all, but never applies two mutations to the same mutant. No later work was searched at quick depth.

## Outcomes

- Useful: on unstable core queries, combined shuffle plus rename mutants fail on a larger share than shuffle-only mutants, with the paired 95% interval above zero. This would mean a stability check could use fewer mutants.
- Tie: the paired interval sits inside plus or minus 0.10 failure share. This would mean renaming adds nothing once the assertion order is already perturbed.
- Failure: the interval lies below zero, or the run is inconclusive (interval spans the margin, or fewer than 8 of 24 queries differ).
