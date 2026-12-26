# Micronutrient Pathways, Cognitive Energy & Focus Explorer (Project 12)

A relational **SQLite + Streamlit** portfolio project examining how micronutrient **pathway co-factors**, **amino-acid precursors**, and **meal-timing dynamics** align with steady alertness, focus, and afternoon energy dips.

## Research Question

> *Which micronutrient co-factors, amino-acid precursors, and meal-timing patterns support neurotransmitter synthesis pathways and steady energy—without overclaiming that individual foods directly "trigger" brain hormone spikes?*

## Scientific Framing & Scope Guardrails

Foods do not act like on/off switches for brain serotonin, dopamine, or cortisol; central neurotransmitter levels are tightly regulated behind the blood-brain barrier. Instead, this project models what nutrition literature supports well:

* **Precursor & Co-Factor Support:** Amino-acid precursors (e.g., tryptophan, tyrosine) and enzymatic co-factors (e.g., Vitamin B6, B12, folate, iron, zinc, magnesium).
* **Glycemic & Meal-Timing Dynamics:** Meal composition (protein/fiber/lipid balance vs. refined carbohydrate load) and timing proximity to sleep/caffeine windows.
* **Evidence-Strength Tiers:** Every pathway link is tagged with a strength tier and concise mechanism note so exploratory links are never conflated with established co-factor roles.

> **Disclaimer:** This project is an **educational and analytical reference tool**, not medical, psychiatric, or clinical nutrition advice.

## Project Structure

```text
├── .gitignore
├── README.md
├── load_pathway_db.py                        # Initializes SQLite DB & loads seed tables
├── app.py                                    # Streamlit explorer (Overview & Meal Auditor)
├── sql/
│   └── pathway_queries.sql                   # Co-factor coverage & dip-risk SQL queries
├── notebooks/
│   └── no_1_pathways_energy_eda.ipynb        # SQL verification & seaborn visualizations
└── data/
    └── processed/                            # Local pathways.db (ignored by Git)
```

---

## Database Schema (**data/processed/pathways.db**)

- **nutrients** — Vitamins, minerals, amino-acid precursors, and alertness modifiers (***nutrient_id, nutrient_name, category, role_group**).
- **pathway_links** — Evidence-tiered mapping between nutrients and focus/energy pathways (**pathway_name, nutrient_id, support_role, evidence_tier, mechanism_note, practical_guidance, evidence_source**).
- **meal_profiles** — Curated starter meal scenarios with timing windows, macro balance tags, caffeine proximity, and dip-risk flags (**meal_id, meal_name, timing_window, glycemic_profile, caffeine_proximity_hrs, key_nutrients, energy_note**).

---

## Key Pathways Modeled

- **Serotonin Synthesis Support** (Tryptophan, Vitamin B6, Iron, Magnesium, Folate)
- **Catecholamine / Dopamine Co-Factors** (Tyrosine, Iron, Vitamin B6, Copper)
- **Cellular Energy & Focus Maintenance** (Vitamin B12, Iron, Magnesium, Complex Carbohydrates + Protein/Fat)
- **Alertness vs. Dip Risk Modifiers** (Caffeine cutoff proximity, heavy refined-carb lunches, hydration/electrolyte balance)

---

## Dashboard Features

- Overview Tab: High-level metrics (modeled nutrients, pathway links, meal scenarios), evidence-tier breakdown, and a sage-green (#5B8A72) / terracotta (#C96A5B) summary chart aligned with my nandi-g portfolio theme.
- Meal & Focus Auditor Tab: Select a meal profile and timing window to inspect co-factor coverage, afternoon dip-risk flags, caffeine cutoff warnings, and practical, low-friction adjustments.

---

## How to Run Locally

1. **Build the SQLite database:**
   **Bash**
   python load_pathway_db.py
2. **Launch the Streamlit explorer:**
   **Bash**
   python -m streamlit run app.py

---

## Scope and Limitations

- The starter meal profiles and pathway records are curated for educational exploration and reproducibility — they are not individualized dietary prescription or clinical diagnosis.
- Real-world alertness, mood, and energy depend heavily on sleep debt, stress load, physical activity, overall health status, and total daily intake rather than any single meal.

---
