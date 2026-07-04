#!/usr/bin/env python
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--inputs', nargs='+', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    frames = []
    for p in args.inputs:
        path = Path(p)
        if not path.exists():
            raise SystemExit(f'Missing input file: {path}')
        df = pd.read_csv(path)
        df['source_file'] = str(path)
        frames.append(df)
    merged = pd.concat(frames, ignore_index=True, sort=False)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(out, index=False)
    print(f'Wrote merged evaluation results to {out} with {len(merged)} rows')


if __name__ == '__main__':
    main()
