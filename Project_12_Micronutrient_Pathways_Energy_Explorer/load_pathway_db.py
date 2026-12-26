from __future__ import annotations

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "processed" / "pathways.db"
SQL_PATH = BASE_DIR / "sql" / "pathway_queries.sql"

NUTRIENTS = [
    ("tryptophan", "Amino-Acid Precursor", "Serotonin pathway precursor"),
    ("tyrosine", "Amino-Acid Precursor", "Catecholamine/dopamine precursor"),
    ("vitamin_b6", "Vitamin", "Decarboxylase co-factor"),
    ("vitamin_b12", "Vitamin", "Methylation & cellular energy"),
    ("folate", "Vitamin", "One-carbon & neurotransmitter support"),
    ("iron", "Mineral", "Oxygen transport & hydroxylase co-factor"),
    ("zinc", "Mineral", "Neurotransmitter modulation & signaling"),
    ("magnesium", "Mineral", "ATP/Mg complexes & NMDA/stress balance"),
    ("copper", "Mineral", "Dopamine beta-hydroxylase co-factor"),
    ("caffeine", "Bioactive Compound", "Adenosine receptor antagonist"),
]

PATHWAY_LINKS = [
    (
        "Serotonin Synthesis Support",
        "tryptophan",
        "Precursor",
        "Established",
        "Provides the indole ring needed for serotonin synthesis, though blood-brain barrier transport competes with other large neutral amino acids.",
        "Pair balanced protein with complex carbs rather than relying on isolated supplements.",
        "NIH ODS / Nutrition Reviews",
    ),
    (
        "Serotonin Synthesis Support",
        "vitamin_b6",
        "Co-Factor",
        "Established",
        "Pyridoxal 5'-phosphate (PLP) supports aromatic L-amino acid decarboxylase in monoamine pathways.",
        "Maintain baseline B6 via legumes, poultry, potatoes, or fortified grains.",
        "NIH ODS",
    ),
    (
        "Serotonin Synthesis Support",
        "folate",
        "Co-Factor",
        "Moderate",
        "Supports tetrahydrobiopterin (BH4) regeneration and methylation balance.",
        "Include leafy greens or legumes regularly.",
        "NIH ODS",
    ),
    (
        "Serotonin Synthesis Support",
        "magnesium",
        "Modulator",
        "Exploratory",
        "Supports cellular energy and stress-response regulation; indirect impact on mood/calm.",
        "Favor nuts, seeds, cocoa, and whole grains across the day.",
        "Nutrition Literature",
    ),
    (
        "Catecholamine / Dopamine Co-Factors",
        "tyrosine",
        "Precursor",
        "Established",
        "Serves as the amino-acid substrate for L-DOPA formation; acute effects under normal rest are modest.",
        "Cover via everyday protein sources (eggs, dairy, legumes, fish, soy).",
        "Nutrition Reviews",
    ),
    (
        "Catecholamine / Dopamine Co-Factors",
        "iron",
        "Co-Factor",
        "Established",
        "Required for tyrosine hydroxylase activity and oxygen delivery to support mental stamina.",
        "Pair non-heme iron with vitamin C and watch tea/coffee timing.",
        "WHO / NIH ODS",
    ),
    (
        "Catecholamine / Dopamine Co-Factors",
        "copper",
        "Co-Factor",
        "Established",
        "Supports dopamine beta-hydroxylase and iron metabolism; balance against high-dose zinc.",
        "Avoid unmonitored high-dose zinc supplementation over long periods.",
        "NIH ODS",
    ),
    (
        "Catecholamine / Dopamine Co-Factors",
        "zinc",
        "Modulator",
        "Exploratory",
        "Participates in synaptic signaling and transporter regulation.",
        "Get from food first (seeds, legumes, shellfish) rather than megadoses.",
        "Nutrition Literature",
    ),
    (
        "Cellular Energy & Focus Maintenance",
        "vitamin_b12",
        "Co-Factor",
        "Established",
        "Essential for myelin maintenance and red blood cell formation; deficiency drives fatigue.",
        "Ensure reliable B12 sources (animal products, fortified foods, or guided intake).",
        "NIH ODS",
    ),
    (
        "Cellular Energy & Focus Maintenance",
        "iron",
        "Co-Factor",
        "Established",
        "Supports mitochondrial ATP production and reduces exertion fatigue.",
        "Check baseline status before supplementing; avoid masking sleep debt.",
        "NIH ODS",
    ),
    (
        "Cellular Energy & Focus Maintenance",
        "magnesium",
        "Co-Factor",
        "Established",
        "Required for ATP-bound reactions and neuromuscular recovery.",
        "Include magnesium-rich sides at dinner or snacks.",
        "NIH ODS",
    ),
    (
        "Alertness vs. Dip Risk Modifiers",
        "caffeine",
        "Timing Modifier",
        "Established",
        "Blocks adenosine receptors for short-term alertness; late intake degrades slow-wave/REM recovery.",
        "Set a personal cutoff 8–10 hours before target bedtime.",
        "Sleep & Caffeine Reviews",
    ),
]

