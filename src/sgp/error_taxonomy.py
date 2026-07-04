from __future__ import annotations

import ast
import re


def classify_error(code: str, parse_ok: bool, test_result: dict, entry_point: str | None = None) -> str:
    if not code.strip():
        return 'empty_output'

    if not parse_ok:
        return 'syntax_error'

    if entry_point and f'def {entry_point}' not in code:
        return 'signature_or_entry_point_mismatch'

    stderr = (test_result.get('stderr') or '').lower()
    stdout = (test_result.get('stdout') or '').lower()

    if test_result.get('timeout'):
        return 'timeout_or_infinite_loop'

    if test_result.get('test_success'):
        return 'pass'

    if 'nameerror' in stderr or 'is not defined' in stderr:
        return 'reference_hallucination'

    if 'modulenotfounderror' in stderr or 'importerror' in stderr:
        return 'api_or_import_hallucination'

    if 'attributeerror' in stderr or 'typeerror' in stderr:
        return 'api_or_type_misuse'

    if 'assertionerror' in stderr:
        return 'logic_error'

    if 'recursionerror' in stderr:
        return 'recursion_error'

    if 'runtimeerror' in stderr or 'exception' in stderr or 'traceback' in stderr:
        return 'runtime_exception'

    return 'unit_test_failure'
