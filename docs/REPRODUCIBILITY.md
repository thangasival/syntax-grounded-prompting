# Reproducibility Guide

## Environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration

Copy `configs/models.example.yaml` to `configs/models.yaml`, set provider keys through environment variables, and enable the models to be run.

## Full first-pass experiment

```bash
python scripts/run_generation.py --tasks data/tasks/python_full_humaneval_mbpp.jsonl --models configs/models.yaml --strategies vanilla structured_cot self_planning sgp sgp_observable --continue-on-error --out results/raw/python_full_raw_generations.jsonl
python scripts/run_evaluation.py --generations results/raw/python_full_raw_generations.jsonl --out results/raw/python_full_eval.csv

python scripts/run_generation.py --tasks data/tasks/sql_full_120.jsonl --models configs/models.yaml --strategies sql_vanilla sql_structured_cot sql_sgp sql_sgp_observable --continue-on-error --out results/raw/sql_full_raw_generations.jsonl
python scripts/run_evaluation.py --generations results/raw/sql_full_raw_generations.jsonl --out results/raw/sql_full_eval.csv
```

## Repair experiment

```bash
python scripts/make_failed_repair_inputs.py --generations results/raw/python_full_raw_generations.jsonl --eval results/raw/python_full_eval.csv --out results/raw/python_full_failed_for_repair.jsonl
python scripts/run_repair.py --failed results/raw/python_full_failed_for_repair.jsonl --models configs/models.yaml --repair-strategies vanilla_repair structured_cot_repair sgp_repair sgp_observable_repair --continue-on-error --out results/raw/python_full_repair_generations.jsonl
python scripts/run_evaluation.py --generations results/raw/python_full_repair_generations.jsonl --out results/raw/python_full_repair_eval.csv

python scripts/make_failed_repair_inputs.py --generations results/raw/sql_full_raw_generations.jsonl --eval results/raw/sql_full_eval.csv --out results/raw/sql_full_failed_for_repair.jsonl
python scripts/run_repair.py --failed results/raw/sql_full_failed_for_repair.jsonl --models configs/models.yaml --repair-strategies sql_vanilla_repair sql_structured_cot_repair sql_sgp_repair sql_sgp_observable_repair --continue-on-error --out results/raw/sql_full_repair_generations.jsonl
python scripts/run_evaluation.py --generations results/raw/sql_full_repair_generations.jsonl --out results/raw/sql_full_repair_eval.csv
```

## Merge, summarize, and make tables

```bash
python scripts/merge_eval_results.py --inputs results/raw/python_full_eval.csv results/raw/sql_full_eval.csv --out results/raw/first_pass_full_eval_merged.csv
python scripts/merge_eval_results.py --inputs results/raw/python_full_repair_eval.csv results/raw/sql_full_repair_eval.csv --out results/raw/repair_full_eval_merged.csv
python scripts/summarize_results.py --eval results/raw/first_pass_full_eval_merged.csv --out-md results/summary/first_pass_full_summary.md --out-csv results/summary/first_pass_full_summary.csv
python scripts/summarize_results.py --eval results/raw/repair_full_eval_merged.csv --out-md results/summary/repair_full_summary.md --out-csv results/summary/repair_full_summary.csv
python scripts/make_figures.py --tables-dir results/tables --out-dir results/figures
```

## Reporting policy

Record exact model IDs, run dates, prompt templates, and any excluded API-error rows. Do not edit raw outputs manually.
