from __future__ import annotations

from pathlib import Path

PROMPT_DIR = Path(__file__).resolve().parents[2] / 'prompts'

ALIASES = {
    # Backward-compatible aliases if needed.
    'python_sgp_observable': 'sgp_observable',
    'sql_observable': 'sql_sgp_observable',
    'ui_observable': 'ui_sgp_observable',
}


def load_template(strategy: str, observable_sgp: bool = False) -> str:
    name = ALIASES.get(strategy, strategy)
    if observable_sgp and strategy == 'sgp':
        name = 'sgp_observable'
    elif observable_sgp and strategy == 'sql_sgp':
        name = 'sql_sgp_observable'
    elif observable_sgp and strategy == 'ui_sgp':
        name = 'ui_sgp_observable'
    path = PROMPT_DIR / f'{name}.txt'
    if not path.exists():
        raise FileNotFoundError(f'Missing prompt template: {path}')
    return path.read_text(encoding='utf-8')


def render_prompt(strategy: str, task: dict, observable_sgp: bool = False, **extra: str) -> str:
    template = load_template(strategy, observable_sgp=observable_sgp)
    values = {
        'problem': task.get('problem') or task.get('prompt') or task.get('text') or '',
        'entry_point': task.get('entry_point') or '',
        'failed_code': extra.get('failed_code', ''),
        'failure_feedback': extra.get('failure_feedback', ''),
        'ast_plan': extra.get('ast_plan', task.get('ast_plan', '')),
        'schema': task.get('schema') or task.get('schema_text') or '',
        'question': task.get('question') or task.get('problem') or '',
        'dialect': task.get('dialect') or 'sqlite',
        'failed_sql': extra.get('failed_sql', ''),
        'requirements': task.get('requirements') or task.get('problem') or '',
        'screen_type': task.get('screen_type') or '',
    }
    values.update(extra)
    return template.format(**values)
