# Health Informatics & Healthy Built-Environment Portfolio

A Python portfolio exploring how **nutrition and recovery habits**, **indoor environments (lighting, acoustics, scent, air quality, and spatial redesign)**, and **healthcare access friction** relate to human wellbeing and operational outcomes.

Built using reproducible workflows in VS Code with `pandas`, `numpy`, `matplotlib`, `seaborn`, and `scikit-learn`, emphasizing data quality auditing, relational joins, composite/lagged feature engineering, clear visualizations, and concise documentation.

---

## 🗂️ Portfolio Overview (Projects 1–10)

| #            | Project Title                                                                                             | Core Focus                              | Key Technical & Analytical Skills                                         |
| :----------- | :-------------------------------------------------------------------------------------------------------- | :-------------------------------------- | :------------------------------------------------------------------------ |
| **01** | Nutrition & Macronutrients EDA (https://github.com/nandi-g/nutrition-glycemic-eda)                        | Dietary balance & nutrient patterns     | Exploratory data analysis, group summaries, distribution plots            |
| **02** | Metabolic Risk Exploration (https://github.com/nandi-g/metabolic-risk-eda)                                | Cardiometabolic & lifestyle indicators  | Feature inspection, risk grouping, correlation analysis                   |
| **03** | Lifestyle & Sleep Patterns (https://github.com/nandi-g/lifestyle-health-eda)                              | Sleep & daily routine associations      | Multi-variable comparisons, trend visualization                           |
| **04** | Built Environment EDA (https://github.com/nandi-g/built-environment-health-eda)                           | Indoor spatial & environmental baseline | Environment profiling, comparative summaries, visual EDA                  |
| **05** | Noise Exposure & Cognitive Recovery (https://github.com/nandi-g/noise-cognitive-recovery-eda)             | Acoustic spikes & recovery dynamics     | Rolling windows, time-series recovery patterns, visual storytelling       |
| **06** | Sensory Environment & Mindfulness (https://github.com/nandi-g/sensory-environment-mindfulness-eda)        | Room stress, scent type & intensity     | Multi-factor interaction tables, threshold plots, correlation heatmaps    |
| **07** | Indoor Air Quality, Thermal Comfort & Focus (https://github.com/nandi-g/indoor-air-thermal-focus-eda)     | Temperature, humidity, CO₂ & focus     | Multi-table merges (`pd.merge`), missingness & sensor outlier cleaning  |
| **08** | Before-and-After Room Redesign Impact (https://github.com/nandi-g/before-after-room-redesign-eda)         | Pre/post spatial changes & wellness     | Paired pre/post deltas (`After - Before`), composite `0–100` scoring |
| **09** | Healthcare Clinic Flow & Preventive Access (https://github.com/nandi-g/clinic-flow-preventive-access-eda) | Lead/wait/commute times & no-shows      | Text standardization, modality-aware imputation, friction risk tiers      |
| **10** | Nutrition Timing & Next-Day Recovery (https://github.com/nandi-g/nutrition-timing-recovery-modeling-eda)  | Meal/caffeine timing & hydration        | Per-user lagged features (`.shift(1)`), `LogisticRegression` baseline |

---

## 🧱 Technical Standards Across Repositories

- **Privacy & Hygiene:** Raw datasets are excluded via `.gitignore` (`data/raw/*`); notebooks use fixed random seeds (`np.random.seed(42)`) for reproducibility and export cleaned datasets to `data/processed/`.
- **Interpretability:** Every project pairs code with Markdown notes and a `README.md` explaining methodology, visual findings, and analytical caveats (such as correlation vs. causation and class imbalance).
- **Workflow:** Developed incrementally in VS Code using isolated Python virtual environments.

---

## 🔭 Ongoing Roadmap (Projects 11+)

- Incorporating real-world open health and environmental datasets
- Adding SQL (`sqlite3` / DuckDB) querying workflows alongside `pandas`
- Building lightweight interactive dashboards (e.g., Streamlit) for selected scoring and risk models

* ### **Project 11 — Nutrient & Mineral Bioavailability Explorer:**

  Relational SQLite schema (`nutrients`, `nutrient_interactions`, `foods`, `food_nutrients`), self-join SQL audit queries, EDA notebook, and a Streamlit pairing explorer covering 8 target nutrients (6 enhancers, 7 inhibitors) with evidence-cited meal-timing guidance.

* ### **Project 12 — Micronutrient Pathways, Cognitive Energy & Focus Explorer:**

  Relational SQLite schema (`nutrients`, `pathway_links`, `meal_profiles`), SQL audit queries, verification notebook, and a two-tab Streamlit explorer mapping 10 nutrients across 4 pathways (9 established links, 3 moderate/exploratory) and 6 meal scenarios with glycemic dip and caffeine cutoff flags—framed strictly as non-clinical, educational analysis.

* ### **Project 13 — Unstructured Recipe & Pairing Pipeline (Pydantic, Python, MongoDB):**

  Schema-validated document pipeline modeling nested recipe ingredients, timing windows, and caffeine/non-heme-iron/phytate pairing flags. Supports optional live MongoDB bulk upserts and `$addFields`/`$project` aggregation when `MONGODB_URI` is set, with a deterministic local dry-run fallback (educational/non-clinical framing).
