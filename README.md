# Syntax-Grounded Prompting for Reliable LLM Code Generation

This repository contains the experimental pipeline, prompt templates, task files, evaluation summaries, manuscript files, and reproducibility documentation for the study:

**Syntax-Grounded Prompting for Reliable LLM Code Generation: A Controlled Study of First-Pass Generation and Repairability**

The project evaluates whether explicit program/query structure in prompts improves reliability for LLM-generated Python and SQL outputs. The central result is not that syntax-grounded prompting universally dominates first-pass generation, but that it provides measurable structural control and improves some one-repair workflows.

## Repository contents

- `src/sgp/`: extraction, execution, structural-conformance, provider, and SQL/Python evaluation utilities.
- `scripts/`: task preparation, generation, evaluation, repair, merge, summary, and figure scripts.
- `prompts/`: first-pass and repair prompt templates.
- `configs/`: experiment and model configuration examples.
- `data/tasks/`: task JSONL files used for the reported full experiment.
- `results/summary/`: summary reports for first-pass and repair experiments.
- `results/tables/`: manuscript-ready CSV tables.
- `results/raw/`: final merged evaluation CSVs. Raw provider JSONL outputs are not included by default.
- `manuscript/`: JAIR-format markdown manuscript, BibTeX references, and manuscript tables.
- `docs/`: reproducibility, data, prompt, model/API, and reference-audit notes.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Set provider keys in environment variables, not in committed files:

```bash
export OPENAI_API_KEY="..."
export ANTHROPIC_API_KEY="..."
```

On Windows PowerShell:

```powershell
$env:OPENAI_API_KEY="..."
$env:ANTHROPIC_API_KEY="..."
```

## Reproducing the full experiment

First-pass Python:

```bash
python scripts/run_generation.py   --tasks data/tasks/python_full_humaneval_mbpp.jsonl   --models configs/models.yaml   --strategies vanilla structured_cot self_planning sgp sgp_observable   --continue-on-error   --out results/raw/python_full_raw_generations.jsonl

python scripts/run_evaluation.py   --generations results/raw/python_full_raw_generations.jsonl   --out results/raw/python_full_eval.csv
```

First-pass SQL:

```bash
python scripts/run_generation.py   --tasks data/tasks/sql_full_120.jsonl   --models configs/models.yaml   --strategies sql_vanilla sql_structured_cot sql_sgp sql_sgp_observable   --continue-on-error   --out results/raw/sql_full_raw_generations.jsonl

python scripts/run_evaluation.py   --generations results/raw/sql_full_raw_generations.jsonl   --out results/raw/sql_full_eval.csv
```

Repair experiments are run by creating failed-row inputs and then calling `scripts/run_repair.py`. See `docs/REPRODUCIBILITY.md` for the full command sequence.

## Reproducing figures

```bash
python scripts/make_figures.py   --tables-dir results/tables   --out-dir results/figures
```

The same script also writes PDF figures to `manuscript/figures` when that directory exists.

## Results included

This public repository includes summarized and merged evaluation outputs. Large raw provider JSONL outputs may be archived separately depending on provider terms and storage policy. See `results/raw/README.md`.

## Citation

Use `CITATION.cff` or cite the manuscript in `manuscript/SGP_JAIR_Manuscript_JAIR_Format_VerifiedRefs.md`. After Zenodo archival, add the Zenodo DOI to `CITATION.cff` and the manuscript's data/code availability statement.

## License

MIT license placeholder is included. Review and replace `[AUTHOR NAME]` before public release.
