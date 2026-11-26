import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent

V1 = [
    "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)",
    "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total REAL)",
    "CREATE INDEX idx_orders_user ON orders (user_id)",
]

V2 = [
    "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT)",
    "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total REAL)",
    "CREATE TABLE products (id INTEGER PRIMARY KEY, title TEXT NOT NULL, price REAL)",
    "CREATE INDEX idx_orders_user ON orders (user_id)",
]


def build(path, statements):
    if path.exists():
        path.unlink()
    connection = sqlite3.connect(path)
    for statement in statements:
        connection.execute(statement)
    connection.commit()
    connection.close()
    print("Created {}".format(path))


if __name__ == "__main__":
    build(HERE / "demo_v1.db", V1)
    build(HERE / "demo_v2.db", V2)
