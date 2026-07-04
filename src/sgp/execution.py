from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def build_test_program(task: dict[str, Any], code: str) -> str:
    dataset = task.get('dataset', '').lower()
    if dataset == 'humaneval':
        test = task.get('test', '')
        entry = task.get('entry_point', '')
        return f"{code}\n\n{test}\n\ncheck({entry})\n"

    if dataset == 'mbpp':
        setup = task.get('test_setup_code') or ''
        tests = task.get('tests') or task.get('test_list') or []
        if isinstance(tests, str):
            tests_block = tests
        else:
            tests_block = '\n'.join(tests)
        return f"{setup}\n\n{code}\n\n{tests_block}\n"

    # Generic fallback: execute code only.
    return code


def run_task_tests(task: dict[str, Any], code: str, timeout_seconds: int = 5) -> dict[str, Any]:
    program = build_test_program(task, code)
    with tempfile.TemporaryDirectory() as tmpdir:
        path = Path(tmpdir) / 'candidate_test.py'
        path.write_text(program, encoding='utf-8')
        try:
            proc = subprocess.run(
                [sys.executable, str(path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_seconds,
            )
            return {
                'test_success': proc.returncode == 0,
                'return_code': proc.returncode,
                'stdout': proc.stdout[-4000:],
                'stderr': proc.stderr[-4000:],
                'timeout': False,
            }
        except subprocess.TimeoutExpired as e:
            return {
                'test_success': False,
                'return_code': None,
                'stdout': (e.stdout or '')[-4000:] if isinstance(e.stdout, str) else '',
                'stderr': (e.stderr or '')[-4000:] if isinstance(e.stderr, str) else '',
                'timeout': True,
            }
