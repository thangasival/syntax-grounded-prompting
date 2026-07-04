from __future__ import annotations

import json
import re
from typing import Any

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_ui_spec(text: str) -> tuple[dict[str, Any] | None, str]:
    """Extract a JSON UI specification from a model response."""
    if not text:
        return None, ''
    candidate = text
    if 'UI_SPEC:' in candidate:
        candidate = candidate.split('UI_SPEC:', 1)[1]
    matches = _JSON_FENCE_RE.findall(candidate)
    if matches:
        candidate = matches[-1]
    candidate = candidate.strip().strip('`').strip()

    # Try direct JSON parse first.
    try:
        obj = json.loads(candidate)
        if isinstance(obj, dict):
            return obj, candidate
    except Exception:
        pass

    # Try to recover the first object-looking substring.
    start = candidate.find('{')
    end = candidate.rfind('}')
    if start != -1 and end != -1 and end > start:
        fragment = candidate[start:end + 1]
        try:
            obj = json.loads(fragment)
            if isinstance(obj, dict):
                return obj, fragment
        except Exception:
            return None, fragment
    return None, candidate


def extract_screen_tree(text: str) -> str:
    if not text or 'SCREEN_TREE:' not in text:
        return ''
    tail = text.split('SCREEN_TREE:', 1)[1]
    if 'UI_SPEC:' in tail:
        return tail.split('UI_SPEC:', 1)[0].strip()
    return tail.strip()


def _norm(value: str) -> str:
    return re.sub(r'[^a-z0-9]+', ' ', value.lower()).strip()


def _contains_required(blob: str, item: str) -> bool:
    item_norm = _norm(item)
    blob_norm = _norm(blob)
    if item_norm in blob_norm:
        return True
    # Allow common component synonyms.
    synonyms = {
        'passwordinput': ['password input', 'password field', 'password'],
        'textinput': ['text input', 'input field', 'text field'],
        'errormessage': ['error message', 'error state', 'validation error', 'alert'],
        'primarybutton': ['primary button', 'submit button', 'button'],
        'datatable': ['data table', 'table', 'grid'],
        'dropdown': ['dropdown', 'select', 'combobox'],
        'datepicker': ['date picker', 'date input', 'calendar'],
    }
    key = item.replace(' ', '').lower()
    for phrase in synonyms.get(key, []):
        if phrase in blob_norm:
            return True
    return False


def coverage(required: list[str], obj: dict[str, Any] | None) -> tuple[float, list[str], list[str]]:
    if not required:
        return 1.0, [], []
    blob = json.dumps(obj or {}, sort_keys=True).lower()
    found = [x for x in required if _contains_required(blob, x)]
    missing = [x for x in required if x not in found]
    return len(found) / len(required), found, missing


def evaluate_ui_task(task: dict[str, Any], raw_output: str) -> dict[str, Any]:
    obj, raw_json = extract_ui_spec(raw_output)
    parse_ok = obj is not None
    required_components = task.get('required_components') or []
    required_states = task.get('required_states') or []
    required_accessibility = task.get('required_accessibility') or []
    component_score, found_components, missing_components = coverage(required_components, obj)
    state_score, found_states, missing_states = coverage(required_states, obj)
    accessibility_score, found_accessibility, missing_accessibility = coverage(required_accessibility, obj)

    structural_score = round((0.55 * component_score) + (0.25 * state_score) + (0.20 * accessibility_score), 4)
    success = bool(parse_ok and component_score >= 0.75 and state_score >= 0.50 and accessibility_score >= 0.50)

    if not parse_ok:
        error_type = 'ui_json_parse_error'
    elif component_score < 0.75:
        error_type = 'ui_component_coverage_failure'
    elif state_score < 0.50:
        error_type = 'ui_state_coverage_failure'
    elif accessibility_score < 0.50:
        error_type = 'ui_accessibility_failure'
    else:
        error_type = 'pass'

    return {
        'parse_success': parse_ok,
        'test_success': success,
        'error_type': error_type,
        'raw_json': raw_json,
        'screen_tree': extract_screen_tree(raw_output),
        'component_score': component_score,
        'state_score': state_score,
        'accessibility_score': accessibility_score,
        'structural_conformance_score': structural_score,
        'required_nodes': required_components + required_states + required_accessibility,
        'generated_vocab_nodes': found_components + found_states + found_accessibility,
        'missing_required_nodes': missing_components + missing_states + missing_accessibility,
        'stdout': json.dumps({
            'component_score': component_score,
            'state_score': state_score,
            'accessibility_score': accessibility_score,
        }, sort_keys=True),
        'stderr': '' if parse_ok else 'Could not parse valid JSON UI specification',
    }