MEAL_PROFILES = [
    (
        "oats_nuts_berries",
        "Rolled Oats, Walnuts & Berries",
        "Morning (07:00–09:00)",
        "Moderate-Glycemic + Fiber/Fat",
        6.0,
        "magnesium,iron,vitamin_b6,tryptophan",
        "Steady morning release; low crash risk if paired with a protein source.",
    ),
    (
        "refined_pastry_latte",
        "Sweet Pastry & Large Latte",
        "Morning (08:00)",
        "High-Glycemic / Low-Fiber",
        7.0,
        "caffeine,tyrosine",
        "Fast initial lift followed by higher mid-morning dip likelihood.",
    ),
    (
        "lentil_veg_bowl",
        "Lentil, Greens & Citrus Grain Bowl",
        "Midday (12:30–13:30)",
        "Balanced Macros",
        4.0,
        "iron,folate,vitamin_b6,magnesium",
        "Strong co-factor coverage; keep tea/coffee spaced from the bowl.",
    ),
    (
        "heavy_white_pasta",
        "Creamy Refined Pasta Bowl",
        "Post-Lunch (13:30)",
        "High-Load / Heavy Lipid",
        3.5,
        "tryptophan,magnesium",
        "Elevated postprandial drowsiness risk during afternoon work blocks.",
    ),
    (
        "eggs_sourdough_avocado",
        "Eggs, Sourdough & Avocado",
        "Late Morning (10:00)",
        "Balanced Protein + Lipid",
        5.5,
        "tyrosine,vitamin_b12,copper,zinc",
        "Supports sustained focus without sharp glycemic swings.",
    ),
    (
        "late_espresso_snack",
        "Dark Chocolate & Double Espresso",
        "Late Afternoon (16:30)",
        "Low-Volume / Stimulant-Heavy",
        1.5,
        "caffeine,magnesium",
        "High sleep-latency risk; swap to herbal tea or water + nuts.",
    ),
]


def build_database(db_path: Path = DB_PATH) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")

        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS nutrients (
                nutrient_id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                role_group TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pathway_links (
                link_id INTEGER PRIMARY KEY AUTOINCREMENT,
                pathway_name TEXT NOT NULL,
                nutrient_id TEXT NOT NULL REFERENCES nutrients(nutrient_id),
                support_role TEXT NOT NULL,
                evidence_tier TEXT NOT NULL,
                mechanism_note TEXT NOT NULL,
                practical_guidance TEXT NOT NULL,
                evidence_source TEXT NOT NULL,
                UNIQUE (pathway_name, nutrient_id, support_role)
            );

            CREATE TABLE IF NOT EXISTS meal_profiles (
                meal_id TEXT PRIMARY KEY,
                meal_name TEXT NOT NULL,
                timing_window TEXT NOT NULL,
                glycemic_profile TEXT NOT NULL,
                caffeine_proximity_hrs REAL NOT NULL,
                key_nutrients TEXT NOT NULL,
                energy_note TEXT NOT NULL
            );
            """
        )

        conn.executemany(
            """
            INSERT OR IGNORE INTO nutrients (nutrient_id, category, role_group)
            VALUES (?, ?, ?);
            """,
            NUTRIENTS,
        )

        conn.executemany(
            """
            INSERT OR IGNORE INTO pathway_links (
                pathway_name, nutrient_id, support_role, evidence_tier,
                mechanism_note, practical_guidance, evidence_source
            )
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            PATHWAY_LINKS,
        )

        conn.executemany(
            """
            INSERT OR IGNORE INTO meal_profiles (
                meal_id, meal_name, timing_window, glycemic_profile,
                caffeine_proximity_hrs, key_nutrients, energy_note
            )
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            MEAL_PROFILES,
        )

        counts = {
            table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ("nutrients", "pathway_links", "meal_profiles")
        }

    print(f"Built {db_path.relative_to(BASE_DIR)} -> {counts}")


if __name__ == "__main__":
    build_database()
