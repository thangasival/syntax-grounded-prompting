#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description='Deduplicate evaluation CSV by dataset + model_run_name + prompt_strategy + task_id.')
    parser.add_argument('--input', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--keep', choices=['first', 'last'], default='last')
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    before = len(df)
    subset = ['dataset', 'model_run_name', 'prompt_strategy', 'task_id']
    df = df.drop_duplicates(subset=subset, keep=args.keep)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f'Read {before} rows; wrote {len(df)} deduplicated rows to {out}')


if __name__ == '__main__':
    main()
