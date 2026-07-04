#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_humaneval(n: int) -> list[dict]:
    try:
        from datasets import load_dataset
        ds = load_dataset('openai/openai_humaneval', split='test')
    except Exception as exc:
        raise RuntimeError(
            'Could not load HumanEval via datasets. Install datasets and ensure internet/cache access.'
        ) from exc

    rows = []
    for item in list(ds)[:n]:
        rows.append({
            'task_id': item['task_id'],
            'dataset': 'humaneval',
            'problem': item['prompt'],
            'prompt': item['prompt'],
            'entry_point': item['entry_point'],
            'test': item['test'],
        })
    return rows


def load_mbpp(n: int) -> list[dict]:
    try:
        from datasets import load_dataset
        # The canonical HF dataset path can change; try common options.
        try:
            ds = load_dataset('google-research-datasets/mbpp', 'full', split='test')
        except Exception:
            ds = load_dataset('mbpp', split='test')
    except Exception as exc:
        raise RuntimeError(
            'Could not load MBPP via datasets. Install datasets and ensure internet/cache access.'
        ) from exc

    rows = []
    for item in list(ds)[:n]:
        task_id = item.get('task_id') or item.get('id') or f'mbpp_{len(rows)}'
        tests = item.get('test_list') or item.get('tests') or []
        setup = item.get('test_setup_code') or ''
        text = item.get('text') or item.get('prompt') or item.get('description') or ''
        entry_point = infer_entry_point_from_tests(tests)
        rows.append({
            'task_id': f'mbpp_{task_id}',
            'dataset': 'mbpp',
            'problem': text,
            'prompt': text,
            'entry_point': entry_point,
            'tests': tests,
            'test_list': tests,
            'test_setup_code': setup,
        })
    return rows


def infer_entry_point_from_tests(tests) -> str:
    if isinstance(tests, str):
        tests = [tests]
    for t in tests or []:
        # Simple pattern: assert func_name(...)
        if 'assert ' in t and '(' in t:
            tail = t.split('assert ', 1)[1].strip()
            name = tail.split('(', 1)[0].strip()
            # remove comparisons such as x == f(...)
            if ' ' not in name and name.isidentifier():
                return name
    return ''


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--humaneval', type=int, default=20)
    parser.add_argument('--mbpp', type=int, default=20)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    rows = []
    if args.humaneval:
        rows.extend(load_humaneval(args.humaneval))
    if args.mbpp:
        rows.extend(load_mbpp(args.mbpp))

    write_jsonl(Path(args.out), rows)
    print(f'Wrote {len(rows)} tasks to {args.out}')


if __name__ == '__main__':
    main()
