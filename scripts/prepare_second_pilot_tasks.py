#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

# Reuse existing loaders from prepare_tasks.py
from prepare_tasks import load_humaneval, load_mbpp, write_jsonl

COMPLEXITY_TERMS = {
    'loop': 2, 'loops': 2, 'iterate': 2, 'iteration': 2,
    'nested': 3, 'matrix': 3, 'grid': 3, 'tree': 4, 'graph': 4,
    'recursive': 4, 'recursion': 4, 'dynamic': 4, 'memo': 4,
    'sort': 2, 'sorted': 2, 'search': 2, 'binary': 3,
    'dictionary': 2, 'dict': 2, 'set': 1, 'list': 1,
    'string': 1, 'substring': 2, 'palindrome': 2,
    'prime': 2, 'factor': 2, 'combinations': 3, 'permutation': 3,
    'edge case': 3, 'empty': 1, 'duplicate': 2,
}


def infer_tests(task: dict[str, Any]) -> list[str]:
    tests = task.get('tests') or task.get('test_list') or []
    if isinstance(tests, str):
        return [tests]
    if task.get('test'):
        return [task['test']]
    return list(tests or [])


def complexity_score(task: dict[str, Any]) -> tuple[int, list[str]]:
    text = ' '.join(str(task.get(k, '')) for k in ['problem', 'prompt', 'entry_point']).lower()
    tests = infer_tests(task)
    features: list[str] = []
    score = 0
    for term, weight in COMPLEXITY_TERMS.items():
        if re.search(r'\b' + re.escape(term) + r'\b', text):
            score += weight
            features.append(term)
    if len(text) > 500:
        score += 2
        features.append('long_prompt')
    elif len(text) > 250:
        score += 1
        features.append('medium_prompt')
    if len(tests) >= 5:
        score += 2
        features.append('many_tests')
    elif len(tests) >= 3:
        score += 1
        features.append('several_tests')
    if any('==' in t and any(ch in t for ch in '[]{}') for t in tests):
        score += 1
        features.append('structured_expected_output')
    return score, features


def unique_by_task_id(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen = set()
    out = []
    for r in rows:
        key = r.get('task_id')
        if key not in seen:
            out.append(r)
            seen.add(key)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description='Prepare a harder second-pilot Python task set for SGP observability testing.')
    parser.add_argument('--humaneval-pool', type=int, default=164, help='Number of HumanEval tasks to load before scoring.')
    parser.add_argument('--mbpp-pool', type=int, default=257, help='Number of MBPP tasks to load before scoring.')
    parser.add_argument('--humaneval-select', type=int, default=10, help='Hard HumanEval tasks to select.')
    parser.add_argument('--mbpp-select', type=int, default=20, help='Hard MBPP tasks to select.')
    parser.add_argument('--exclude-task-file', default='', help='Optional JSONL task file to exclude previously used task_ids.')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    excluded = set()
    if args.exclude_task_file:
        p = Path(args.exclude_task_file)
        if p.exists():
            for line in p.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    excluded.add(json.loads(line)['task_id'])

    rows: list[dict[str, Any]] = []
    if args.humaneval_select:
        he = [r for r in load_humaneval(args.humaneval_pool) if r.get('task_id') not in excluded]
        scored = []
        for r in he:
            score, features = complexity_score(r)
            r['difficulty_score'] = score
            r['difficulty_features'] = features
            scored.append(r)
        rows.extend(sorted(scored, key=lambda x: (x['difficulty_score'], x.get('task_id','')), reverse=True)[:args.humaneval_select])

    if args.mbpp_select:
        mb = [r for r in load_mbpp(args.mbpp_pool) if r.get('task_id') not in excluded]
        scored = []
        for r in mb:
            score, features = complexity_score(r)
            r['difficulty_score'] = score
            r['difficulty_features'] = features
            scored.append(r)
        rows.extend(sorted(scored, key=lambda x: (x['difficulty_score'], x.get('task_id','')), reverse=True)[:args.mbpp_select])

    rows = unique_by_task_id(rows)
    write_jsonl(Path(args.out), rows)
    print(f'Wrote {len(rows)} harder Python tasks to {args.out}')
    print('Top task difficulty scores:')
    for r in sorted(rows, key=lambda x: x.get('difficulty_score',0), reverse=True)[:10]:
        print(f"  {r.get('task_id')}: score={r.get('difficulty_score')} features={','.join(r.get('difficulty_features', []))}")


if __name__ == '__main__':
    main()
