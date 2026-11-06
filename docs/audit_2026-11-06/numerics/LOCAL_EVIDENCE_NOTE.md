# Local and public audit evidence

The full local audit directory contains large derived grid arrays, normalized training arrays, and paired prediction records. These are local reproducibility evidence. A public review package may intentionally include only protocols, executable scripts, aggregate scores, structural hashes, logs and report figures until data-redistribution permissions are separately checked.

Local-only evidence includes `paired_predictions.csv.gz`, `spatial_current_forecasts.npz`, `spatial_prediction_deltas.npz` and `spatial_training_target_arrays.npz`. References to these files in the report describe local artifacts; they do not assert that these data have been publicly redistributed. The scripts regenerate them from the original, separately acquired and hash-checked project inputs. Access to the repository alone is not a claim of full empirical reproduction from an empty environment.

`final_checksums.json` inventories the complete local evidence directory. If a public package omits files, its own package manifest must list that omission; do not interpret missing public files as an assertion that the complete evidence was uploaded.
