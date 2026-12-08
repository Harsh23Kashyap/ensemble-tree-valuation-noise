# Unslop review

Checklist: unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: `qa/screenshots/desktop-home.png` (first QA run) and the top of `qa/screenshots/phone-text-250.png` (second run). `tablet-text-200.png` was not opened (limit of 3 images; the second QA run passed its overflow and narrow-column checks at 200%).

## Audit, first run

Light slop. No gradients, glows, emoji, badges, uppercase tracked labels, pulsing or hype copy. Signs found:

- Type: old-style figures from Big Caslon in headings ("noise ratio 0.5", "Seed 1000") sat next to lining Menlo figures in the values, so numbers had two formats. Fix: `font-variant-numeric: lining-nums` on headings, verdict and masthead.
- Copy and type: the checker command in the case viewer hyphenated inside the path ("web-site/tools"). Fix: `hyphens: none` on `code`.
- Components: disclosure summaries had lost their open marker because of `display: flex`, so they read as plain text. Fix: default display with padding for the 44px target.
- QA findings fixed in the same pass: the play and pause buttons ignored `hidden` because of a button display rule; a hidden status line counted as squeezed text at 200% and 250%; two headings were squeezed at 250% on the phone by rem-based padding; content insertion caused a layout shift of 0.78 to 0.82. Fixes: `[hidden] { display: none !important }`, hide the status after load, px-based gutters, `min-height: 100vh` on main.

## After the fixes

QA second run: 40 of 40 checks passed. A third run followed after one code change for the prose gate (number formatting no longer swaps the hyphen for a minus sign) and also passed 40 of 40. Second run figures: Lighthouse localhost lab 100 performance and 100 accessibility on mobile and desktop, layout shift 0.014 and 0.009. The phone 250% view reads as one column with no clipped or squeezed lines. One accent (marking-paint orange) appears only on the saved-example tag and the selected case in the chart.

## Left as is

- Chart tick labels at 12px inside the SVG scale with the chart, not with page text; the chart sits in a scroll region and its values are also in the case viewer.
- No model-generated or scraped text is shown, so no redaction note is needed.
