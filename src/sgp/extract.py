from __future__ import annotations

import re
from typing import Iterable

# Fenced-block extractor that consumes the *entire* language label.
# This prevents the old bug where ```sqlite was partially interpreted as ```sql,
# leaving a stray leading "ite" in the extracted SQL.
_FENCE_RE = re.compile(
    r"```[ \t]*(?P<label>[A-Za-z0-9_+.-]*)[^\n\r]*\r?\n(?P<body>.*?)(?:\r?\n```|```|\Z)",
    re.DOTALL,
)

_PYTHON_LABELS = {"", "python", "py", "python3"}
_SQL_LABELS = {"", "sql", "sqlite", "mysql", "postgres", "postgresql", "tsql", "mssql"}


def _normalise_label(label: str | None) -> str:
    return (label or "").strip().lower()


def _fenced_blocks(text: str, allowed_labels: Iterable[str]) -> list[str]:
    """Return fenced code bodies whose language label is allowed.

    The regex intentionally consumes the full fence label. For SQL, this means
    ```sqlite is treated as SQLite rather than as ```sql plus a stray "ite".
    It also tolerates an unclosed final fence by capturing until end-of-text.
    """
    allowed = {x.lower() for x in allowed_labels}
    blocks: list[str] = []
    for match in _FENCE_RE.finditer(text or ""):
        label = _normalise_label(match.group("label"))
        if label in allowed:
            blocks.append(match.group("body").strip())
    return blocks


def _strip_leading_fence_or_label(text: str, allowed_labels: Iterable[str]) -> str:
    """Remove a leading Markdown fence wrapper or accidental language label.

    This handles partial outputs such as:
      ```sqlite\nSELECT ...
    and accidental remnants such as:
      sqlite\nSELECT ...
    """
    if not text:
        return ""
    allowed = {x.lower() for x in allowed_labels if x}
    cleaned = text.strip()

    # Leading opening fence, optionally with a label, even if closing fence is absent.
    cleaned = re.sub(r"^```[ \t]*(?:[A-Za-z0-9_+.-]+)?[^\n\r]*\r?\n", "", cleaned).strip()
    cleaned = re.sub(r"\r?\n```\s*$", "", cleaned).strip()
    cleaned = cleaned.strip("`").strip()

    # Defensive cleanup for a language label left as the first line.
    lines = cleaned.splitlines()
    if len(lines) > 1 and lines[0].strip().lower() in allowed:
        cleaned = "\n".join(lines[1:]).strip()

    return cleaned


def _remove_common_prefixes(text: str, prefixes: list[str]) -> str:
    cleaned = text.strip()
    for pattern in prefixes:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned


def extract_code(text: str) -> str:
    """Extract executable Python code from a model response.

    Handles fenced code blocks, SGP observable output with CODE:, raw code,
    and malformed/unclosed fences. The function prefers the last Python-like
    fenced block because models often explain first and put final code last.
    """
    if not text:
        return ""

    blocks = _fenced_blocks(text, _PYTHON_LABELS)
    if blocks:
        return _strip_leading_fence_or_label(blocks[-1], _PYTHON_LABELS)

    if "CODE:" in text:
        tail = text.split("CODE:", 1)[1]
        # The CODE section itself may contain an unclosed fence.
        blocks = _fenced_blocks(tail, _PYTHON_LABELS)
        if blocks:
            return _strip_leading_fence_or_label(blocks[-1], _PYTHON_LABELS)
        return _strip_leading_fence_or_label(tail, _PYTHON_LABELS)

    cleaned = _strip_leading_fence_or_label(text, _PYTHON_LABELS)
    cleaned = _remove_common_prefixes(
        cleaned,
        [
            r"^Here is the code:\s*",
            r"^Final code:\s*",
            r"^Solution:\s*",
        ],
    )
    return cleaned.strip()


def extract_ast_plan(text: str) -> str:
    if not text or "AST_PLAN:" not in text:
        return ""
    tail = text.split("AST_PLAN:", 1)[1]
    if "CODE:" in tail:
        return tail.split("CODE:", 1)[0].strip()
    return tail.strip()


def extract_sql(text: str) -> str:
    """Extract one SQL query from a model response.

    Handles SQL/SQLite/MySQL/Postgres fenced blocks, SGP observable SQL: section,
    unclosed fences, and raw SQL. The extractor keeps the first semicolon-
    terminated statement when extra prose follows.
    """
    if not text:
        return ""

    blocks = _fenced_blocks(text, _SQL_LABELS)
    if blocks:
        candidate = _strip_leading_fence_or_label(blocks[-1], _SQL_LABELS)
        return _first_sql_statement(candidate)

    if "SQL:" in text:
        tail = text.split("SQL:", 1)[1].strip()
    else:
        tail = text.strip()

    # Drop plan text if the model ignored or duplicated the two-section format.
    if "SQL_PLAN:" in tail and "SQL:" in tail:
        tail = tail.split("SQL:", 1)[1].strip()

    tail = _strip_leading_fence_or_label(tail, _SQL_LABELS)
    tail = _remove_common_prefixes(
        tail,
        [
            r"^Here is the SQL query:\s*",
            r"^Final SQL:\s*",
            r"^SQL query:\s*",
            r"^Query:\s*",
        ],
    )
    return _first_sql_statement(tail)


def _first_sql_statement(text: str) -> str:
    cleaned = _strip_leading_fence_or_label(text, _SQL_LABELS).strip()
    if not cleaned:
        return ""

    # Remove any remaining trailing fence fragments.
    cleaned = re.sub(r"\r?\n```\s*$", "", cleaned).strip()

    # If the model prefixes prose before SELECT/WITH, start at the first query token.
    match = re.search(r"\b(with|select)\b", cleaned, flags=re.IGNORECASE)
    if match:
        cleaned = cleaned[match.start():].strip()

    semi = cleaned.find(";")
    if semi != -1:
        cleaned = cleaned[: semi + 1]
    else:
        cleaned = cleaned.rstrip() + ";"
    return cleaned.strip()


def extract_sql_plan(text: str) -> str:
    if not text or "SQL_PLAN:" not in text:
        return ""
    tail = text.split("SQL_PLAN:", 1)[1]
    if "SQL:" in tail:
        return tail.split("SQL:", 1)[0].strip()
    return tail.strip()
