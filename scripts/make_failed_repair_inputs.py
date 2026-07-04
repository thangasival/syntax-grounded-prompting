#!/usr/bin/env python
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from sgp.io_utils import read_jsonl, write_jsonl


def generation_key(row: dict[str, Any]) -> tuple[str, str, str, str]:
    return (
        str(row.get('dataset')),
        str(row.get('task_id')),
        str(row.get('model_run_name')),
        str(row.get('prompt_strategy')),
    )


def eval_key(row: Any) -> tuple[str, str, str, str]:
    return (
        str(row.get('dataset')),
        str(row.get('task_id')),
        str(row.get('model_run_name')),
        str(row.get('prompt_strategy')),
    )


def clean(value: Any) -> Any:
    if isinstance(value, float) and pd.isna(value):
        return None
    return value


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Build repair-input rows for every failed test_success=False evaluation, joined back to its raw generation.'
    )
    parser.add_argument('--generations', required=True, help='Raw generation JSONL used to create the eval CSV.')
    parser.add_argument('--eval', required=True, help='Evaluation CSV from run_evaluation.py')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    raw_rows = read_jsonl(args.generations)
    raw_by_key = {generation_key(r): r for r in raw_rows}

    df = pd.read_csv(args.eval)
    failed = df[df['test_success'] == False]  # noqa: E712

    out_rows: list[dict[str, Any]] = []
    skipped = 0
    for _, erow in failed.iterrows():
        source = raw_by_key.get(eval_key(erow))
        if source is None:
            skipped += 1
            continue

        row: dict[str, Any] = {
            'task': source.get('task', {}),
            'raw_output': source.get('raw_output', ''),
            'prompt_strategy': source.get('prompt_strategy'),
            'model_run_name': source.get('model_run_name'),
            'model_id': source.get('model_id'),
            'provider': source.get('provider'),
            'error_type': clean(erow.get('error_type')),
        }

        if str(erow.get('task_type')) == 'sql':
            row['extracted_sql'] = clean(erow.get('extracted_sql')) or ''
            sql_plan = clean(erow.get('sql_plan'))
            if sql_plan:
                row['sql_plan'] = sql_plan
        else:
            row['extracted_code'] = clean(erow.get('extracted_code')) or ''
            ast_plan = clean(erow.get('ast_plan'))
            if ast_plan:
                row['ast_plan'] = ast_plan

        test_feedback = clean(erow.get('test_feedback')) if 'test_feedback' in failed.columns else None
        if not test_feedback:
            test_feedback = clean(erow.get('stderr'))
        if test_feedback:
            row['test_feedback'] = test_feedback

        out_rows.append(row)

    write_jsonl(args.out, out_rows)
    print(f'Wrote {len(out_rows)} failed-repair-input rows to {args.out}; skipped={skipped} (no matching generation)')


if __name__ == '__main__':
    main()
