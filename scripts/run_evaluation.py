#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from threading import Lock
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from sgp.io_utils import read_jsonl
from sgp.extract import extract_code, extract_ast_plan, extract_sql, extract_sql_plan
from sgp.ast_metrics import parse_success, ast_node_counts, structural_conformance
from sgp.execution import run_task_tests
from sgp.error_taxonomy import classify_error
from sgp.sql_eval import run_sql_task, sql_structural_conformance, classify_sql_error, generated_clauses
from sgp.ui_eval import evaluate_ui_task


def is_sql_task(task: dict) -> bool:
    dataset = (task.get('dataset') or '').lower()
    return task.get('task_type') == 'sql' or dataset.startswith('sql') or dataset in {'spider', 'bird'}


def is_ui_task(task: dict) -> bool:
    dataset = (task.get('dataset') or '').lower()
    return task.get('task_type') == 'ui' or dataset.startswith('ui')


def base_generation_fields(row: dict[str, Any]) -> dict[str, Any]:
    return {
        'task_id': row.get('task_id'),
        'dataset': row.get('dataset'),
        'entry_point': row.get('entry_point'),
        'prompt_strategy': row.get('prompt_strategy'),
        'provider': row.get('provider'),
        'model_run_name': row.get('model_run_name'),
        'model_id': row.get('model_id'),
        'temperature': row.get('temperature'),
        'top_p': row.get('top_p'),
        'max_output_tokens': row.get('max_output_tokens'),
        'input_tokens': row.get('input_tokens'),
        'output_tokens': row.get('output_tokens'),
        'total_tokens': row.get('total_tokens'),
        'latency_seconds': row.get('latency_seconds'),
        'prompt_hash': row.get('prompt_hash'),
        'generation_status': row.get('generation_status', 'ok'),
        'provider_error': row.get('provider_error', ''),
    }


