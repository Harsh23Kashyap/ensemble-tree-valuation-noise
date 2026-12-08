# Substance

## What an expert learns

On Reddit graphs with 10 of 20 trees corrupted, the Troupe value beats a plain Brier score at spotting corrupted trees under light noise (ratio 0.1, AUROC difference -0.058) but loses under heavy noise (ratio 0.5, difference 0.137), so the game adds value only when the corruption is mild.

## Strongest objection

Our Figure 5 gap is 5 to 9 times smaller than the paper's, so our Troupe values may be weaker than the authors' and the heavy-noise loss could come from our feature extractor, per-tree feature draw or gamma = 0.5 rather than from the method.

## Auditor verdict

Accept. All 10 claims in claims.json trace to results/extension/summary.json, rows.json, rerun.json, extension-validation.json, PROTOCOL.md or freeze.json, and each appears verbatim on the site. The result is two-sided with denominators (53 of 60 at ratio 0.5, 45 of 60 at ratio 0.1) and a control, passed an independent validator and a clean rerun to 1e-9. The magnitude gap against the paper's Figure 5 is stated as the main limit and its causes are marked unrun, so the package is not thin; it is narrow (1 dataset of the paper's 2 panels).
