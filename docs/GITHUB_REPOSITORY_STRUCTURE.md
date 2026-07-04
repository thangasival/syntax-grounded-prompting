# Recommended GitHub Repository Structure

Repository name suggestion:

```text
syntax-grounded-prompting
```

## Top-level structure

```text
syntax-grounded-prompting/
├── README.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── environment.yml
├── pyproject.toml                  # optional, if packaging the evaluator
├── .gitignore
├── configs/
│   ├── models.example.yaml          # no API keys
│   └── experiment_full.yaml         # task/model/strategy matrix
├── prompts/
│   ├── vanilla.txt
│   ├── structured_cot.txt
│   ├── self_planning.txt
│   ├── sgp.txt
│   ├── sgp_observable.txt
│   ├── sgp_repair.txt
│   ├── sgp_observable_repair.txt
│   ├── sql_vanilla.txt
│   ├── sql_structured_cot.txt
│   ├── sql_sgp.txt
│   ├── sql_sgp_observable.txt
│   ├── sql_sgp_repair.txt
│   └── sql_sgp_observable_repair.txt
├── data/
│   ├── README.md
│   ├── tasks/
│   │   ├── python_full_humaneval_mbpp.jsonl
│   │   └── sql_full_120.jsonl
│   └── external/
│       └── README.md                # explain how to obtain HumanEval/MBPP if not redistributed
├── src/
│   └── sgp/
│       ├── __init__.py
│       ├── extract.py
│       ├── providers.py
│       ├── prompts.py
│       ├── eval_python.py
│       ├── eval_sql.py
│       ├── metrics.py
│       └── stats.py
├── scripts/
│   ├── prepare_tasks.py
│   ├── prepare_sql_tasks.py
│   ├── run_generation.py
│   ├── run_evaluation.py
│   ├── make_failed_repair_inputs.py
│   ├── run_repair.py
│   ├── merge_eval_results.py
│   ├── dedupe_eval_csv.py
│   ├── summarize_results.py
│   ├── analyze_second_pilot_signal.py
│   └── make_figures.py
├── results/
│   ├── README.md                    # explain large-file policy
│   ├── summary/
│   │   ├── first_pass_full_summary.csv
│   │   ├── repair_full_summary.csv
│   │   ├── first_pass_full_signal_report.md
│   │   └── repair_full_signal_report.md
│   ├── tables/
│   │   ├── table_1_first_pass_results.csv
│   │   ├── table_2_first_pass_mcnemar.csv
│   │   ├── table_3_repair_results.csv
│   │   ├── table_4_workflow_results.csv
│   │   └── table_5_workflow_mcnemar.csv
│   └── raw/
│       ├── README.md                # state whether raw model outputs are included or archived separately
│       ├── python_full_eval.csv
│       ├── sql_full_eval.csv
│       ├── first_pass_full_eval_merged.csv
│       └── repair_full_eval_merged.csv
├── notebooks/
│   ├── 01_result_audit.ipynb
│   └── 02_error_analysis.ipynb
├── manuscript/
│   ├── SGP_JAIR_Manuscript_JAIR_Format_VerifiedRefs.md
│   ├── references.bib
│   ├── figures/
│   │   ├── fig1_sgp_pipeline.pdf
│   │   ├── fig2_first_pass_results.pdf
│   │   ├── fig3_repair_workflow.pdf
│   │   └── fig4_error_taxonomy.pdf
│   └── tables/
│       └── *.csv
└── docs/
    ├── REPRODUCIBILITY.md
    ├── MODEL_CARD_AND_API_NOTES.md
    ├── DATA_CARD.md
    ├── PROMPT_CARD.md
    └── REFERENCE_CITATION_AUDIT.md
```

## Files to commit

Commit:

- all source code under `src/` and `scripts/`
- prompt templates under `prompts/`
- non-secret config examples under `configs/`
- task-preparation scripts and generated task identifiers if redistribution is allowed
- evaluation summaries and final merged CSVs
- manuscript markdown, references, and figure/table scripts
- `requirements.txt`, `environment.yml`, `README.md`, `LICENSE`, `CITATION.cff`

Do **not** commit:

- `.env`
- API keys
- provider credentials
- local virtual environment folders
- temporary cache folders
- raw proprietary outputs if provider terms prohibit redistribution
- any file containing private billing/account metadata

## Recommended `README.md` sections

```text
# Syntax-Grounded Prompting for Reliable LLM Code Generation

## Overview
## Paper
## Repository contents
## Installation
## API keys and provider configuration
## Reproducing the full experiment
## Reproducing tables and figures
## Data and benchmark sources
## Prompt templates
## Results
## Citation
## License
## Limitations
## Contact
```

## Reproducibility notes

1. Store exact model IDs and date of run.
2. Store prompt hashes for every generation row.
3. Preserve raw JSONL outputs where permitted.
4. Never edit model outputs manually.
5. Include a `results/raw/README.md` explaining any omitted raw outputs.
6. Archive the repository on Zenodo after final cleanup and cite the Zenodo DOI in the manuscript.