def evaluate_row(row: dict[str, Any], timeout_seconds: int) -> dict[str, Any]:
    task = row.get('task', {})
    raw_output = row.get('raw_output', '')
    base = base_generation_fields(row)

    if row.get('generation_status') == 'error':
        return {
            **base,
            'task_type': task.get('task_type') or row.get('task_type') or 'unknown',
            'parse_success': False,
            'test_success': False,
            'timeout': False,
            'return_code': None,
            'error_type': 'provider_error',
            'stderr': row.get('provider_error', ''),
            'stdout': '',
            'extracted_code': '',
            'extracted_sql': '',
            'extracted_ui_json': '',
            'ast_plan': '',
            'sql_plan': '',
            'ast_node_counts_json': '{}',
            'required_nodes_json': '[]',
            'generated_vocab_nodes_json': '[]',
            'missing_required_nodes_json': '[]',
            'extra_vocab_nodes_json': '[]',
            'required_node_count': 0,
            'generated_vocab_node_count': 0,
            'missing_required_node_count': 0,
            'extra_vocab_node_count': 0,
            'structural_conformance_score': None,
        }

    if is_ui_task(task):
        ui_result = evaluate_ui_task(task, raw_output)
        required = ui_result.get('required_nodes', [])
        generated = ui_result.get('generated_vocab_nodes', [])
        missing = ui_result.get('missing_required_nodes', [])
        return {
            **base,
            'task_type': 'ui',
            'entry_point': '',
            'parse_success': bool(ui_result.get('parse_success')),
            'test_success': bool(ui_result.get('test_success')),
            'timeout': False,
            'return_code': None,
            'error_type': ui_result.get('error_type'),
            'stderr': ui_result.get('stderr'),
            'stdout': ui_result.get('stdout'),
            'extracted_code': '',
            'extracted_sql': '',
            'extracted_ui_json': ui_result.get('raw_json'),
            'ast_plan': ui_result.get('screen_tree'),
            'sql_plan': '',
            'ast_node_counts_json': json.dumps({x: 1 for x in generated}, sort_keys=True),
            'required_nodes_json': json.dumps(required),
            'generated_vocab_nodes_json': json.dumps(generated),
            'missing_required_nodes_json': json.dumps(missing),
            'extra_vocab_nodes_json': json.dumps([]),
            'required_node_count': len(required),
            'generated_vocab_node_count': len(generated),
            'missing_required_node_count': len(missing),
            'extra_vocab_node_count': 0,
            'structural_conformance_score': ui_result.get('structural_conformance_score'),
            'component_score': ui_result.get('component_score'),
            'state_score': ui_result.get('state_score'),
            'accessibility_score': ui_result.get('accessibility_score'),
        }

    if is_sql_task(task):
        sql = extract_sql(raw_output)
        sql_plan = extract_sql_plan(raw_output)
        sql_result = run_sql_task(task, sql)
        conformance = sql_structural_conformance(sql, sql_plan)
        error_type = classify_sql_error(sql, sql_result)
        required = conformance['required_nodes']
        generated = conformance['generated_vocab_nodes']
        missing = conformance['missing_required_nodes']
        extra = conformance.get('extra_vocab_nodes', [])
        return {
            **base,
            'task_type': 'sql',
            'entry_point': '',
            'parse_success': bool(sql_result.get('parse_success')),
            'test_success': bool(sql_result.get('test_success')),
            'timeout': False,
            'return_code': None,
            'error_type': error_type,
            'stderr': sql_result.get('stderr'),
            'stdout': sql_result.get('stdout'),
            'extracted_code': '',
            'extracted_sql': sql,
            'extracted_ui_json': '',
            'ast_plan': '',
            'sql_plan': sql_plan,
            'ast_node_counts_json': json.dumps({c: 1 for c in generated_clauses(sql)}, sort_keys=True),
            'required_nodes_json': json.dumps(required),
            'generated_vocab_nodes_json': json.dumps(generated),
            'missing_required_nodes_json': json.dumps(missing),
            'extra_vocab_nodes_json': json.dumps(extra),
            'required_node_count': len(required),
            'generated_vocab_node_count': len(generated),
            'missing_required_node_count': len(missing),
            'extra_vocab_node_count': len(extra),
            'structural_conformance_score': conformance['structural_conformance_score'],
        }

    code = extract_code(raw_output)
    ast_plan = extract_ast_plan(raw_output)
    parse_ok = parse_success(code)
    test_result = run_task_tests(task, code, timeout_seconds=timeout_seconds) if parse_ok else {
        'test_success': False, 'return_code': None, 'stdout': '', 'stderr': 'Syntax parse failed', 'timeout': False
    }
    error_type = classify_error(code, parse_ok, test_result, task.get('entry_point'))
    conformance = structural_conformance(code, ast_plan)
    counts = ast_node_counts(code)
    required = conformance['required_nodes']
    generated = conformance['generated_vocab_nodes']
    missing = conformance['missing_required_nodes']
    extra = conformance.get('extra_vocab_nodes', [])

    return {
        **base,
        'task_type': 'python',
        'parse_success': parse_ok,
        'test_success': bool(test_result.get('test_success')),
        'timeout': bool(test_result.get('timeout')),
        'return_code': test_result.get('return_code'),
        'error_type': error_type,
        'stderr': test_result.get('stderr'),
        'stdout': test_result.get('stdout'),
        'extracted_code': code,
        'extracted_sql': '',
        'extracted_ui_json': '',
        'ast_plan': ast_plan,
        'sql_plan': '',
        'ast_node_counts_json': json.dumps(counts, sort_keys=True),
        'required_nodes_json': json.dumps(required),
        'generated_vocab_nodes_json': json.dumps(generated),
        'missing_required_nodes_json': json.dumps(missing),
        'extra_vocab_nodes_json': json.dumps(extra),
        'required_node_count': len(required),
        'generated_vocab_node_count': len(generated),
        'missing_required_node_count': len(missing),
        'extra_vocab_node_count': len(extra),
        'structural_conformance_score': conformance['structural_conformance_score'],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--generations', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--timeout', type=int, default=5)
    parser.add_argument('--workers', type=int, default=os.cpu_count() or 4,
                         help='Parallel worker threads. Python-track tasks each run candidate code in a subprocess, '
                              'which is CPU-bound, not just I/O-wait: oversubscribing past core count causes '
                              'contention that can make borderline-slow tasks spuriously hit --timeout. Defaults to '
                              'CPU core count; lower it if you see timeouts that do not reproduce with --workers 1.')
    parser.add_argument('--progress-every', type=int, default=100, help='Print a progress line every N completed rows.')
    args = parser.parse_args()

    rows = read_jsonl(args.generations)
    total = len(rows)
    eval_rows: list[dict[str, Any] | None] = [None] * total
    done = 0
    lock = Lock()
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(evaluate_row, row, args.timeout): i for i, row in enumerate(rows)}
        for future in as_completed(futures):
            i = futures[future]
            eval_rows[i] = future.result()
            with lock:
                done += 1
                if done % args.progress_every == 0 or done == total:
                    elapsed = time.time() - start
                    rate = done / elapsed if elapsed > 0 else 0.0
                    remaining = (total - done) / rate if rate > 0 else 0.0
                    print(f'[{done}/{total}] evaluated | {elapsed:.1f}s elapsed | {rate:.1f} rows/s | ~{remaining / 60:.1f} min remaining')

    timed_out = [i for i, r in enumerate(eval_rows) if r is not None and r.get('timeout')]
    if timed_out and args.workers > 1:
        # Strictly serial: this is the correctness guarantee for the whole run, so it must match
        # the uncontended (--workers 1) ground truth exactly. Any concurrency here can still let
        # borderline tasks contend each other over --timeout, which measurably happens even at
        # low worker counts, so it is not a safe place to trade correctness for speed.
        print(f'Re-checking {len(timed_out)} row(s) that hit --timeout under parallel load, serially (uncontended), to rule out false timeouts...')
        recheck_start = time.time()
        for n, i in enumerate(timed_out, start=1):
            eval_rows[i] = evaluate_row(rows[i], args.timeout)
            if n % 10 == 0 or n == len(timed_out):
                elapsed = time.time() - recheck_start
                rate = n / elapsed if elapsed > 0 else 0.0
                remaining = (len(timed_out) - n) / rate if rate > 0 else 0.0
                print(f'  recheck [{n}/{len(timed_out)}] | {elapsed:.1f}s elapsed | ~{remaining / 60:.1f} min remaining')
        still_timed_out = sum(1 for i in timed_out if eval_rows[i].get('timeout'))
        print(f'Recheck complete: {len(timed_out) - still_timed_out} corrected, {still_timed_out} confirmed as genuine timeouts.')

    df = pd.DataFrame(eval_rows)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f'Wrote evaluation results to {out}')


if __name__ == '__main__':
    main()
