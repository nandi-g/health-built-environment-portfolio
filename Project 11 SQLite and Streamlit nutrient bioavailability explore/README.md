
# Nutrient & Mineral Bioavailability Explorer (Project 11)

A relational **SQLite + Streamlit** portfolio project examining how key micronutrient **synergies (enhancers)** and **antagonisms (inhibitors)** affect vitamin and mineral absorption—paired with optional USDA FoodData Central food-composition lookups.

## Research Question

> *How do documented micronutrient synergies and antagonisms influence mineral and vitamin bioavailability, and how can relational SQL queries surface high-synergy versus competing food combinations?*

## Project Structure

```text
├── .gitignore
├── README.md
├── load_db.py                               # Initializes SQLite DB & loads tables
├── app.py                                   # Streamlit pairing explorer
├── sql/
│   └── schema_and_queries.sql               # Self-joins, aggregations & food lookups
├── notebooks/
│   └── no_1_bioavailability_sql_eda.ipynb   # SQL verification & summary tables
└── data/
    ├── raw/                                 # Optional USDA CSVs (ignored by Git)
    └── processed/                           # Local bioavailability.db (ignored by Git)
```

## Database Schema (`data/processed/bioavailability.db`)

* **`nutrients`** — Core minerals, vitamins, macronutrients, and antinutrients (`nutrient_id`, `nutrient_name`, `category`, `unit_name`).

- **`nutrient_interactions`** — Evidence-cited interaction catalog (`source_nutrient_id`, `target_nutrient_id`, `interaction_type`, `strength_tier`, `mechanism_summary`, `practical_guidance`, `evidence_source`).
- **`foods`** & **`food_nutrients`** — Optional food-level records ingested from a USDA FoodData Central CSV subset (`food.csv`, `food_nutrient.csv`).

## Key Interactrion Modeled

* **Enhancers (Synergies):** Vitamin C + Non-Heme Iron, Vitamin D + Calcium, Dietary Fat + Fat-Soluble Vitamins (A, D, E, K).
* **Inhibitors (Antagonisms):** Calcium vs. Iron, Phytates vs. Iron/Zinc, Polyphenols/Tannins (tea & coffee) vs. Non-Heme Iron, Oxalates vs. Calcium, High-Dose Zinc vs. Copper.

## How to Run Locally

1. Bulid the SQLite database:
 **Bash**
 python load_db.py

2. Launch the Streamlit explorer:
 **Bash**
 streamlit run app.py

## Scope and Limitations

* Kindly not that this project is an  **educational and analytical reference tool** , not medical or clinical advice.

* Real-world absorption varies by individual health status, gut physiology, food preparation (soaking, sprouting, cooking), and overall meal composition.

* Evidence citations reflect peer-reviewed nutrition literature and the NIH Office of Dietary Supplements (ODS).

## Analysis and Interpretation of Results

Across the 8 modeled target nutrients and 13 documented interaction records (6 synergies/enhancers, 7 antagonisms/inhibitors):

* **Mineral absorption is more heavily constrained than fat-soluble vitamin uptake:** Iron (Non-Heme / Total) has the highest interaction load (4 total: 1 enhancer vs. 3 inhibitors), followed by Zinc (2 inhibitors) and Copper (1 inhibitor). In practical meal design, non-heme iron and zinc face more competing co-factors than enhancers.

* **Enhancers are concentrated around co-factors and lipids:** Fat-soluble vitamins (Vitamin A, Vitamin D, Vitamin E, Vitamin K) each show 1 documented enhancer (primarily dietary fat/micelle support) and 0 inhibitors in this starter catalog, while Iron pairs synergistically with Vitamin C and Calcium aligns with Vitamin D.

* **Timing matters most for competing minerals:** Calcium vs. non-heme iron, phytates/oxalates vs. minerals, tea/coffee polyphenols vs. non-heme iron, and high-dose zinc vs. copper highlight why meal separation and food preparation (soaking, sprouting, fermentation) are key levers when food-level USDA counts are not yet loaded (`0` foods in the current build).