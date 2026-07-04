#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--summary', required=True)
    parser.add_argument('--eval', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    summary = pd.read_csv(args.summary)
    df = pd.read_csv(args.eval)

    best = summary.sort_values('pass_at_1', ascending=False).head(10)
    errors = df.groupby(['prompt_strategy', 'error_type']).size().reset_index(name='count')

    lines = []
    lines.append('# SGP Pilot Report\n')
    lines.append('## Purpose\n')
    lines.append('This pilot tests whether Syntax-Grounded Prompting (SGP) produces measurable differences before running the full JAIR-scale experiment.\n')
    lines.append('## Best grouped results\n')
    lines.append(best.to_markdown(index=False))
    lines.append('\n## Error distribution\n')
    lines.append(errors.to_markdown(index=False))
    lines.append('\n## Decision rule\n')
    lines.append('Proceed to full run only if at least one of the following holds:\n')
    lines.append('1. SGP improves syntax validity over vanilla.\n')
    lines.append('2. SGP improves Pass@1 over vanilla or structured CoT on at least one model/dataset.\n')
    lines.append('3. SGP shifts failures from syntax/runtime errors toward logic-only failures.\n')
    lines.append('4. SGP provides better repair readiness or structural conformance.\n')
    lines.append('\nIf none hold, revise the SGP prompt and rerun the pilot.\n')

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines), encoding='utf-8')
    print(f'Wrote pilot report to {out}')


if __name__ == '__main__':
    main()
