# Website

Static site for this study. `build/project_data.py` writes `public/data.json` from the validated results only; `build/check_projection.py` compares every projected field back to `claims.json` and `results/extension/`. `tools/check_export.py` checks a case card exported from the page.

```
npm install
npm run build
npm run check
python3 tools/check_export.py <case-card.json>
```

`npm run preview` serves `dist/` on 127.0.0.1. Design notes are in `UI-SPEC.md`; the visual review is in `UNSLOP_REVIEW.md`.
