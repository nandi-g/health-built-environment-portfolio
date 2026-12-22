from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "processed" / "bioavailability.db"

CORE_NUTRIENTS = [
    (1089, "Iron (Non-Heme / Total)", "Mineral", "mg"),
    (1162, "Vitamin C (Ascorbic Acid)", "Water-Soluble Vitamin", "mg"),
    (1087, "Calcium", "Mineral", "mg"),
    (1114, "Vitamin D (D2 + D3)", "Fat-Soluble Vitamin", "ug"),
    (1095, "Zinc", "Mineral", "mg"),
    (1098, "Copper", "Mineral", "mg"),
    (1090, "Magnesium", "Mineral", "mg"),
    (1106, "Vitamin A (RAE)", "Fat-Soluble Vitamin", "ug"),
    (1109, "Vitamin E (Alpha-Tocopherol)", "Fat-Soluble Vitamin", "mg"),
    (1185, "Vitamin K (Phylloquinone)", "Fat-Soluble Vitamin", "ug"),
    (1004, "Total Lipid (Dietary Fat)", "Macronutrient", "g"),
    (9001, "Phytates (Phytic Acid)", "Antinutrient / Chelator", "mg"),
    (9002, "Polyphenols / Tannins (Tea & Coffee)", "Bioactive / Inhibitor", "mg"),
    (9003, "Oxalates (Oxalic Acid)", "Antinutrient / Chelator", "mg"),
]

INTERACTIONS = [
    (
        1, 1162, 1089, "Synergy / Enhancer", "High",
        "Reduces ferric iron (Fe3+) to soluble ferrous iron (Fe2+) and forms absorbable chelates in the duodenum.",
        "Combine vitamin C-rich foods (citrus, bell peppers, berries) with plant-based iron sources in the same meal.",
        "NIH Office of Dietary Supplements; Hurrell & Egli (2010)"
    ),
    (
        2, 1114, 1087, "Synergy / Enhancer", "High",
        "Calcitriol (active Vitamin D) upregulates intestinal TRPV6 channels and calbindin transport proteins.",
        "Maintain adequate Vitamin D status alongside dietary calcium intake.",
        "NIH Office of Dietary Supplements; Fleet (2017)"
    ),
    (
        3, 1004, 1106, "Synergy / Enhancer", "High",
        "Stimulates bile salt secretion and mixed micelle formation required for enterocyte uptake of Vitamin A.",
        "Pair carotenoid/Vitamin A-rich vegetables with healthy dietary fats (olive oil, avocado, nuts).",
        "Borel et al. (2013); NIH ODS"
    ),
    (
        4, 1004, 1114, "Synergy / Enhancer", "Moderate",
        "Facilitates lipid micelle incorporation and chylomicron packaging of fat-soluble Vitamin D.",
        "Take Vitamin D-rich foods or supplements with a meal containing dietary fat.",
        "Dawson-Hughes et al. (2015)"
    ),
    (
        5, 1004, 1109, "Synergy / Enhancer", "High",
        "Requires dietary lipids and bile-dependent micellization for intestinal absorption.",
        "Consume Vitamin E sources (seeds, leafy greens) alongside dietary lipids.",
        "NIH Office of Dietary Supplements"
    ),
    (
        6, 1004, 1185, "Synergy / Enhancer", "High",
        "Requires bile salts and pancreatic lipases for micellar solubilization of Vitamin K.",
        "Pair leafy greens (Vitamin K1) with healthy fats to increase bioavailability.",
        "Gijsbers et al. (1996); NIH ODS"
    ),
    (
        7, 1087, 1089, "Antagonism / Inhibitor", "Moderate",
        "Competes for apical uptake pathways (including DMT1) across intestinal enterocytes.",
        "Separate high-calcium foods/supplements from iron-rich meals by ~2 hours when optimizing iron status.",
        "Lönnerdal (2010); Lynch (2000)"
    ),
    (
        8, 9001, 1089, "Antagonism / Inhibitor", "High",
        "Forms insoluble phytate-iron complexes in the gastrointestinal tract that resist enzymatic breakdown.",
        "Soak, sprout, or ferment grains/legumes, or add Vitamin C to counteract phytate inhibition.",
        "Hurrell & Egli (2010)"
    ),
    (
        9, 9001, 1095, "Antagonism / Inhibitor", "High",
        "Chelates divalent zinc ions in the gut lumen, lowering fractional zinc absorption.",
        "Use fermentation, soaking, or sprouting on whole grains and seeds to degrade phytic acid.",
        "Lönnerdal (2000); NIH ODS"
    ),
    (
        10, 9002, 1089, "Antagonism / Inhibitor", "High",
        "Galloyl groups in tea/coffee polyphenols bind non-heme iron into non-absorbable complexes.",
        "Avoid drinking black/green tea or coffee within 1–2 hours of iron-rich meals.",
        "Hurrell et al. (1999)"
    ),
    (
        11, 9003, 1087, "Antagonism / Inhibitor", "High",
        "Binds calcium into insoluble calcium oxalate crystals that pass unabsorbed.",
        "Rely on low-oxalate greens (kale, bok choy, broccoli) rather than high-oxalate spinach for absorbable calcium.",
        "Heaney & Weaver (1989); NIH ODS"
    ),
    (
        12, 1095, 1098, "Antagonism / Inhibitor", "High",
        "High zinc intake induces enterocyte metallothionein, which binds copper with higher affinity and traps it.",
        "Avoid prolonged high-dose zinc intake without balanced copper intake.",
        "NIH Office of Dietary Supplements; Hoffman et al. (1988)"
    ),
    (
        13, 1087, 1095, "Antagonism / Inhibitor", "Context-Dependent",
        "High supplemental calcium (especially alongside phytates) can modestly reduce zinc absorption.",
        "Space high-dose calcium supplements away from zinc-focused meals if zinc status is borderline.",
        "Wood & Zheng (1997)"
    ),
]


