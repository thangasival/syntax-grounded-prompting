#!/usr/bin/env python
from __future__ import annotations

import argparse
import json
from pathlib import Path


def base_setup() -> str:
    return """
CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY,
  customer_name TEXT,
  city TEXT,
  segment TEXT
);
CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY,
  customer_id INTEGER,
  order_date TEXT,
  status TEXT,
  total_amount REAL,
  FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
);
CREATE TABLE order_items (
  item_id INTEGER PRIMARY KEY,
  order_id INTEGER,
  product_id INTEGER,
  quantity INTEGER,
  unit_price REAL,
  FOREIGN KEY(order_id) REFERENCES orders(order_id),
  FOREIGN KEY(product_id) REFERENCES products(product_id)
);
CREATE TABLE products (
  product_id INTEGER PRIMARY KEY,
  product_name TEXT,
  category TEXT
);

INSERT INTO customers VALUES
(1, 'Acme Corp', 'Oakland', 'Enterprise'),
(2, 'Blue Retail', 'Seattle', 'SMB'),
(3, 'Cedar Foods', 'Oakland', 'SMB'),
(4, 'Delta Health', 'Boston', 'Enterprise');
INSERT INTO products VALUES
(10, 'Widget A', 'Hardware'),
(11, 'Widget B', 'Hardware'),
(12, 'Service Plan', 'Service'),
(13, 'Analytics Pack', 'Software');
INSERT INTO orders VALUES
(100, 1, '2026-01-05', 'shipped', 1200.00),
(101, 1, '2026-01-20', 'cancelled', 500.00),
(102, 2, '2026-02-02', 'shipped', 300.00),
(103, 3, '2026-02-10', 'processing', 750.00),
(104, 4, '2026-03-01', 'shipped', 2500.00),
(105, 3, '2026-03-12', 'shipped', 900.00);
INSERT INTO order_items VALUES
(1, 100, 10, 2, 400.00),
(2, 100, 12, 1, 400.00),
(3, 101, 11, 1, 500.00),
(4, 102, 10, 1, 300.00),
(5, 103, 13, 3, 250.00),
(6, 104, 13, 5, 500.00),
(7, 105, 11, 2, 450.00);
""".strip()


def schema_text() -> str:
    return """
customers(customer_id, customer_name, city, segment)
orders(order_id, customer_id, order_date, status, total_amount)
order_items(item_id, order_id, product_id, quantity, unit_price)
products(product_id, product_name, category)
""".strip()


def make_tasks() -> list[dict]:
    setup = base_setup()
    schema = schema_text()
    raw = [
        ('sql_001', 'List the names of all customers in Oakland.', "SELECT customer_name FROM customers WHERE city = 'Oakland';", False),
        ('sql_002', 'How many shipped orders are there?', "SELECT COUNT(*) FROM orders WHERE status = 'shipped';", False),
        ('sql_003', 'Show customer names and total order amounts for shipped orders.', "SELECT c.customer_name, o.total_amount FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'shipped';", False),
        ('sql_004', 'What is the total shipped order amount by customer segment?', "SELECT c.segment, SUM(o.total_amount) FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'shipped' GROUP BY c.segment;", False),
        ('sql_005', 'Which product categories have total quantity greater than 2?', "SELECT p.category FROM products p JOIN order_items oi ON p.product_id = oi.product_id GROUP BY p.category HAVING SUM(oi.quantity) > 2;", False),
        ('sql_006', 'List shipped orders from March 2026 ordered by total amount descending.', "SELECT order_id, total_amount FROM orders WHERE status = 'shipped' AND order_date >= '2026-03-01' AND order_date < '2026-04-01' ORDER BY total_amount DESC;", True),
        ('sql_007', 'Find the customer with the highest shipped order total.', "SELECT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'shipped' ORDER BY o.total_amount DESC LIMIT 1;", True),
        ('sql_008', 'Return each city and the number of customers in that city.', "SELECT city, COUNT(*) FROM customers GROUP BY city;", False),
        ('sql_009', 'Show product names purchased in order 100.', "SELECT p.product_name FROM products p JOIN order_items oi ON p.product_id = oi.product_id WHERE oi.order_id = 100;", False),
        ('sql_010', 'Find customers who have at least one cancelled order.', "SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'cancelled';", False),
        ('sql_011', 'Calculate the average shipped order amount.', "SELECT AVG(total_amount) FROM orders WHERE status = 'shipped';", False),
        ('sql_012', 'List order IDs where any item has quantity greater than 2.', "SELECT DISTINCT order_id FROM order_items WHERE quantity > 2;", False),
        ('sql_013', 'Show each customer name and number of orders, including customers with zero orders.', "SELECT c.customer_name, COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id, c.customer_name;", False),
        ('sql_014', 'Which software products were included in shipped orders?', "SELECT DISTINCT p.product_name FROM products p JOIN order_items oi ON p.product_id = oi.product_id JOIN orders o ON oi.order_id = o.order_id WHERE p.category = 'Software' AND o.status = 'shipped';", False),
        ('sql_015', 'Return the total revenue by product category for shipped orders only.', "SELECT p.category, SUM(oi.quantity * oi.unit_price) FROM products p JOIN order_items oi ON p.product_id = oi.product_id JOIN orders o ON oi.order_id = o.order_id WHERE o.status = 'shipped' GROUP BY p.category;", False),
        ('sql_016', 'List customers whose shipped order total amount is above 800.', "SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = 'shipped' AND o.total_amount > 800;", False),
        ('sql_017', 'Find the earliest order date for each customer with at least one order.', "SELECT c.customer_name, MIN(o.order_date) FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id, c.customer_name;", False),
        ('sql_018', 'Show the top two shipped orders by amount.', "SELECT order_id, total_amount FROM orders WHERE status = 'shipped' ORDER BY total_amount DESC LIMIT 2;", True),
        ('sql_019', 'Count distinct products sold in shipped orders.', "SELECT COUNT(DISTINCT oi.product_id) FROM order_items oi JOIN orders o ON oi.order_id = o.order_id WHERE o.status = 'shipped';", False),
        ('sql_020', 'List enterprise customers with shipped orders.', "SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE c.segment = 'Enterprise' AND o.status = 'shipped';", False),
    ]
    tasks = []
    for task_id, question, gold, order_sensitive in raw:
        tasks.append({
            'task_id': task_id,
            'dataset': 'sql_synthetic',
            'task_type': 'sql',
            'dialect': 'sqlite',
            'schema': schema,
            'question': question,
            'problem': question,
            'setup_sql': setup,
            'gold_sql': gold,
            'order_sensitive': order_sensitive,
        })
    return tasks


