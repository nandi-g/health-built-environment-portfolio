from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Micronutrient Pathways & Cognitive Energy Explorer",
    page_icon="🌿",
    layout="wide",
)

SAGE = "#5B8A72"
SAGE_DARK = "#3E6250"
SAGE_LIGHT = "#EEF3F0"
TERRACOTTA = "#C96A5B"
TERRACOTTA_LIGHT = "#FAF0EE"

st.markdown(
    f"""
    <style>
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 2.5rem;
        }}
        h1 {{
            color: {SAGE_DARK};
            font-weight: 700;
            letter-spacing: -0.02em;
        }}
        div[data-testid="stMetric"] {{
            background-color: {SAGE_LIGHT};
            border: 1px solid #D5E1DA;
            border-radius: 10px;
            padding: 14px 18px;
        }}
        div[data-testid="stMetricLabel"] {{
            color: {SAGE_DARK};
            font-weight: 600;
        }}
        hr {{
            border-color: #DDE5E0;
        }}
        .pill-sage {{
            display: inline-block;
            background-color: {SAGE_LIGHT};
            color: {SAGE_DARK};
            border: 1px solid {SAGE};
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 6px;
        }}
        .pill-terra {{
            display: inline-block;
            background-color: {TERRACOTTA_LIGHT};
            color: #8C3F33;
            border: 1px solid {TERRACOTTA};
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 6px;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

DB_PATH = Path(__file__).resolve().parent / "data" / "processed" / "pathways.db"


@st.cache_data
def load_pathway_links(db_path: str) -> pd.DataFrame:
    query = """
    SELECT
        pl.link_id,
        pl.pathway_name,
        pl.nutrient_id,
        n.category,
        n.role_group,
        pl.support_role,
        pl.evidence_tier,
        pl.mechanism_note,
        pl.practical_guidance,
        pl.evidence_source
    FROM pathway_links pl
    JOIN nutrients n ON n.nutrient_id = pl.nutrient_id
    ORDER BY pl.pathway_name, pl.evidence_tier, pl.nutrient_id;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data
def load_pathway_counts(db_path: str) -> pd.DataFrame:
    query = """
    SELECT
        pathway_name,
        SUM(CASE WHEN evidence_tier = 'Established' THEN 1 ELSE 0 END) AS Established,
        SUM(CASE WHEN evidence_tier IN ('Moderate', 'Exploratory') THEN 1 ELSE 0 END) AS Moderate_or_Exploratory,
        COUNT(*) AS Total
    FROM pathway_links
    GROUP BY pathway_name
    ORDER BY Total DESC, pathway_name;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data
def load_meals(db_path: str) -> pd.DataFrame:
    query = """
    SELECT
        meal_id,
        meal_name,
        timing_window,
        glycemic_profile,
        caffeine_proximity_hrs,
        key_nutrients,
        energy_note
    FROM meal_profiles
    ORDER BY meal_name;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


def classify_meal_risk(glycemic_profile: str, caffeine_hrs: float) -> tuple[str, str]:
    flags: list[str] = []
    if caffeine_hrs < 4.0:
        flags.append("Late-day caffeine cutoff risk (<4h before wind-down)")
    if glycemic_profile.startswith(("High-Glycemic", "High-Load")):
        flags.append("Elevated glycemic/postprandial dip risk")
    if not flags:
        return "Aligned", "Balanced timing and glycemic profile for steady alertness."
    return "Watch Window", " • ".join(flags)


st.title("Micronutrient Pathways & Cognitive Energy Explorer")
st.caption(
    "SQLite + Streamlit reference modeling amino-acid precursors, enzymatic co-factors, "
    "and meal-timing trade-offs without clinical claims."
)

if not DB_PATH.exists():
    st.error(
        f"Database not found at `{DB_PATH}`. Run `python load_pathway_db.py` first to build "
        "`pathways.db`."
    )
    st.stop()

links_df = load_pathway_links(str(DB_PATH))
counts_df = load_pathway_counts(str(DB_PATH))
meals_df = load_meals(str(DB_PATH))

tab_overview, tab_auditor = st.tabs(["Overview", "Meal & Focus Auditor"])

# ---------------------------------------------------------------------------
# TAB 1: OVERVIEW
# ---------------------------------------------------------------------------
with tab_overview:
    established_count = int((links_df["evidence_tier"] == "Established").sum())
    other_tier_count = int((links_df["evidence_tier"] != "Established").sum())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Pathways Modeled", links_df["pathway_name"].nunique())
    m2.metric("Nutrients Mapped", links_df["nutrient_id"].nunique())
    m3.metric("Established Links", established_count)
    m4.metric("Meal Profiles", len(meals_df))

    st.markdown("---")

    chart_col, table_col = st.columns([1.25, 1])

    with chart_col:
        st.subheader("Evidence Tiers by Pathway")
        chart_df = counts_df.set_index("pathway_name")[
            ["Established", "Moderate_or_Exploratory"]
        ].rename(columns={"Moderate_or_Exploratory": "Moderate / Exploratory"})
        st.bar_chart(
            chart_df,
            color=[SAGE, TERRACOTTA],
            horizontal=True,
            height=300,
        )

    with table_col:
        st.subheader("Pathway Coverage")
        display_counts = counts_df.rename(
            columns={
                "pathway_name": "Pathway",
                "Moderate_or_Exploratory": "Mod / Exp",
            }
        )
        st.dataframe(display_counts, width="stretch", hide_index=True, height=300)

    st.info(
        "**Scope note:** Educational portfolio model only. Foods support synthesis pathways "
        "and energy stability indirectly; they do not act as clinical treatments or direct "
        "brain-hormone switches."
    )

# ---------------------------------------------------------------------------
# TAB 2: MEAL & FOCUS AUDITOR
# ---------------------------------------------------------------------------
with tab_auditor:
    c1, c2 = st.columns(2)
    with c1:
        selected_meal_name = st.selectbox("Select a meal profile", meals_df["meal_name"].tolist())
    with c2:
        tier_filter = st.selectbox(
            "Filter pathway links by evidence tier",
            ["All"] + sorted(links_df["evidence_tier"].unique().tolist()),
        )

    meal_row = meals_df[meals_df["meal_name"] == selected_meal_name].iloc[0]
    status_label, status_detail = classify_meal_risk(
        meal_row["glycemic_profile"], float(meal_row["caffeine_proximity_hrs"])
    )

    k1, k2, k3 = st.columns(3)
    k1.metric("Timing Window", meal_row["timing_window"])
    k2.metric("Caffeine Buffer", f"{meal_row['caffeine_proximity_hrs']:.1f} hrs")
    k3.metric("Audit Status", status_label)

    badge_class = "pill-sage" if status_label == "Aligned" else "pill-terra"
    st.markdown(
        f'<span class="{badge_class}">{status_label}</span> {status_detail}',
        unsafe_allow_html=True,
    )
    st.write(f"**Glycemic / Macro Profile:** {meal_row['glycemic_profile']}")
    st.write(f"**Energy Note:** {meal_row['energy_note']}")

    meal_nutrients = [
        token.strip().lower()
        for token in str(meal_row["key_nutrients"]).split(",")
        if token.strip()
    ]
    matched = links_df[links_df["nutrient_id"].isin(meal_nutrients)]
    if tier_filter != "All":
        matched = matched[matched["evidence_tier"] == tier_filter]

    st.markdown("---")
    st.subheader("Matched Nutrient-to-Pathway Links")

    if matched.empty:
        st.info("No pathway links match this meal and evidence-tier filter.")
    else:
        for _, row in matched.iterrows():
            header = (
                f"{row['nutrient_id']} → {row['pathway_name']} "
                f"({row['support_role']} • {row['evidence_tier']})"
            )
            with st.expander(header):
                st.write(f"**Role Group:** {row['role_group']}")
                st.write(f"**Mechanism:** {row['mechanism_note']}")
                st.write(f"**Guidance:** {row['practical_guidance']}")
                st.caption(f"Source: {row['evidence_source']}")

    st.markdown("---")
    st.subheader("All Meal Profiles Reference")
    st.dataframe(
        meals_df[
            [
                "meal_name",
                "timing_window",
                "glycemic_profile",
                "caffeine_proximity_hrs",
                "key_nutrients",
            ]
        ],
        width="stretch",
        hide_index=True,
    )
