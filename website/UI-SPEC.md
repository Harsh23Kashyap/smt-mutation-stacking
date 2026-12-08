# UI spec: Mariposa verdict tape

## Audience and job

A verification or SMT researcher who opens the page for two minutes. The job: see what Mariposa measures, what we reran, and whether stacking a rename on a shuffle breaks more proofs than the shuffle alone. Then pick one real query, look at every mutant verdict, compare two arms and download the comparison.

## Direction

- Product: a small rerun and extension of a paper that measures how often meaning-preserving edits flip an SMT proof from pass to fail.
- Character: exact, patient, a little dry.
- World: a solver log read on a terminal next to a lab notebook. Ink on pale grey-green paper, verdicts written as marks in a row.
- Moment: the verdict tape, one row of ten marks per mutation arm, and the paired-difference strip under it.
- Signature: the verdict mark. Filled square for unsat (the proof went through), hatched square for timeout, open ring for unknown. Used in the tape, the legend and the chart key, nowhere else.

## Type pairing

Superclarendon for headings (a slab with the feel of a printed manual), Seravek for text, Menlo for query names, seeds and figures. All are macOS system fonts; fallbacks are Rockwell, Georgia, then serif for headings, Gill Sans, then system-ui for text, and ui-monospace for figures. Sizes: 15, 17, 20, 26, 36 px at the root scale, weights 400 and 500 only. Sentence case everywhere.

## Palette with contrast

Measured with `prt contrast` on palette.json (light and dark):

- Light: paper #f5f5ef, raised #ebebe3, ink #1e2219, secondary #444a3d, muted #565c4e, accent ink #3d5e00 for links and the selected marker, accent fill #74a908 for unsat marks (always with an ink outline, so the mark reads by shape, not color).
- Dark: paper #151812, raised #1e221a, ink #e6e9dc, secondary #c0c6b4, muted #a7ae9b, accent ink #a8d763, accent fill #74a908.
- Hairlines are ink at 14% opacity. No gradients, glows or shadows.

## Spacing

4 px grid. Steps 4, 8, 12, 16, 24, 32, 48. Sections 48 apart, headings 24 above their content and 8 below. Page edge 24 on phones, 32 on wider screens. Reading measure capped at 68ch.

## Layout archetype

Verdict-tape split. First screen: left column holds the question, the finding with its denominator, the control result and one action ("Inspect a query"); right column holds one saved example, the tape for the query lemma_div_denominator. Below: the paper, our rerun of its ordering, the extension with its one chart, the application, then disclosures for methods and limits, evidence and checks, sources and licenses. Columns stack below 56rem and at enlarged text.

## Signature visualisation

The verdict tape from the research object itself: for one query, the original call and ten mutants for each of shuffle, rename and combined, one mark per solver call, labelled by seed. The measured chart is a dot strip of the paired difference d for all 24 queries, with the 95% interval, the mean and the tie margin drawn in, and the selected query in accent.

## Control states

Native select for the query and native radio buttons for the comparison arm, both at least 44 px tall, with a 3 px accent-ink focus ring. Buttons: idle (raised fill, ink text, hairline), hover (one surface step, only on hover-capable pointers), focus (ring), pressed (a darker surface step), disabled (muted text, not used in practice). Loading shows "Loading saved results" with aria-busy; failure shows an explanation and Retry.

## Motion

One optional replay: "Replay seeds" reveals the tape seed by seed, 300 ms per seed, finite (10 steps), pausable, and stops when the tab is hidden. With reduced motion the button is hidden and the full tape is shown at once. No other motion.

## Copy tone

Plain statements with denominators. Headings name the setting they describe (paper, rerun of the ordering, extension at 10 s on 24 queries). No exclamation marks, no hype, no trailing periods on labels.

## References used

1. Mariposa paper, Fig. 5: arms reported one at a time per method, which set the tape as one row per method.
2. Z3 command-line output (unsat, timeout, unknown): set the three verdict marks and their names.
3. Edward Tufte's dot strips and small multiples: chose a dot strip with an interval over bars for 24 paired differences.
4. Unslop by Damir Sokolovsky (signs list): quiet chrome, one accent, no tracked uppercase labels, one chart with mono labels.
5. WCAG 2.2 contrast and target size: 4.5:1 text, 3:1 marks, 44 px controls.
