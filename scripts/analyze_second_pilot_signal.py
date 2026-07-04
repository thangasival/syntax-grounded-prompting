#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


def pct(x: float) -> str:
    if pd.isna(x):
        return 'NA'
    return f'{100*x:.1f}%'


def safe_mean(s: pd.Series):
    return float(s.mean()) if len(s) else float('nan')


def main() -> None:
    parser = argparse.ArgumentParser(description='Create a decision-oriented second-pilot signal report for SGP.')
    parser.add_argument('--eval', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.eval)
    if df.empty:
        raise SystemExit('Evaluation file is empty.')

    # Normalize booleans if needed.
    for col in ['test_success', 'parse_success']:
        if col in df.columns and df[col].dtype == object:
            df[col] = df[col].astype(str).str.lower().isin(['true', '1', 'yes'])

    group_cols = ['task_type', 'dataset', 'model_run_name', 'prompt_strategy']
    summary = df.groupby(group_cols, dropna=False).agg(
        n=('task_id', 'count'),
        pass_at_1=('test_success', 'mean'),
        parse_success=('parse_success', 'mean'),
        avg_structural_conformance=('structural_conformance_score', 'mean'),
        avg_missing_nodes=('missing_required_node_count', 'mean'),
        avg_required_nodes=('required_node_count', 'mean'),
        avg_total_tokens=('total_tokens', 'mean'),
    ).reset_index()

    # Aggregate by track/prompt for readable decision.
    track_summary = df.groupby(['task_type', 'prompt_strategy'], dropna=False).agg(
        n=('task_id', 'count'),
        pass_at_1=('test_success', 'mean'),
        parse_success=('parse_success', 'mean'),
        avg_structural_conformance=('structural_conformance_score', 'mean'),
        avg_missing_nodes=('missing_required_node_count', 'mean'),
        avg_total_tokens=('total_tokens', 'mean'),
    ).reset_index()

    md = []
    md.append('# Second Pilot Signal Report\n')
    md.append('## Track-level summary\n')
    md.append(track_summary.to_markdown(index=False))
    md.append('\n\n## Dataset/model-level summary\n')
    md.append(summary.to_markdown(index=False))

    md.append('\n\n## Decision checks\n')
    for task_type in sorted(df['task_type'].dropna().unique()):
        sub = track_summary[track_summary['task_type'] == task_type]
        if sub.empty:
            continue
        md.append(f'\n### {task_type}\n')
        vals = {r['prompt_strategy']: r for _, r in sub.iterrows()}
        vanilla = next((vals[k] for k in ['vanilla', 'sql_vanilla', 'ui_vanilla'] if k in vals), None)
        sgp_obs = next((vals[k] for k in ['sgp_observable', 'sql_sgp_observable', 'ui_sgp_observable', 'sgp', 'sql_sgp'] if k in vals), None)
        if vanilla is not None and sgp_obs is not None:
            pass_delta = sgp_obs['pass_at_1'] - vanilla['pass_at_1']
            parse_delta = sgp_obs['parse_success'] - vanilla['parse_success']
            md.append(f'- SGP-like vs vanilla Pass@1 delta: {pass_delta*100:.1f} percentage points.')
            md.append(f'- SGP-like vs vanilla parse-success delta: {parse_delta*100:.1f} percentage points.')
        if sgp_obs is not None:
            md.append(f'- SGP-like structural conformance: {pct(sgp_obs.get("avg_structural_conformance"))}.')
            md.append(f'- SGP-like average missing required nodes: {sgp_obs.get("avg_missing_nodes"):.2f}.')

    md.append('\n\n## Recommendation rules\n')
    md.append('- Proceed to full JAIR-scale run if SGP-observable improves either Pass@1, structural conformance, repairability, or error-type reduction on harder tasks.\n')
    md.append('- Do not proceed if SGP only adds tokens without improving correctness, structure, or repair. Revise prompt first.\n')
    md.append('- Keep UI out of the main paper unless its structured JSON scores are cleaner than Python/SQL results.\n')

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(md), encoding='utf-8')
    print(f'Wrote signal report to {out}')


if __name__ == '__main__':
    main()