def generate_synthetic_tasks() -> list[dict]:
    """Programmatically extend the hand-written catalog with templated (question, gold_sql)
    pairs over the same fixture schema/data. Each template substitutes the same parameter into
    both the NL question and the SQL, so correctness follows from construction rather than
    needing to hand-verify each generated pair."""
    cities = ['Oakland', 'Seattle', 'Boston']
    segments = ['Enterprise', 'SMB']
    statuses = ['shipped', 'cancelled', 'processing']
    categories = ['Hardware', 'Service', 'Software']
    order_ids = [100, 101, 102, 103, 104, 105]
    qty_thresholds = [1, 2, 3, 4]
    amount_thresholds = [200, 300, 500, 800, 1000, 1500, 2000]
    price_thresholds = [50, 100, 200, 300, 400, 500]
    top_ks = [1, 2, 3]
    dates = ['2026-01-01', '2026-02-01', '2026-03-01']
    order_counts = [0, 1]

    raw: list[tuple[str, str, bool]] = []

    for city in cities:
        raw.append((
            f"List the names of all customers in {city}.",
            f"SELECT customer_name FROM customers WHERE city = '{city}';",
            False,
        ))
    for segment in segments:
        raw.append((
            f"List the names of all customers in the {segment} segment.",
            f"SELECT customer_name FROM customers WHERE segment = '{segment}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"How many {status} orders are there?",
            f"SELECT COUNT(*) FROM orders WHERE status = '{status}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"What is the total amount of {status} orders?",
            f"SELECT SUM(total_amount) FROM orders WHERE status = '{status}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"What is the average amount of {status} orders?",
            f"SELECT AVG(total_amount) FROM orders WHERE status = '{status}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"Show customer names and total order amounts for {status} orders.",
            f"SELECT c.customer_name, o.total_amount FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = '{status}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"What is the total {status} order amount by customer segment?",
            f"SELECT c.segment, SUM(o.total_amount) FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = '{status}' GROUP BY c.segment;",
            False,
        ))
    for n in qty_thresholds:
        raw.append((
            f"Which product categories have total quantity greater than {n}?",
            f"SELECT p.category FROM products p JOIN order_items oi ON p.product_id = oi.product_id GROUP BY p.category HAVING SUM(oi.quantity) > {n};",
            False,
        ))
    for status in statuses:
        raw.append((
            f"List {status} orders ordered by total amount descending.",
            f"SELECT order_id, total_amount FROM orders WHERE status = '{status}' ORDER BY total_amount DESC;",
            True,
        ))
    for status in statuses:
        raw.append((
            f"Find the customer with the highest {status} order total.",
            f"SELECT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = '{status}' ORDER BY o.total_amount DESC LIMIT 1;",
            True,
        ))
    raw.append((
        "Return each segment and the number of customers in that segment.",
        "SELECT segment, COUNT(*) FROM customers GROUP BY segment;",
        False,
    ))
    for order_id in order_ids:
        raw.append((
            f"Show product names purchased in order {order_id}.",
            f"SELECT p.product_name FROM products p JOIN order_items oi ON p.product_id = oi.product_id WHERE oi.order_id = {order_id};",
            False,
        ))
    for status in statuses:
        raw.append((
            f"Find customers who have at least one {status} order.",
            f"SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = '{status}';",
            False,
        ))
    for n in qty_thresholds:
        raw.append((
            f"List order IDs where any item has quantity greater than {n}.",
            f"SELECT DISTINCT order_id FROM order_items WHERE quantity > {n};",
            False,
        ))
    for category in categories:
        for status in statuses:
            raw.append((
                f"Which {category} products were included in {status} orders?",
                f"SELECT DISTINCT p.product_name FROM products p JOIN order_items oi ON p.product_id = oi.product_id JOIN orders o ON oi.order_id = o.order_id WHERE p.category = '{category}' AND o.status = '{status}';",
                False,
            ))
    for status in statuses:
        raw.append((
            f"Return the total revenue by product category for {status} orders only.",
            f"SELECT p.category, SUM(oi.quantity * oi.unit_price) FROM products p JOIN order_items oi ON p.product_id = oi.product_id JOIN orders o ON oi.order_id = o.order_id WHERE o.status = '{status}' GROUP BY p.category;",
            False,
        ))
    for status in statuses:
        for amount in amount_thresholds:
            raw.append((
                f"List customers whose {status} order total amount is above {amount}.",
                f"SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE o.status = '{status}' AND o.total_amount > {amount};",
                False,
            ))
    raw.append((
        "Find the latest order date for each customer with at least one order.",
        "SELECT c.customer_name, MAX(o.order_date) FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id, c.customer_name;",
        False,
    ))
    for status in statuses:
        for k in top_ks:
            raw.append((
                f"Show the top {k} {status} orders by amount.",
                f"SELECT order_id, total_amount FROM orders WHERE status = '{status}' ORDER BY total_amount DESC LIMIT {k};",
                True,
            ))
    for status in statuses:
        raw.append((
            f"Count distinct products sold in {status} orders.",
            f"SELECT COUNT(DISTINCT oi.product_id) FROM order_items oi JOIN orders o ON oi.order_id = o.order_id WHERE o.status = '{status}';",
            False,
        ))
    for segment in segments:
        for status in statuses:
            raw.append((
                f"List {segment} customers with {status} orders.",
                f"SELECT DISTINCT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id WHERE c.segment = '{segment}' AND o.status = '{status}';",
                False,
            ))
    for n in order_counts:
        raw.append((
            f"List the names of customers with more than {n} orders.",
            f"SELECT c.customer_name FROM customers c JOIN orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id, c.customer_name HAVING COUNT(o.order_id) > {n};",
            False,
        ))
    for category in categories:
        raw.append((
            f"List all product names in the {category} category.",
            f"SELECT product_name FROM products WHERE category = '{category}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"How many distinct customers placed a {status} order?",
            f"SELECT COUNT(DISTINCT customer_id) FROM orders WHERE status = '{status}';",
            False,
        ))
    for date in dates:
        raw.append((
            f"List order IDs and dates for orders placed after {date}.",
            f"SELECT order_id, order_date FROM orders WHERE order_date > '{date}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"What is the minimum order amount for {status} orders?",
            f"SELECT MIN(total_amount) FROM orders WHERE status = '{status}';",
            False,
        ))
    for status in statuses:
        raw.append((
            f"What is the maximum order amount for {status} orders?",
            f"SELECT MAX(total_amount) FROM orders WHERE status = '{status}';",
            False,
        ))
    for price in price_thresholds:
        raw.append((
            f"List product names and categories for products priced above {price} in order items.",
            f"SELECT DISTINCT p.product_name, p.category FROM products p JOIN order_items oi ON p.product_id = oi.product_id WHERE oi.unit_price > {price};",
            False,
        ))

    setup = base_setup()
    schema = schema_text()
    tasks = []
    for question, gold, order_sensitive in raw:
        tasks.append({
            'task_id': '',  # assigned after dedup, in build_catalog()
            'dataset': 'sql_synthetic',
            'task_type': 'sql',
            'dialect': 'sqlite',
            'schema': schema,
            'question': question,
            'problem': question,
            'setup_sql': setup,
            'gold_sql': gold,
            'order_sensitive': order_sensitive,
        })
    return tasks


def build_catalog() -> list[dict]:
    """Combine the hand-written tasks with the generated ones, drop any generated task that
    exactly duplicates another (by question + gold_sql, e.g. a template landing on the same
    parameter as a hand-written example), and renumber task_id sequentially over what remains."""
    combined = make_tasks() + generate_synthetic_tasks()
    seen: set[tuple[str, str]] = set()
    deduped = []
    for task in combined:
        key = (task['question'], task['gold_sql'])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(task)
    for idx, task in enumerate(deduped, start=1):
        task['task_id'] = f'sql_{idx:03d}'
    return deduped


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--n', type=int, default=20)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    catalog = build_catalog()
    if args.n > len(catalog):
        print(f'Warning: requested --n {args.n} but only {len(catalog)} unique SQL tasks are available; writing {len(catalog)}.')
    rows = catalog[:args.n]

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')
    print(f'Wrote {len(rows)} SQL tasks to {out}')


if __name__ == '__main__':
    main()