def build_bioavailability_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    nutrients_df = pd.DataFrame(
        CORE_NUTRIENTS, columns=["nutrient_id", "nutrient_name", "category", "unit_name"]
    )
    interactions_df = pd.DataFrame(
        INTERACTIONS,
        columns=[
            "interaction_id",
            "source_nutrient_id",
            "target_nutrient_id",
            "interaction_type",
            "strength_tier",
            "mechanism_summary",
            "practical_guidance",
            "evidence_source",
        ],
    )

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.executescript("""
            DROP TABLE IF EXISTS food_nutrients;
            DROP TABLE IF EXISTS nutrient_interactions;
            DROP TABLE IF EXISTS foods;
            DROP TABLE IF EXISTS nutrients;

            CREATE TABLE nutrients (
                nutrient_id INTEGER PRIMARY KEY,
                nutrient_name TEXT NOT NULL,
                category TEXT NOT NULL,
                unit_name TEXT NOT NULL
            );

            CREATE TABLE nutrient_interactions (
                interaction_id INTEGER PRIMARY KEY,
                source_nutrient_id INTEGER NOT NULL,
                target_nutrient_id INTEGER NOT NULL,
                interaction_type TEXT NOT NULL,
                strength_tier TEXT NOT NULL,
                mechanism_summary TEXT NOT NULL,
                practical_guidance TEXT NOT NULL,
                evidence_source TEXT NOT NULL,
                FOREIGN KEY (source_nutrient_id) REFERENCES nutrients(nutrient_id),
                FOREIGN KEY (target_nutrient_id) REFERENCES nutrients(nutrient_id)
            );

            CREATE TABLE foods (
                fdc_id INTEGER PRIMARY KEY,
                food_name TEXT NOT NULL,
                food_category TEXT
            );

            CREATE TABLE food_nutrients (
                fdc_id INTEGER NOT NULL,
                nutrient_id INTEGER NOT NULL,
                amount_per_100g REAL NOT NULL,
                FOREIGN KEY (fdc_id) REFERENCES foods(fdc_id),
                FOREIGN KEY (nutrient_id) REFERENCES nutrients(nutrient_id)
            );
        """)

        nutrients_df.to_sql("nutrients", conn, if_exists="append", index=False)
        interactions_df.to_sql("nutrient_interactions", conn, if_exists="append", index=False)

        # Optional: ingest USDA food.csv and food_nutrient.csv if placed in data/raw/
        food_csv = RAW_DIR / "food.csv"
        fn_csv = RAW_DIR / "food_nutrient.csv"
        if food_csv.exists() and fn_csv.exists():
            food_df = pd.read_csv(food_csv, low_memory=False)
            fn_df = pd.read_csv(fn_csv, low_memory=False)

            id_col = "fdc_id" if "fdc_id" in food_df.columns else "id"
            desc_col = "description" if "description" in food_df.columns else "name"
            cat_col = "food_category" if "food_category" in food_df.columns else None

            foods_clean = pd.DataFrame({
                "fdc_id": food_df[id_col],
                "food_name": food_df[desc_col].astype(str).str.strip(),
                "food_category": food_df[cat_col].astype(str).str.strip() if cat_col else "Uncategorized",
            }).drop_duplicates(subset=["fdc_id"])

            valid_ids = set(nutrients_df["nutrient_id"])
            fn_clean = pd.DataFrame({
                "fdc_id": fn_df["fdc_id"],
                "nutrient_id": fn_df["nutrient_id"],
                "amount_per_100g": pd.to_numeric(fn_df["amount"], errors="coerce"),
            })
            fn_clean = fn_clean[
                fn_clean["nutrient_id"].isin(valid_ids)
                & fn_clean["fdc_id"].isin(set(foods_clean["fdc_id"]))
            ].dropna()

            foods_clean.to_sql("foods", conn, if_exists="append", index=False)
            fn_clean.to_sql("food_nutrients", conn, if_exists="append", index=False)

        n_count = cursor.execute("SELECT COUNT(*) FROM nutrients").fetchone()[0]
        i_count = cursor.execute("SELECT COUNT(*) FROM nutrient_interactions").fetchone()[0]
        f_count = cursor.execute("SELECT COUNT(*) FROM foods").fetchone()[0]

    print(f"Bioavailability DB built at: {DB_PATH}")
    print(f"nutrients: {n_count} | interactions: {i_count} | foods loaded: {f_count}")


if __name__ == "__main__":
    build_bioavailability_db()