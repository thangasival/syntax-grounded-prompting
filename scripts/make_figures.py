from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


def pct_to_float(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if text in {"—", "", "nan"}:
        return None
    if text.endswith('%'):
        return float(text[:-1])
    return float(text)


def save_bar(df, x_col, y_col, title, ylabel, out_path):
    fig, ax = plt.subplots(figsize=(9, 5))
    labels = df[x_col].astype(str).tolist()
    values = [pct_to_float(v) for v in df[y_col]]
    ax.bar(labels, values)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis='x', rotation=35)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tables-dir', default='results/tables')
    parser.add_argument('--out-dir', default='results/figures')
    args = parser.parse_args()

    tables_dir = Path(args.tables_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manuscript_figs = Path('manuscript/figures')
    manuscript_figs.mkdir(parents=True, exist_ok=True)

    first = pd.read_csv(tables_dir / 'table_1_first_pass_results.csv')
    repair = pd.read_csv(tables_dir / 'table_3_repair_results.csv')
    workflow = pd.read_csv(tables_dir / 'table_4_workflow_results.csv')

    for track in ['python', 'sql']:
        f = first[first['Track'] == track].copy()
        if not f.empty:
            path = out_dir / f'fig_first_pass_{track}.pdf'
            save_bar(f, 'Prompt strategy', 'Pass@1', f'First-pass success ({track})', 'Pass@1 (%)', path)
            save_bar(f, 'Prompt strategy', 'Pass@1', f'First-pass success ({track})', 'Pass@1 (%)', manuscript_figs / path.name)

        r = repair[repair['Track'] == track].copy()
        if not r.empty:
            path = out_dir / f'fig_repair_{track}.pdf'
            save_bar(r, 'Repair strategy', 'Repair success', f'Conditional repair success ({track})', 'Repair success (%)', path)
            save_bar(r, 'Repair strategy', 'Repair success', f'Conditional repair success ({track})', 'Repair success (%)', manuscript_figs / path.name)

        w = workflow[workflow['Track'] == track].copy()
        if not w.empty:
            path = out_dir / f'fig_workflow_{track}.pdf'
            save_bar(w, 'Workflow strategy', 'One-repair workflow', f'One-repair workflow success ({track})', 'Workflow success (%)', path)
            save_bar(w, 'Workflow strategy', 'One-repair workflow', f'One-repair workflow success ({track})', 'Workflow success (%)', manuscript_figs / path.name)

    print(f'Wrote figures to {out_dir} and {manuscript_figs}')


if __name__ == '__main__':
    main()
