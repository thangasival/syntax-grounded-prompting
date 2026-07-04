#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description='Deduplicate generation JSONL by dataset + model_run_name + prompt_strategy + task_id.')
    parser.add_argument('--input', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--keep', choices=['first', 'last'], default='last')
    args = parser.parse_args()

    rows = []
    for line in Path(args.input).read_text(encoding='utf-8').splitlines():
        if line.strip():
            rows.append(json.loads(line))

    keyed = {}
    order = []
    for row in rows:
        key = (row.get('dataset'), row.get('model_run_name'), row.get('prompt_strategy'), row.get('task_id'))
        if key not in keyed:
            order.append(key)
            keyed[key] = row
        elif args.keep == 'last':
            keyed[key] = row

    out_rows = [keyed[k] for k in order]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        for row in out_rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print(f'Read {len(rows)} rows; wrote {len(out_rows)} deduplicated rows to {out}')


if __name__ == '__main__':
    main()
