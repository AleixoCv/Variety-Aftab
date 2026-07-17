import json
from pathlib import Path
from typing import Any


SCHEMA_DIR = Path("results/json_schema")
SQL_DIR = Path("results/sql")
SQL_DIR.mkdir(parents=True, exist_ok=True)


TYPE_PRIORITY = {
    "Object": "JSONB",
    "Array": "JSONB",
    "String": "TEXT",
    "ObjectId": "TEXT",
    "Null": "TEXT",
    "Double": "NUMERIC",
    "Decimal": "NUMERIC",
    "Number": "NUMERIC",
    "Int32": "INTEGER",
    "Int64": "BIGINT",
    "Boolean": "BOOLEAN",
    "Date": "TIMESTAMP",
}


def choose_postgres_type(types: list[str]) -> str:
    clean_types = [t for t in types if t != "Null"]

    if not clean_types:
        return "TEXT"

    if "Object" in clean_types or "Array" in clean_types:
        return "JSONB"

    if len(clean_types) > 1:
        numeric_types = {"Int32", "Int64", "Double", "Decimal", "Number"}

        if set(clean_types).issubset(numeric_types):
            return "NUMERIC"

        return "TEXT"

    return TYPE_PRIORITY.get(clean_types[0], "TEXT")


def generate_create_table(schema: dict[str, Any]) -> str:
    table_name = schema["collection"]

    columns = []
    used_names = set()

    columns.append('    "mongo_id" TEXT PRIMARY KEY')
    used_names.add("mongo_id")

    for field in schema["fields"]:
        sql_name = field["sql_name"]

        if sql_name in used_names:
            continue

        used_names.add(sql_name)

        postgres_type = choose_postgres_type(field["types"])

        nullable = ""

        columns.append(f'    "{sql_name}" {postgres_type}{nullable}')

    columns_sql = ",\n".join(columns)

    return f'DROP TABLE IF EXISTS "{table_name}";\n\nCREATE TABLE "{table_name}" (\n{columns_sql}\n);\n'


def main() -> None:
    schema_files = list(SCHEMA_DIR.glob("*_schema.json"))

    if not schema_files:
        print("Nenhum schema encontrado em results/json_schema")
        return

    for schema_file in schema_files:
        with schema_file.open("r", encoding="utf-8") as file:
            schema = json.load(file)

        ddl = generate_create_table(schema)

        output_file = SQL_DIR / f"{schema['collection']}.sql"

        with output_file.open("w", encoding="utf-8") as file:
            file.write(ddl)

        print(f"SQL gerado: {output_file}")


if __name__ == "__main__":
    main()