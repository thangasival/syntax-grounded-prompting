from __future__ import annotations

import ast
import re
from collections import Counter
from typing import Any

VOCAB = {
    'FunctionDef', 'arguments', 'Assign', 'If', 'For', 'While', 'Return', 'Call',
    'Compare', 'BoolOp', 'BinOp', 'List', 'Dict', 'Subscript', 'Try', 'Raise'
}


def parse_ast(code: str) -> ast.AST | None:
    try:
        return ast.parse(code)
    except SyntaxError:
        return None


def ast_node_counts(code: str) -> dict[str, int]:
    tree = parse_ast(code)
    if tree is None:
        return {}
    counts: Counter[str] = Counter(type(node).__name__ for node in ast.walk(tree))
    return dict(counts)


def ast_node_set(code: str) -> set[str]:
    return set(ast_node_counts(code).keys())


def parse_success(code: str) -> bool:
    return parse_ast(code) is not None


def required_nodes_from_plan(plan: str) -> set[str]:
    if not plan:
        return set()
    found = set(re.findall(r'\b[A-Za-z_][A-Za-z0-9_]*\b', plan))
    return found & VOCAB


def structural_conformance(code: str, plan: str) -> dict[str, Any]:
    required = required_nodes_from_plan(plan)
    generated = ast_node_set(code)
    missing = sorted(required - generated)
    extra = sorted((generated & VOCAB) - required) if required else []
    score = None
    if required:
        score = (len(required) - len(missing)) / len(required)
    return {
        'required_nodes': sorted(required),
        'generated_vocab_nodes': sorted(generated & VOCAB),
        'missing_required_nodes': missing,
        'extra_vocab_nodes': extra,
        'structural_conformance_score': score,
    }
