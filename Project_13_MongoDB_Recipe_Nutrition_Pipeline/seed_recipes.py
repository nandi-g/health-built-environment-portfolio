from __future__ import annotations

import json
import os
from pathlib import Path

from schemas import RecipeDoc

BASE_DIR = Path(__file__).resolve().parent
SEED_PATH = BASE_DIR / "data" / "recipes_seed.json"


def load_validated_recipes(path: Path = SEED_PATH) -> list[dict]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [RecipeDoc.model_validate(item).model_dump() for item in raw]


def seed_mongo(uri: str | None = None) -> int:
    docs = load_validated_recipes()
    mongo_uri = uri or os.getenv("MONGODB_URI")
    if not mongo_uri:
        print(f"No MONGODB_URI set; validated {len(docs)} docs locally (dry-run ready).")
        return len(docs)

    from pymongo import MongoClient, ReplaceOne

    client = MongoClient(mongo_uri)
    col = client["health_portfolio"]["recipes"]
    col.create_index("recipe_id", unique=True)
    ops = [ReplaceOne({"recipe_id": d["recipe_id"]}, d, upsert=True) for d in docs]
    result = col.bulk_write(ops)
    print(f"Upserted/matched {len(ops)} docs (upserted={result.upserted_count}).")
    return len(ops)


if __name__ == "__main__":
    seed_mongo()
