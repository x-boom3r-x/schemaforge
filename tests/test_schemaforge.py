import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from diff import diff_schemas, to_sql
from introspect import introspect
from render import render_markdown


def make_db(path, statements):
    connection = sqlite3.connect(path)
    for statement in statements:
        connection.execute(statement)
    connection.commit()
    connection.close()


class SchemaforgeTests(unittest.TestCase):
    def test_introspect_tables_and_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "one.db"
            make_db(
                db,
                [
                    "CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL)",
                    "CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER)",
                ],
            )
            schema = introspect(str(db))
            self.assertIn("users", schema)
            self.assertIn("orders", schema)
            names = [column["name"] for column in schema["users"]["columns"]]
            self.assertEqual(names, ["id", "name"])

    def test_markdown_contains_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "one.db"
            make_db(db, ["CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)"])
            schema = introspect(str(db))
            markdown = render_markdown(schema)
            self.assertIn("erDiagram", markdown)
            self.assertIn("### users", markdown)

    def test_diff_detects_added_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "old.db"
            new = Path(tmp) / "new.db"
            make_db(old, ["CREATE TABLE users (id INTEGER PRIMARY KEY)"])
            make_db(
                new,
                ["CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT)"],
            )
            changes = diff_schemas(introspect(str(old)), introspect(str(new)))
            self.assertIn("users", changes["added_columns"])
            sql = to_sql(introspect(str(old)), introspect(str(new)), changes)
            self.assertIn("ADD COLUMN", sql)
            self.assertIn("email", sql)

    def test_diff_detects_added_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp) / "old.db"
            new = Path(tmp) / "new.db"
            make_db(old, ["CREATE TABLE users (id INTEGER PRIMARY KEY)"])
            make_db(
                new,
                [
                    "CREATE TABLE users (id INTEGER PRIMARY KEY)",
                    "CREATE TABLE products (id INTEGER PRIMARY KEY, title TEXT)",
                ],
            )
            changes = diff_schemas(introspect(str(old)), introspect(str(new)))
            self.assertEqual(changes["added_tables"], ["products"])


if __name__ == "__main__":
    unittest.main()
