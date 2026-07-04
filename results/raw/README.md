# Raw and Merged Evaluation Outputs

This folder contains final evaluation CSVs used to generate the manuscript tables. It does not include full raw model-response JSONL files by default.

Included CSVs:

- `python_full_eval.csv`
- `sql_full_eval.csv`
- `first_pass_full_eval_merged.csv`
- `repair_full_eval_merged.csv`

Recommended separate archive, if provider terms allow:

- `python_full_raw_generations.jsonl`
- `sql_full_raw_generations.jsonl`
- `python_full_repair_generations.jsonl`
- `sql_full_repair_generations.jsonl`

Do not manually edit raw provider outputs. If rows are excluded due to provider/API failures, document the exclusion count and reason in the manuscript and audit log.
