#!/usr/bin/env python
from __future__ import annotations

import argparse
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from sgp.io_utils import read_jsonl, append_jsonl
from sgp.prompts import render_prompt
from sgp.providers import provider_for


def load_models(path: str | Path) -> list[dict]:
    with Path(path).open('r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    return [m for m in cfg.get('models', []) if m.get('enabled', False)]


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]


def token_usage_from_raw(raw: dict[str, Any]) -> dict[str, Any]:
    usage = raw.get('usage') if isinstance(raw, dict) else None
    if not isinstance(usage, dict):
        return {'input_tokens': None, 'output_tokens': None, 'total_tokens': None}
    input_tokens = usage.get('input_tokens') or usage.get('prompt_tokens')
    output_tokens = usage.get('output_tokens') or usage.get('completion_tokens')
    total_tokens = usage.get('total_tokens')
    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        try:
            total_tokens = int(input_tokens) + int(output_tokens)
        except Exception:
            total_tokens = None
    return {'input_tokens': input_tokens, 'output_tokens': output_tokens, 'total_tokens': total_tokens}


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Run repair generations for failed rows produced by make_failed_repair_inputs.py. '
        'Each row is repaired using the repair strategy matching its own source prompt_strategy '
        '(e.g. a "sgp" failure is repaired with "sgp_repair"), provided that strategy is in --repair-strategies.'
    )
    parser.add_argument('--failed', required=True, help='Failed-repair-input JSONL from make_failed_repair_inputs.py')
    parser.add_argument('--models', required=True)
    parser.add_argument('--repair-strategies', nargs='+',
                         default=['vanilla_repair', 'structured_cot_repair', 'sgp_repair', 'sgp_observable_repair'],
                         help='Repair strategies to run. A failed row is repaired only if "<source_prompt_strategy>_repair" is in this list.')
    parser.add_argument('--out', required=True)
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--overwrite', action='store_true')
    parser.add_argument('--continue-on-error', action='store_true', help='Log provider errors as rows and continue instead of stopping the run.')
    args = parser.parse_args()

    load_dotenv(ROOT / '.env')
    out_path = Path(args.out)
    if args.overwrite and out_path.exists():
        out_path.unlink()

    failed_rows = read_jsonl(args.failed)
    if args.limit:
        failed_rows = failed_rows[:args.limit]

    models_by_run = {m['run_name']: m for m in load_models(args.models)}
    repair_strategies = set(args.repair_strategies)

    written = 0
    skipped = 0
    errors = 0
    for row in failed_rows:
        source_strategy = row.get('prompt_strategy')
        repair_strategy = f'{source_strategy}_repair'
        if repair_strategy not in repair_strategies:
            skipped += 1
            continue

        run_name = row.get('model_run_name')
        model_cfg = models_by_run.get(run_name)
        if not model_cfg:
            skipped += 1
            continue

        task = row.get('task', {})
        failed_code = row.get('extracted_code', '')
        failed_sql = row.get('extracted_sql', '')
        prompt = render_prompt(
            repair_strategy,
            task,
            failed_code=failed_code,
            failed_sql=failed_sql,
            failure_feedback=row.get('test_feedback', ''),
            ast_plan=row.get('ast_plan', ''),
            sql_plan=row.get('sql_plan', ''),
        )

        try:
            provider = provider_for(model_cfg, dry_run=args.dry_run)
            result = provider.generate(prompt, model_cfg)
            usage = token_usage_from_raw(result.raw)
            out_row = {
                'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                'task_id': task.get('task_id'),
                'dataset': task.get('dataset'),
                'task_type': task.get('task_type') or 'python',
                'entry_point': task.get('entry_point'),
                'prompt_strategy': repair_strategy,
                'source_prompt_strategy': source_strategy,
                'provider': result.provider,
                'model_run_name': run_name,
                'model_id': result.model,
                'temperature': model_cfg.get('temperature'),
                'top_p': model_cfg.get('top_p'),
                'max_output_tokens': model_cfg.get('max_output_tokens'),
                'input_tokens': usage.get('input_tokens'),
                'output_tokens': usage.get('output_tokens'),
                'total_tokens': usage.get('total_tokens'),
                'prompt_hash': prompt_hash(prompt),
                'prompt_text': prompt,
                'raw_output': result.text,
                'latency_seconds': result.latency_seconds,
                'generation_status': 'ok',
                'provider_error': '',
                'repair_source_error_type': row.get('error_type'),
                'task': task,
            }
        except Exception as exc:
            if not args.continue_on_error:
                raise
            errors += 1
            out_row = {
                'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                'task_id': task.get('task_id'),
                'dataset': task.get('dataset'),
                'task_type': task.get('task_type') or 'python',
                'entry_point': task.get('entry_point'),
                'prompt_strategy': repair_strategy,
                'source_prompt_strategy': source_strategy,
                'provider': model_cfg.get('provider'),
                'model_run_name': run_name,
                'model_id': model_cfg.get('model'),
                'temperature': model_cfg.get('temperature'),
                'top_p': model_cfg.get('top_p'),
                'max_output_tokens': model_cfg.get('max_output_tokens'),
                'input_tokens': None,
                'output_tokens': None,
                'total_tokens': None,
                'prompt_hash': prompt_hash(prompt),
                'prompt_text': prompt,
                'raw_output': '',
                'latency_seconds': None,
                'generation_status': 'error',
                'provider_error': repr(exc),
                'repair_source_error_type': row.get('error_type'),
                'task': task,
            }

        append_jsonl(out_path, out_row)
        written += 1
        print(f'[{written}] {task.get("task_id")} | {run_name} | {repair_strategy} | {out_row["generation_status"]}')

    print(f'Wrote {written} repair rows to {out_path}; skipped={skipped}; errors={errors}')


if __name__ == '__main__':
    main()
