import json
from pathlib import Path
from typing import Any
from datetime import datetime, date
from decimal import Decimal

from bson import ObjectId
from pymongo import MongoClient
import psycopg2


MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "tcc_aftab"

POSTGRES_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "tcc_relacional",
    "user": "tcc",
    "password": "tcc",
}

SCHEMA_DIR = Path("results/json_schema")

COLLECTIONS = [
    "restaurants",
    "dblp_200_objetos"
]


def convert_value(value: Any) -> Any:
    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (dict, list)):
        return json.dumps(make_json_serializable(value), ensure_ascii=False)

    return value


def make_json_serializable(value: Any) -> Any:
    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, dict):
        return {
            str(key): make_json_serializable(inner_value)
            for key, inner_value in value.items()
        }

    if isinstance(value, list):
        return [make_json_serializable(item) for item in value]

    return value


def normalize_column_name(name: str) -> str:
    name = name.replace(".", "_")
    name = name.replace("-", "_")
    name = name.replace(" ", "_")
    name = "".join(char if char.isalnum() or char == "_" else "_" for char in name)
    name = name.lower()

    while "__" in name:
        name = name.replace("__", "_")

    return name.strip("_")


def load_schema(collection_name: str) -> dict[str, Any]:
    schema_path = SCHEMA_DIR / f"{collection_name}_schema.json"

    with schema_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_main_fields(schema: dict[str, Any]) -> list[dict[str, Any]]:
    fields = []

    for field in schema["fields"]:
        path = field["path"]

        if path == "_id":
            continue

        if "." not in path and "Object" not in field["types"] and "Array" not in field["types"]:
            fields.append(field)

    return fields


def get_object_roots(schema: dict[str, Any]) -> list[str]:
    return [
        field["path"]
        for field in schema["fields"]
        if "." not in field["path"] and "Object" in field["types"]
    ]


def get_array_roots(schema: dict[str, Any]) -> list[str]:
    return [
        field["path"]
        for field in schema["fields"]
        if "." not in field["path"] and "Array" in field["types"]
    ]


def get_child_fields(schema: dict[str, Any], root: str) -> list[dict[str, Any]]:
    fields = []

    for field in schema["fields"]:
        path = field["path"]

        if path.startswith(root + "."):
            relative_path = path[len(root) + 1:]

            if "." not in relative_path:
                fields.append(field)

    return fields


def insert_row(cursor, schema_name: str, table_name: str, data: dict[str, Any]) -> None:
    columns = list(data.keys())
    values = [convert_value(data[col]) for col in columns]

    column_sql = ", ".join([f'"{col}"' for col in columns])
    placeholder_sql = ", ".join(["%s"] * len(columns))

    sql = f'''
        INSERT INTO "{schema_name}"."{table_name}" ({column_sql})
        VALUES ({placeholder_sql});
    '''

    cursor.execute(sql, values)


def insert_collection(collection_name: str, mongo_db, pg_conn) -> None:
    print(f"Carregando dados normalizados da coleção {collection_name}...")

    schema = load_schema(collection_name)
    collection = mongo_db[collection_name]
    schema_name = normalize_identifier(collection_name)

    main_fields = get_main_fields(schema)
    object_roots = get_object_roots(schema)
    array_roots = get_array_roots(schema)

    count = 0

    with pg_conn.cursor() as cursor:
        for document in collection.find():
            mongo_id = str(document.get("_id"))

            main_data = {
                "mongo_id": mongo_id
            }

            for field in main_fields:
                path = field["path"]
                sql_name = field["sql_name"]
                main_data[sql_name] = document.get(path)

            insert_row(cursor, schema_name, "main", main_data)

            for root in object_roots:
                value = document.get(root)

                if not isinstance(value, dict):
                    continue

                table_name = normalize_identifier(root)
                fk_name = f"{schema_name}_mongo_id"

                child_data = {
                    fk_name: mongo_id
                }

                for field in get_child_fields(schema, root):
                    relative_name = field["path"][len(root) + 1:]
                    column_name = normalize_column_name(relative_name)
                    child_data[column_name] = value.get(relative_name)

                insert_row(cursor, schema_name, table_name, child_data)

            for root in array_roots:
                value = document.get(root)

                if not isinstance(value, list):
                    continue

                table_name = normalize_identifier(root)
                fk_name = f"{schema_name}_mongo_id"

                for item in value:
                    if not isinstance(item, dict):
                        continue

                    child_data = {
                        fk_name: mongo_id
                    }

                    for field in get_child_fields(schema, root):
                        relative_name = field["path"][len(root) + 1:]
                        column_name = normalize_column_name(relative_name)
                        child_data[column_name] = item.get(relative_name)

                    insert_row(cursor, schema_name, table_name, child_data)

            count += 1

        pg_conn.commit()

    print(f"{count} documentos processados para {collection_name}.")
    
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


def main() -> None:
    mongo_client = MongoClient(MONGO_URI)
    mongo_db = mongo_client[MONGO_DB]

    pg_conn = psycopg2.connect(**POSTGRES_CONFIG)

    try:
        for collection_name in COLLECTIONS:
            insert_collection(collection_name, mongo_db, pg_conn)
    finally:
        pg_conn.close()
        mongo_client.close()


if __name__ == "__main__":
    main()