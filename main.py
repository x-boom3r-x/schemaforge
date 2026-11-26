import argparse
from pathlib import Path

from diff import diff_schemas, to_sql
from introspect import introspect
from render import render_markdown


def command_docs(args):
    schema = introspect(args.db)
    markdown = render_markdown(schema, title=args.title)

    if args.out:
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(markdown, encoding="utf-8")
        print("Wrote {}".format(output))
    else:
        print(markdown)


def command_diff(args):
    old = introspect(args.old)
    new = introspect(args.new)
    changes = diff_schemas(old, new)

    print("Added tables:   {}".format(", ".join(changes["added_tables"]) or "-"))
    print("Removed tables: {}".format(", ".join(changes["removed_tables"]) or "-"))

    added_columns = [
        "{}.{}".format(table, column["name"])
        for table, columns in changes["added_columns"].items()
        for column in columns
    ]
    removed_columns = [
        "{}.{}".format(table, column["name"])
        for table, columns in changes["removed_columns"].items()
        for column in columns
    ]
    print("Added columns:  {}".format(", ".join(added_columns) or "-"))
    print("Removed columns:{}".format(" " + ", ".join(removed_columns) if removed_columns else " -"))
    print("")
    print(to_sql(old, new, changes))


def main():
    parser = argparse.ArgumentParser(
        description="Document a SQLite database and compare two schemas."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    docs = sub.add_parser("docs", help="generate a Markdown file with the schema")
    docs.add_argument("--db", required=True, help="SQLite database file")
    docs.add_argument("--out", help="output Markdown file")
    docs.add_argument("--title", default="Database schema")
    docs.set_defaults(func=command_docs)

    diff = sub.add_parser("diff", help="compare two schemas and print SQL")
    diff.add_argument("--old", required=True, help="old SQLite database")
    diff.add_argument("--new", required=True, help="new SQLite database")
    diff.set_defaults(func=command_diff)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
