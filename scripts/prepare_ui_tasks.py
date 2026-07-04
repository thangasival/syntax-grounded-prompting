#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path

UI_TASKS = [
    {
        'task_id': 'ui_login_001',
        'screen_type': 'login',
        'requirements': 'Design a login screen for a logistics order portal. Users need email, password, forgot-password link, sign-in button, loading state, invalid-credentials error, and accessible labels.',
        'required_components': ['TextInput', 'PasswordInput', 'Button', 'Link', 'ErrorMessage'],
        'required_states': ['default', 'loading', 'error'],
        'required_accessibility': ['labels', 'keyboard_navigation', 'error_feedback'],
    },
    {
        'task_id': 'ui_order_review_002',
        'screen_type': 'order_review',
        'requirements': 'Design an order review screen for extracted shipment data. The screen must show pickup and delivery stops, package summary, reference numbers, edit action, submit action, validation errors, and confirmation state.',
        'required_components': ['Table', 'Card', 'Button', 'ErrorMessage', 'Modal'],
        'required_states': ['default', 'editing', 'error', 'success'],
        'required_accessibility': ['labels', 'focus_order', 'error_feedback'],
    },
    {
        'task_id': 'ui_dashboard_003',
        'screen_type': 'dashboard',
        'requirements': 'Design a shipment dashboard with search, filters, status cards, a shipment table, pagination, empty state, loading state, and error state.',
        'required_components': ['SearchInput', 'Dropdown', 'Card', 'DataTable', 'Pagination', 'Alert'],
        'required_states': ['default', 'loading', 'empty', 'error'],
        'required_accessibility': ['table_headers', 'keyboard_navigation', 'aria_labels'],
    },
    {
        'task_id': 'ui_create_order_004',
        'screen_type': 'create_order',
        'requirements': 'Design a create-order form with equipment category, pickup date, delivery date, stop address fields, package weight, hazmat checkbox, save draft, submit, required-field validation, and success message.',
        'required_components': ['Form', 'Dropdown', 'DatePicker', 'TextInput', 'Checkbox', 'Button', 'ErrorMessage'],
        'required_states': ['default', 'validation_error', 'submitting', 'success'],
        'required_accessibility': ['labels', 'required_indicators', 'error_feedback'],
    },
    {
        'task_id': 'ui_exception_queue_005',
        'screen_type': 'exception_queue',
        'requirements': 'Design an exception queue for failed AI order extraction. It must include exception cards, severity filter, assignment action, retry extraction action, audit log, resolved state, and bulk select.',
        'required_components': ['Card', 'Dropdown', 'Button', 'List', 'Checkbox', 'Alert'],
        'required_states': ['default', 'selected', 'retrying', 'resolved'],
        'required_accessibility': ['keyboard_navigation', 'status_announcements', 'labels'],
    },
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=20)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    rows = []
    for i in range(args.n):
        base = dict(UI_TASKS[i % len(UI_TASKS)])
        base['task_id'] = f"{base['task_id']}_rep{i // len(UI_TASKS) + 1}"
        base['dataset'] = 'ui_synthetic_screen_specs'
        base['task_type'] = 'ui'
        base['problem'] = base['requirements']
        rows.append(base)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print(f'Wrote {len(rows)} UI tasks to {out}')


if __name__ == '__main__':
    main()
