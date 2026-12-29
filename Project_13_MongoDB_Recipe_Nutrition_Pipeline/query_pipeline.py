from __future__ import annotations

import os
from typing import Any

from seed_recipes import load_validated_recipes


def summarize_conflict_free_meals(docs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Mirror a MongoDB $match + $project aggregation over validated docs."""
    results = []
    for doc in docs:
        roles = {ing["role"] for ing in doc["ingredients"]}
        has_caffeine_conflict = doc["pairing_flags"]["caffeinated_beverage_paired"] and (
            "non_heme_iron" in roles or "phytate_grain" in roles
        )
        results.append(
            {
                "recipe_id": doc["recipe_id"],
                "title": doc["title"],
                "timing_window": doc["timing_window"],
                "prep_minutes": doc["prep_minutes"],
                "ingredient_count": len(doc["ingredients"]),
                "caffeine_pairing_flag": has_caffeine_conflict,
            }
        )
    return results


def run_pipeline() -> None:
    mongo_uri = os.getenv("MONGODB_URI")
    if mongo_uri:
        from pymongo import MongoClient

        col = MongoClient(mongo_uri)["health_portfolio"]["recipes"]
        pipeline = [
            {
                "$addFields": {
                    "roles": "$ingredients.role",
                    "ingredient_count": {"$size": "$ingredients"},
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "recipe_id": 1,
                    "title": 1,
                    "timing_window": 1,
                    "prep_minutes": 1,
                    "ingredient_count": 1,
                    "caffeine_pairing_flag": {
                        "$and": [
                            "$pairing_flags.caffeinated_beverage_paired",
                            {
                                "$gt": [
                                    {
                                        "$size": {
                                            "$setIntersection": [
                                                "$roles",
                                                ["non_heme_iron", "phytate_grain"],
                                            ]
                                        }
                                    },
                                    0,
                                ]
                            },
                        ]
                    },
                }
            },
        ]
        rows = list(col.aggregate(pipeline))
    else:
        rows = summarize_conflict_free_meals(load_validated_recipes())

    for r in rows:
        print(r)


if __name__ == "__main__":
    run_pipeline()
