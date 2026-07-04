from __future__ import annotations

import re
import sqlite3
from typing import Any

SQL_CLAUSES = ['SELECT', 'FROM', 'JOIN', 'WHERE', 'GROUP_BY', 'HAVING', 'ORDER_BY', 'LIMIT']
CLAUSE_PATTERNS = {
    'SELECT': r'\bselect\b',
    'FROM': r'\bfrom\b',
    'JOIN': r'\bjoin\b',
    'WHERE': r'\bwhere\b',
    'GROUP_BY': r'\bgroup\s+by\b',
    'HAVING': r'\bhaving\b',
    'ORDER_BY': r'\border\s+by\b',
    'LIMIT': r'\blimit\b',
}


def _connect_with_task_data(task: dict[str, Any]) -> sqlite3.Connection:
    conn = sqlite3.connect(':memory:')
    setup_sql = task.get('setup_sql') or ''
    if isinstance(setup_sql, list):
        setup_sql = '\n'.join(setup_sql)
    if setup_sql.strip():
        conn.executescript(setup_sql)
    return conn


def _run_query(conn: sqlite3.Connection, query: str) -> list[tuple[Any, ...]]:
    cur = conn.execute(query)
    rows = cur.fetchall()
    return [tuple(row) for row in rows]


def _normalize_rows(rows: list[tuple[Any, ...]], order_sensitive: bool) -> list[tuple[str, ...]]:
    norm = [tuple('' if v is None else str(v) for v in row) for row in rows]
    if not order_sensitive:
        norm = sorted(norm, key=repr)
    return norm


def run_sql_task(task: dict[str, Any], query: str) -> dict[str, Any]:
    if not query.strip():
        return {
            'parse_success': False,
            'test_success': False,
            'stdout': '',
            'stderr': 'empty_sql_output',
            'candidate_rows': None,
            'expected_rows': None,
        }
    try:
        conn = _connect_with_task_data(task)
        expected_sql = task.get('gold_sql') or task.get('expected_sql') or ''
        order_sensitive = bool(task.get('order_sensitive', False))
        candidate_rows = _run_query(conn, query)
        expected_rows = _run_query(conn, expected_sql) if expected_sql else []
        cand_norm = _normalize_rows(candidate_rows, order_sensitive)
        exp_norm = _normalize_rows(expected_rows, order_sensitive)
        ok = cand_norm == exp_norm if expected_sql else True
        return {
            'parse_success': True,
            'test_success': ok,
            'stdout': f'candidate_rows={candidate_rows}; expected_rows={expected_rows}',
            'stderr': '' if ok else 'result_mismatch',
            'candidate_rows': candidate_rows,
            'expected_rows': expected_rows,
        }
    except sqlite3.Error as exc:
        return {
            'parse_success': False,
            'test_success': False,
            'stdout': '',
            'stderr': f'sqlite_error: {exc}',
            'candidate_rows': None,
            'expected_rows': None,
        }


def required_clauses_from_plan(plan: str) -> set[str]:
    if not plan:
        return set()
    return {clause for clause in SQL_CLAUSES if re.search(rf'\b{clause}\b', plan, flags=re.IGNORECASE)}


def generated_clauses(query: str) -> set[str]:
    return {name for name, pattern in CLAUSE_PATTERNS.items() if re.search(pattern, query, flags=re.IGNORECASE)}


def sql_structural_conformance(query: str, plan: str) -> dict[str, Any]:
    required = required_clauses_from_plan(plan)
    generated = generated_clauses(query)
    missing = sorted(required - generated)
    extra = sorted(generated - required) if required else []
    score = None
    if required:
        score = (len(required) - len(missing)) / len(required)
    return {
        'required_nodes': sorted(required),
        'generated_vocab_nodes': sorted(generated),
        'missing_required_nodes': missing,
        'extra_vocab_nodes': extra,
        'structural_conformance_score': score,
    }


def classify_sql_error(query: str, result: dict[str, Any]) -> str:
    if not query.strip():
        return 'empty_output'
    if result.get('test_success'):
        return 'pass'
    stderr = (result.get('stderr') or '').lower()
    if 'no such table' in stderr:
        return 'table_hallucination'
    if 'no such column' in stderr:
        return 'column_hallucination'
    if 'syntax error' in stderr or not result.get('parse_success'):
        return 'sql_syntax_error'
    if 'ambiguous column' in stderr:
        return 'join_or_column_ambiguity'
    if 'misuse of aggregate' in stderr:
        return 'aggregation_error'
    if 'result_mismatch' in stderr:
        return 'semantic_result_mismatch'
    return 'sql_execution_error'
