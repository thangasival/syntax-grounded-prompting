#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from scipy.stats import chi2_contingency


def rate(series: pd.Series) -> float:
    return float(series.mean()) if len(series) else 0.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--eval', required=True)
    parser.add_argument('--out-md', required=True)
    parser.add_argument('--out-csv', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.eval)
    if df.empty:
        raise SystemExit('Evaluation file is empty.')

    summary = (
        df.groupby(['dataset', 'model_run_name', 'model_id', 'prompt_strategy'], dropna=False)
          .agg(
              n=('task_id', 'count'),
              pass_at_1=('test_success', 'mean'),
              parse_success_rate=('parse_success', 'mean'),
              timeout_rate=('timeout', 'mean'),
              avg_latency_seconds=('latency_seconds', 'mean'),
              avg_structural_conformance=('structural_conformance_score', 'mean'),
          )
          .reset_index()
    )
    summary['pass_at_1_pct'] = (summary['pass_at_1'] * 100).round(2)
    summary['parse_success_pct'] = (summary['parse_success_rate'] * 100).round(2)
    summary['timeout_pct'] = (summary['timeout_rate'] * 100).round(2)

    out_csv = Path(args.out_csv)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_csv, index=False)

    error_table = (
        df.groupby(['prompt_strategy', 'error_type'])
          .size()
          .reset_index(name='count')
          .sort_values(['prompt_strategy', 'count'], ascending=[True, False])
    )

    md = []
    md.append('# Pilot Summary\n')
    md.append('## Overall grouped results\n')
    md.append(summary.to_markdown(index=False))
    md.append('\n\n## Error taxonomy counts\n')
    md.append(error_table.to_markdown(index=False))
    md.append('\n\n## Quick interpretation checklist\n')
    md.append('- Check whether SGP improves parse_success_rate over vanilla.\n')
    md.append('- Check whether SGP improves pass_at_1 over vanilla, structured_cot, and self_planning.\n')
    md.append('- Check whether SGP introduces unacceptable latency or token overhead.\n')
    md.append('- Check whether SGP failures shift from syntax/runtime errors to logic errors.\n')
    md.append('- If SGP has no measurable signal, revise the SGP prompt before the full run.\n')

    out_md = Path(args.out_md)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text('\n'.join(md), encoding='utf-8')
    print(f'Wrote {out_csv} and {out_md}')


if __name__ == '__main__':
    main()
