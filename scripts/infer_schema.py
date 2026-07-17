import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "tcc_aftab"

COLLECTIONS = [
    "restaurants",
    "dblp_200_objetos"
]

OUTPUT_DIR = Path("results/json_schema")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def detect_type(value: Any) -> str:
    if value is None:
        return "Null"

    if isinstance(value, bool):
        return "Boolean"

    if isinstance(value, int):
        return "Int64"

    if isinstance(value, float):
        return "Double"

    if isinstance(value, str):
        return "String"

    if isinstance(value, list):
        return "Array"

    if isinstance(value, dict):
        return "Object"

    return type(value).__name__


def flatten_document(document: dict[str, Any], prefix: str = "") -> dict[str, Any]:
    fields = {}

    for key, value in document.items():
        path = f"{prefix}.{key}" if prefix else key
        fields[path] = value

        if isinstance(value, dict):
            fields.update(flatten_document(value, path))

        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    fields.update(flatten_document(item, path))
                    break

    return fields


def normalize_sql_name(path: str) -> str:
    if path == "_id":
        return "mongo_id"
    
    sql_name = path.replace(".", "_")
    sql_name = sql_name.replace("-", "_")
    sql_name = sql_name.replace(" ", "_")
    sql_name = "".join(char if char.isalnum() or char == "_" else "_" for char in sql_name)
    sql_name = sql_name.lower()

    while "__" in sql_name:
        sql_name = sql_name.replace("__", "_")

    sql_name = sql_name.strip("_")

    if not sql_name:
        sql_name = "campo_sem_nome"

    if sql_name[0].isdigit():
        sql_name = f"campo_{sql_name}"

    return sql_name


def infer_collection_schema(collection, sample_limit: int | None = None) -> dict[str, Any]:
    field_types = defaultdict(set)
    field_occurrences = defaultdict(int)

    total_documents = 0

    cursor = collection.find()

    if sample_limit:
        cursor = cursor.limit(sample_limit)

    for document in cursor:
        total_documents += 1
        flattened = flatten_document(document)

        for path, value in flattened.items():
            field_occurrences[path] += 1
            field_types[path].add(detect_type(value))

    fields = []

    for path in sorted(field_types.keys()):
        occurrence = field_occurrences[path]
        percent = (occurrence / total_documents * 100) if total_documents else 0

        fields.append(
            {
                "path": path,
                "sql_name": normalize_sql_name(path),
                "types": sorted(list(field_types[path])),
                "occurrences": occurrence,
                "percent": round(percent, 2),
                "required": percent == 100,
                "nested": "." in path,
            }
        )

    return {
        "database": DB_NAME,
        "collection": collection.name,
        "total_documents": total_documents,
        "fields": fields,
    }


def main() -> None:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    for collection_name in COLLECTIONS:
        print(f"Inferindo esquema da coleção: {collection_name}")

        collection = db[collection_name]

        schema = infer_collection_schema(
            collection=collection,
            sample_limit=None,
        )

        output_path = OUTPUT_DIR / f"{collection_name}_schema.json"

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(schema, file, ensure_ascii=False, indent=2, default=str)

        print(f"Schema salvo em: {output_path}")


if __name__ == "__main__":
    main()