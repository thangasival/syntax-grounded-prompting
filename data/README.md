# Data and Task Files

`data/tasks/` contains JSONL task files used by the experiment pipeline.

- `python_full_humaneval_mbpp.jsonl`: Python generation tasks derived from HumanEval and MBPP-style benchmark tasks.
- `sql_full_120.jsonl`: synthetic SQL validation tasks.
- `*_pilot_*.jsonl`: pilot and development task sets retained for traceability.

Before redistributing benchmark-derived task text publicly, verify the license terms of each upstream benchmark. If redistribution is not allowed, replace the task files with task IDs and preparation scripts.
