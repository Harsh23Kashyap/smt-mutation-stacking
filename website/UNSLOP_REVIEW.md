# Unslop review

Method: the signs list in Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens read as images: desktop home (top 1700 px), tablet at 200% text, phone at 250% text, all from qa/screenshots.

## Direction

- Product: a rerun and extension of Mariposa, which measures how often meaning-preserving edits flip an SMT proof from pass to fail.
- Character: exact, patient, a little dry.
- World: a solver log beside a lab notebook.
- Moment: the verdict tape and the paired-difference strip.
- Signature: the verdict mark (filled for unsat, hatched for timeout, ring for unknown).

## Signs found and fixed

- Chart: the stack of 14 dots at d = 0 ran past the top of the chart and was clipped. Fixed by a taller chart, smaller dots and tighter stacking.
- Chart: the mean label overlapped the dashed tie-margin line. Moved right of the margin.
- Copy: automatic hyphenation split words such as "difference" and "assertion" across lines. Turned off for body text.
- Layout: the verdict legend sat under the rerun paragraph, away from the tape it explains. Moved into the saved-example figure.
- Layout at 250% text: the chart's labels shrank with the page while the text grew. The chart now keeps a minimum width and scrolls inside its labelled region.
- Earlier QA findings fixed in the same pass: the query select pushed the phone page sideways, the loaded-status line was squeezed at enlarged text, the h1 was too large for a phone at 250% text, and a late-loading page moved the footer (layout shift).

## Signs checked and absent

No gradients on surfaces, no glows or colored shadows, no gradient text, no emoji, no uppercase tracked labels, no pill badges, no exclamation marks or hype words, weights 400 and 500 only, one accent (the green unsat fill, with a darker green for links and the selected dot), one chart.

## Not changed

- The full-page phone screenshot at 250% repeats content when tiled; that comes from the capture, not the page.
- The chart scrolls sideways inside its region at enlarged text instead of reflowing; the numbers it shows are also written out in the text beside it.
