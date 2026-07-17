import json
from pathlib import Path
from typing import Any


SCHEMA_DIR = Path("results/json_schema")
SQL_DIR = Path("results/sql_normalized")
SQL_DIR.mkdir(parents=True, exist_ok=True)


def sql_type_from_types(types: list[str]) -> str:
    clean_types = [t for t in types if t != "Null"]

    if not clean_types:
        return "TEXT"

    if len(clean_types) > 1:
        numeric_types = {"Int32", "Int64", "Double", "Decimal", "Number"}
        if set(clean_types).issubset(numeric_types):
            return "NUMERIC"
        return "TEXT"

    type_name = clean_types[0]

    return {
        "String": "TEXT",
        "ObjectId": "TEXT",
        "Int32": "INTEGER",
        "Int64": "BIGINT",
        "Double": "NUMERIC",
        "Decimal": "NUMERIC",
        "Number": "NUMERIC",
        "Boolean": "BOOLEAN",
        "Date": "TIMESTAMP",
        "Object": "TEXT",
        "Array": "TEXT",
    }.get(type_name, "TEXT")


def get_direct_fields(schema: dict[str, Any]) -> list[dict[str, Any]]:
    fields = []

    for field in schema["fields"]:
        path = field["path"]

        if path == "_id":
            continue

        if "." not in path and "Object" not in field["types"] and "Array" not in field["types"]:
            fields.append(field)

    return fields


def get_nested_objects(schema: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    nested = {}

    object_roots = {
        field["path"]
        for field in schema["fields"]
        if "." not in field["path"] and "Object" in field["types"]
    }

    for root in object_roots:
        nested[root] = []

        for field in schema["fields"]:
            path = field["path"]

            if path.startswith(root + "."):
                relative_path = path[len(root) + 1:]

                if "." not in relative_path:
                    nested[root].append(field)

    return nested


def get_array_objects(schema: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    arrays = {}

    array_roots = {
        field["path"]
        for field in schema["fields"]
        if "." not in field["path"] and "Array" in field["types"]
    }

    for root in array_roots:
        arrays[root] = []

        for field in schema["fields"]:
            path = field["path"]

            if path.startswith(root + "."):
                relative_path = path[len(root) + 1:]

                if "." not in relative_path:
                    arrays[root].append(field)

    return arrays


def column_name_from_nested_path(root: str, path: str) -> str:
    name = path[len(root) + 1:]
    name = name.replace(".", "_")
    name = name.replace("-", "_")
    name = name.replace(" ", "_")
    return name.lower()


def normalize_identifier(name: str) -> str:
    name = name.replace(".", "_")
    name = name.replace("-", "_")
    name = name.replace(" ", "_")
    name = "".join(char if char.isalnum() or char == "_" else "_" for char in name)
    name = name.lower()

    while "__" in name:
        name = name.replace("__", "_")

    name = name.strip("_")

    if not name:
        name = "schema_sem_nome"

    if name[0].isdigit():
        name = f"schema_{name}"

    return name


def generate_schema_sql(schema: dict[str, Any]) -> str:
    collection = schema["collection"]
    schema_name = normalize_identifier(collection)

    sql_parts = []

    nested_objects = get_nested_objects(schema)
    array_objects = get_array_objects(schema)

    child_tables = []

    for root in nested_objects:
        child_tables.append(normalize_identifier(root))

    for root in array_objects:
        child_tables.append(normalize_identifier(root))

    sql_parts.append(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}";')
    sql_parts.append("")

    for table in child_tables:
        sql_parts.append(f'DROP TABLE IF EXISTS "{schema_name}"."{table}";')

    sql_parts.append(f'DROP TABLE IF EXISTS "{schema_name}"."main";')
    sql_parts.append("")

    main_columns = [
        '    "mongo_id" TEXT PRIMARY KEY'
    ]

    for field in get_direct_fields(schema):
        sql_name = field["sql_name"]
        sql_type = sql_type_from_types(field["types"])
        main_columns.append(f'    "{sql_name}" {sql_type}')

    sql_parts.append(
        f'CREATE TABLE "{schema_name}"."main" (\n'
        + ",\n".join(main_columns)
        + "\n);"
    )

    for root, fields in nested_objects.items():
        table_name = normalize_identifier(root)
        parent_fk = f"{schema_name}_mongo_id"

        columns = [
            '    "id" SERIAL PRIMARY KEY',
            f'    "{parent_fk}" TEXT NOT NULL'
        ]

        for field in fields:
            col_name = column_name_from_nested_path(root, field["path"])
            col_name = normalize_identifier(col_name)
            col_type = sql_type_from_types(field["types"])
            columns.append(f'    "{col_name}" {col_type}')

        columns.append(
            f'    FOREIGN KEY ("{parent_fk}") REFERENCES "{schema_name}"."main"("mongo_id")'
        )

        sql_parts.append(
            f'\nCREATE TABLE "{schema_name}"."{table_name}" (\n'
            + ",\n".join(columns)
            + "\n);"
        )

    for root, fields in array_objects.items():
        table_name = normalize_identifier(root)
        parent_fk = f"{schema_name}_mongo_id"

        columns = [
            '    "id" SERIAL PRIMARY KEY',
            f'    "{parent_fk}" TEXT NOT NULL'
        ]

        for field in fields:
            col_name = column_name_from_nested_path(root, field["path"])
            col_name = normalize_identifier(col_name)
            col_type = sql_type_from_types(field["types"])
            columns.append(f'    "{col_name}" {col_type}')

        columns.append(
            f'    FOREIGN KEY ("{parent_fk}") REFERENCES "{schema_name}"."main"("mongo_id")'
        )

        sql_parts.append(
            f'\nCREATE TABLE "{schema_name}"."{table_name}" (\n'
            + ",\n".join(columns)
            + "\n);"
        )

    return "\n".join(sql_parts) + "\n"


def main() -> None:
    schema_files = list(SCHEMA_DIR.glob("*_schema.json"))

    if not schema_files:
        print("Nenhum schema encontrado em results/json_schema")
        return

    for schema_file in schema_files:
        with schema_file.open("r", encoding="utf-8") as file:
            schema = json.load(file)

        sql = generate_schema_sql(schema)

        output_file = SQL_DIR / f"{schema['collection']}.sql"

        with output_file.open("w", encoding="utf-8") as file:
            file.write(sql)

        print(f"SQL normalizado gerado: {output_file}")


if __name__ == "__main__":
    main()