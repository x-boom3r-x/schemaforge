import sqlite3


def connect(path):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def get_tables(connection):
    query = (
        "SELECT name, sql FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name"
    )
    return connection.execute(query).fetchall()


def get_columns(connection, table):
    rows = connection.execute("PRAGMA table_info({})".format(quote(table))).fetchall()
    return [
        {
            "name": row["name"],
            "type": row["type"],
            "notnull": bool(row["notnull"]),
            "default": row["dflt_value"],
            "pk": bool(row["pk"]),
        }
        for row in rows
    ]


def get_foreign_keys(connection, table):
    rows = connection.execute(
        "PRAGMA foreign_key_list({})".format(quote(table))
    ).fetchall()
    return [
        {"from": row["from"], "table": row["table"], "to": row["to"]} for row in rows
    ]


def get_indexes(connection, table):
    result = []
    rows = connection.execute("PRAGMA index_list({})".format(quote(table))).fetchall()
    for row in rows:
        columns = connection.execute(
            "PRAGMA index_info({})".format(quote(row["name"]))
        ).fetchall()
        result.append(
            {
                "name": row["name"],
                "unique": bool(row["unique"]),
                "columns": [column["name"] for column in columns],
            }
        )
    return result


def get_triggers(connection, table):
    rows = connection.execute(
        "SELECT name, sql FROM sqlite_master "
        "WHERE type = 'trigger' AND tbl_name = ? ORDER BY name",
        (table,),
    ).fetchall()
    return [{"name": row["name"], "sql": row["sql"]} for row in rows]


def introspect(path):
    connection = connect(path)
    schema = {}
    try:
        for table in get_tables(connection):
            name = table["name"]
            schema[name] = {
                "sql": table["sql"],
                "columns": get_columns(connection, name),
                "foreign_keys": get_foreign_keys(connection, name),
                "indexes": get_indexes(connection, name),
                "triggers": get_triggers(connection, name),
            }
    finally:
        connection.close()
    return schema
