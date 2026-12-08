# UI spec

## Audience and job

A machine learning reader, often the paper's own field, who wants to know in one screen whether the Troupe value finds corrupted trees in a forest better than a plain per-tree Brier score, and then check that against one real repetition. Job: read the question and what the paper showed, see our measured answer with its denominator and control, pick a repetition, compare its scores to the cohort, export the case.

## Direction

- Product: an independent check of how well a Shapley-style value for ensemble members spots corrupted trees.
- Character: exact, outdoors, a little dry.
- World: a forestry marking survey. Trees in a stand get a painted tag when they are marked for removal; the surveyor's sheet lists each stand with a tally. Here a forest of 20 trees has 10 tagged (corrupted), and each repetition is one stand on the sheet.
- Accent: marking-paint orange `#e06a00`, used only for the selected case (the "tagged" repetition) and the tag labels. Text in that hue uses `#9a4600`.
- Signature: the crossover strip. For each of the 4 noise ratios, 60 repetition dots of the AUROC difference D, the mean with its 97.5% interval, a zero line, and the selected case drawn as an orange tag. It is the one measured chart.

## Type pairing

Big Caslon for headings (survey-sheet title feel, weight 500), Gill Sans for text, Menlo for every figure with tabular numbers. All are installed macOS faces; fallbacks are Georgia, system sans and ui-monospace.

## Palette and contrast

Declared in `palette.json`, 20 pairs, all pass (`python3 -m prt contrast`). Light: paper `#f6f3ec`, panel `#ece6d8`, ink `#1f2420`, muted `#535a52`, accent text `#9a4600`, chart dots `#6b7169`. Dark: `#171a17`, panel `#232823`, ink `#ece8de`, muted `#aab0a6`, accent `#ff8a2a`. Hairlines at low opacity are decoration and are not declared.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Sections 48 apart, groups 16, items 8. Measure for prose 66ch.

## Layout archetype

Tree-tag survey split. First screen: left column holds the question and what the paper showed; right column holds our verdict for each noise ratio under its own heading, the control, one saved example and one action. Below: the paper, the reproduction, the extension with the chart, the case viewer, then disclosures (methods and limits, evidence, sources and licenses, unrun). Single column under 900px. `.stack-grid` and `.pair-list` keep 200% and 250% text readable.

## Control states

Buttons and the ratio radio group: 44px targets, 2px focus outline in accent text color with offset, checked ratio filled with ink. Select for the repetition. Export button. Disabled state not used. Loading uses `aria-busy`, failure shows an explained error and Retry.

## Motion

One user-started playback: "Step through ratios" moves the selected ratio 0.0, 0.1, 0.2, 0.5 once (4 steps, 900 ms each), pausable, pauses on hidden tabs, and is hidden under reduced motion, where all ratios are already visible in the chart. No load animation.

## Copy tone

Plain declarative sentences, numbers with denominators, settings named in each heading. The magnitude gap against Figure 5 sits in the reproduction section and is framed as a difference in setup. No text on the site is model-generated or scraped, so no redaction is needed; the case viewer shows only numeric scores.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided quiet chrome, one accent used for one thing, sentence-case labels, no glow or gradients.
2. Field forestry tally sheets and tree-marking paint practice: decided the orange tag as the only accent and the stand-per-row survey layout.
3. Strip plots in Cleveland's dot-chart tradition: decided dots plus a mean and interval instead of bars, so the 60 denominators stay visible.
4. The paper's Figure 5 (arXiv 2101.02153v2): decided that ratio is the x axis, so the reader can hold our chart next to theirs.
