import json
from pathlib import Path
from typing import Any

from datetime import datetime, date
from decimal import Decimal
from bson import ObjectId
from psycopg2.extras import Json
from bson import ObjectId
from pymongo import MongoClient
import psycopg2
from psycopg2.extras import Json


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


def flatten_document(document: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    fields = {}

    for key, value in document.items():
        path = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            fields[path] = value
            fields.update(flatten_document(value, path))
        elif isinstance(value, list):
            fields[path] = value
        else:
            fields[path] = value

    return fields


def make_json_serializable(value):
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


def convert_value(value):
    if isinstance(value, ObjectId):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value

    if isinstance(value, dict) or isinstance(value, list):
        return Json(make_json_serializable(value))

    return value


def load_schema(collection_name: str) -> dict[str, Any]:
    schema_path = SCHEMA_DIR / f"{collection_name}_schema.json"

    with schema_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def insert_collection(collection_name: str, mongo_db, pg_conn) -> None:
    print(f"Carregando dados da coleção {collection_name} para o PostgreSQL...")

    schema = load_schema(collection_name)
    fields = schema["fields"]

    columns = []
    path_by_column = {}

    for field in fields:
        path = field["path"]
        sql_name = field["sql_name"]

        if path == "_id":
            sql_name = "mongo_id"

        if sql_name not in columns:
            columns.append(sql_name)
            path_by_column[sql_name] = path

    mongo_collection = mongo_db[collection_name]

    inserted_count = 0

    with pg_conn.cursor() as cursor:
        for document in mongo_collection.find():
            flattened = flatten_document(document)

            values = []

            for column in columns:
                path = path_by_column[column]
                value = flattened.get(path)
                values.append(convert_value(value))

            column_sql = ", ".join([f'"{column}"' for column in columns])
            placeholder_sql = ", ".join(["%s"] * len(columns))

            insert_sql = f'''
                INSERT INTO "{collection_name}" ({column_sql})
                VALUES ({placeholder_sql})
                ON CONFLICT DO NOTHING;
            '''

            cursor.execute(insert_sql, values)
            inserted_count += 1

        pg_conn.commit()

    print(f"{inserted_count} documentos processados para {collection_name}.")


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