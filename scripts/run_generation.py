#!/usr/bin/env python
from __future__ import annotations

import argparse
import hashlib
import json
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
from sgp.providers import provider_for, ProviderError


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]


def load_models(path: str | Path) -> list[dict]:
    with Path(path).open('r', encoding='utf-8') as f:
        cfg = yaml.safe_load(f)
    return [m for m in cfg.get('models', []) if m.get('enabled', False)]


def row_key(task_id: str, model_run_name: str, strategy: str) -> tuple[str, str, str]:
    return (str(task_id), str(model_run_name), str(strategy))


def existing_generation_keys(path: Path) -> set[tuple[str, str, str]]:
    if not path.exists():
        return set()
    keys = set()
    for row in read_jsonl(path):
        keys.add(row_key(row.get('task_id'), row.get('model_run_name'), row.get('prompt_strategy')))
    return keys


def token_usage_from_raw(raw: dict[str, Any]) -> dict[str, Any]:
    """Best-effort usage extraction across OpenAI and Anthropic response shapes."""
    usage = raw.get('usage') if isinstance(raw, dict) else None
    if not isinstance(usage, dict):
        return {'input_tokens': None, 'output_tokens': None, 'total_tokens': None}

    # OpenAI Responses API commonly uses input_tokens/output_tokens/total_tokens.
    input_tokens = usage.get('input_tokens') or usage.get('prompt_tokens')
    output_tokens = usage.get('output_tokens') or usage.get('completion_tokens')
    total_tokens = usage.get('total_tokens')

    # Anthropic uses input_tokens/output_tokens.
    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        try:
            total_tokens = int(input_tokens) + int(output_tokens)
        except Exception:
            total_tokens = None

    return {'input_tokens': input_tokens, 'output_tokens': output_tokens, 'total_tokens': total_tokens}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--tasks', required=True)
    parser.add_argument('--models', required=True)
    parser.add_argument('--strategies', nargs='+', default=['vanilla', 'structured_cot', 'self_planning', 'sgp', 'sgp_observable'])
    parser.add_argument('--out', required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--observable-sgp', action='store_true', help='Backward-compatible option: use observable template when strategy is sgp/sql_sgp/ui_sgp. Prefer explicit sgp_observable/sql_sgp_observable in new runs.')
    parser.add_argument('--overwrite', action='store_true', help='Delete output file before running. Use this to avoid accidental duplicate rows.')
    parser.add_argument('--skip-existing', action='store_true', help='Skip rows already present in output, keyed by task_id + model_run_name + prompt_strategy.')
    parser.add_argument('--continue-on-error', action='store_true', help='Log provider errors as rows and continue instead of stopping the run.')
    args = parser.parse_args()

    load_dotenv(ROOT / '.env')
    tasks = read_jsonl(args.tasks)
    models = load_models(args.models)
    if not models:
        raise SystemExit('No enabled models found in model config.')

    out_path = Path(args.out)
    if args.overwrite and out_path.exists():
        out_path.unlink()
        print(f'Removed existing output due to --overwrite: {out_path}')

    existing_keys = existing_generation_keys(out_path) if args.skip_existing else set()
    if out_path.exists() and not args.overwrite:
        mode_note = 'skip-existing enabled' if args.skip_existing else 'appending; consider --overwrite to avoid duplicates'
        print(f'Output exists: {out_path} ({mode_note})')

    total = len(tasks) * len(models) * len(args.strategies)
    counter = 0
    skipped = 0
    errors = 0
    for task in tasks:
        for model_cfg in models:
            gen_provider = provider_for(model_cfg, dry_run=args.dry_run)
            for strategy in args.strategies:
                counter += 1
                key = row_key(task.get('task_id'), model_cfg.get('run_name'), strategy)
                if key in existing_keys:
                    skipped += 1
                    print(f'[{counter}/{total}] SKIP existing | {key[0]} | {key[1]} | {key[2]}')
                    continue

                prompt = render_prompt(strategy, task, observable_sgp=args.observable_sgp)
                try:
                    result = gen_provider.generate(prompt, model_cfg)
                    usage = token_usage_from_raw(result.raw)
                    row = {
                        'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                        'task_id': task.get('task_id'),
                        'dataset': task.get('dataset'),
                        'task_type': task.get('task_type') or ('sql' if (task.get('dataset','').lower().startswith('sql')) else 'python'),
                        'entry_point': task.get('entry_point'),
                        'prompt_strategy': strategy,
                        'provider': result.provider,
                        'model_run_name': model_cfg.get('run_name'),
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
                        'task': task,
                    }
                except Exception as exc:
                    if not args.continue_on_error:
                        raise
                    errors += 1
                    row = {
                        'timestamp_utc': datetime.now(timezone.utc).isoformat(),
                        'task_id': task.get('task_id'),
                        'dataset': task.get('dataset'),
                        'task_type': task.get('task_type') or ('sql' if (task.get('dataset','').lower().startswith('sql')) else 'python'),
                        'entry_point': task.get('entry_point'),
                        'prompt_strategy': strategy,
                        'provider': model_cfg.get('provider'),
                        'model_run_name': model_cfg.get('run_name'),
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
                        'task': task,
                    }
                append_jsonl(out_path, row)
                existing_keys.add(key)
                print(f'[{counter}/{total}] {task.get("task_id")} | {model_cfg.get("run_name")} | {strategy} | {row["generation_status"]}')

    print(f'Finished. Wrote generations to {out_path}. Skipped={skipped}, Errors logged={errors}')


if __name__ == '__main__':
    main()
