# validate

`validate_extension.py`: independent check of the extension run, standard library only, no import of src/. It recomputes D(r) mean, standard error, 97.5% interval, sign counts and the mechanism mean for all 4 ratios from results/extension/rows.json, and checks row order, AUROC ranges, dataset and seal hashes, and the preregistered targets. Writes results/extension-validation.json. It rejected 5 of 5 planted corruptions.
