# Unstructured Recipe & Pairing Pipeline (Project 13)

A **Pydantic + MongoDB** document pipeline modeling nested recipe ingredients, meal-timing windows, and caffeine/mineral pairing flags—with a deterministic local dry-run fallback when no live MongoDB instance is configured.

## Why NoSQL Here?
Unlike flat relational tables, real-world recipes and nutrition labels carry nested ingredient lists, optional dietary tags, and variable pairing notes. Storing them as validated JSON documents demonstrates **when to choose document modeling over SQL** while still enforcing schema discipline with `Pydantic`.

## Project Structure
```text
Project_13_MongoDB_Recipe_Nutrition_Pipeline/
├── .gitignore
├── README.md
├── schemas.py                # Pydantic validation for nested recipe/label docs
├── seed_recipes.py           # Bulk upsert to MongoDB or local dry-run validation
├── query_pipeline.py         # $addFields/$project aggregation & local fallback
└── data/
    └── recipes_seed.json     # Curated starter recipe & pairing documents
```

## How to Run Locally
1. **Dry-run mode (no MongoDB server needed):**
   
    **Bash**
  
      `python seed_recipes.py`
   
      `python query_pipeline.py`
  
      This validates the 3 starter documents via `Pydantic` and executes the equivalent pairing-conflict check locally.

3. **Optional live MongoDB mode:**

   Set `MONGODB_URI` in your environment (make sure to keep your credentials out of Git) and re-run the same two commands to upsert into `health_portfolio.recipes` with a unique index on `recipe_id` and run the native `$addFields`/`$project` aggregation pipeline.
  
## Scope and Framing
This is for educational and analytical reference only—focused on ingredient roles and timing heuristics, this is not clinical or medical advice.
