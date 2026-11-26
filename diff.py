def diff_schemas(old, new):
    result = {
        "added_tables": [],
        "removed_tables": [],
        "added_columns": {},
        "removed_columns": {},
    }

    for table in new:
        if table not in old:
            result["added_tables"].append(table)

    for table in old:
        if table not in new:
            result["removed_tables"].append(table)

    for table in new:
        if table not in old:
            continue
        old_names = {column["name"] for column in old[table]["columns"]}
        new_names = {column["name"] for column in new[table]["columns"]}

        added = [
            column for column in new[table]["columns"] if column["name"] not in old_names
        ]
        removed = [
            column for column in old[table]["columns"] if column["name"] not in new_names
        ]

        if added:
            result["added_columns"][table] = added
        if removed:
            result["removed_columns"][table] = removed

    return result


def column_sql(column):
    parts = ['"{}"'.format(column["name"]), column["type"] or "TEXT"]
    if column["notnull"]:
        parts.append("NOT NULL")
    if column["default"] is not None:
        parts.append("DEFAULT {}".format(column["default"]))
    return " ".join(parts)


def to_sql(old, new, diff):
    lines = []

    for table in diff["added_tables"]:
        lines.append(new[table]["sql"] + ";")

    for table, columns in diff["added_columns"].items():
        for column in columns:
            lines.append(
                'ALTER TABLE "{}" ADD COLUMN {};'.format(table, column_sql(column))
            )

    for table in diff["removed_tables"]:
        lines.append(
            '-- TODO: table "{}" exists in the old schema but not in the new one'.format(
                table
            )
        )

    for table, columns in diff["removed_columns"].items():
        for column in columns:
            lines.append(
                '-- TODO: column "{}"."{}" was removed in the new schema'.format(
                    table, column["name"]
                )
            )

    if not lines:
        return "-- No changes."
    return "\n".join(lines)
