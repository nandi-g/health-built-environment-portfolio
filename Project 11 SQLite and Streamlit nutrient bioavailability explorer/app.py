from pathlib import Path
import sqlite3
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Nutrient Bioavailability & Pairing Explorer",
    page_icon="🌿",
    layout="wide",
)

# Palette aligned with nandi-g.github.io & Project 11 EDA notebook
SAGE = "#5B8A72"
SAGE_DARK = "#3E6250"
SAGE_LIGHT = "#EEF3F0"
TERRACOTTA = "#C96A5B"
TERRACOTTA_LIGHT = "#FAF0EE"

st.markdown(
    f"""
    <style>
        /* Clean container spacing */
        .block-container {{
            padding-top: 2rem;
            padding-bottom: 2.5rem;
        }}
        /* Title accent */
        h1 {{
            color: {SAGE_DARK};
            font-weight: 700;
            letter-spacing: -0.02em;
        }}
        /* Metric card polish */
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
        /* Subtle divider tint */
        hr {{
            border-color: #DDE5E0;
        }}
        /* Pill badges for interaction cards */
        .badge-enhancer {{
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
        .badge-inhibitor {{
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

DB_PATH = Path(__file__).resolve().parent / "data" / "processed" / "bioavailability.db"


@st.cache_data
def load_interactions(db_path: str) -> pd.DataFrame:
    query = """
    SELECT
        ni.interaction_id,
        src.nutrient_name AS modifier_nutrient,
        src.category AS modifier_category,
        ni.interaction_type,
        ni.strength_tier,
        tgt.nutrient_name AS target_nutrient,
        tgt.category AS target_category,
        ni.mechanism_summary,
        ni.practical_guidance,
        ni.evidence_source
    FROM nutrient_interactions ni
    JOIN nutrients src ON ni.source_nutrient_id = src.nutrient_id
    JOIN nutrients tgt ON ni.target_nutrient_id = tgt.nutrient_id
    ORDER BY tgt.nutrient_name, ni.interaction_type DESC, ni.strength_tier;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data
def load_counts(db_path: str) -> pd.DataFrame:
    query = """
    SELECT
        tgt.nutrient_name AS target_nutrient,
        SUM(CASE WHEN ni.interaction_type = 'Synergy / Enhancer' THEN 1 ELSE 0 END) AS Enhancers,
        SUM(CASE WHEN ni.interaction_type = 'Antagonism / Inhibitor' THEN 1 ELSE 0 END) AS Inhibitors
    FROM nutrient_interactions ni
    JOIN nutrients tgt ON ni.target_nutrient_id = tgt.nutrient_id
    GROUP BY tgt.nutrient_name
    ORDER BY (Enhancers + Inhibitors) DESC, target_nutrient;
    """
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data
def load_food_count(db_path: str) -> int:
    with sqlite3.connect(db_path) as conn:
        return int(conn.execute("SELECT COUNT(*) FROM foods").fetchone()[0])


st.title("Nutrient & Mineral Bioavailability Explorer")
st.caption(
    "Relational SQLite + Streamlit reference tool examining micronutrient synergies, "
    "inhibitors, and practical meal-timing rules."
)

if not DB_PATH.exists():
    st.error(
        f"Database not found at `{DB_PATH}`. Run `python load_db.py` first to build "
        "`bioavailability.db`."
    )
    st.stop()

df = load_interactions(str(DB_PATH))
counts_df = load_counts(str(DB_PATH))
food_count = load_food_count(str(DB_PATH))

tab_overview, tab_explorer = st.tabs(["Overview", "Pairing Explorer"])

# ---------------------------------------------------------------------------
# TAB 1: OVERVIEW
# ---------------------------------------------------------------------------
with tab_overview:
    total_enhancers = int(df["interaction_type"].str.contains("Synergy", na=False).sum())
    total_inhibitors = int(df["interaction_type"].str.contains("Antagonism", na=False).sum())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Target Nutrients", df["target_nutrient"].nunique())
    m2.metric("Synergies / Enhancers", total_enhancers)
    m3.metric("Antagonisms / Inhibitors", total_inhibitors)
    m4.metric("USDA Foods Loaded", f"{food_count:,}")

    st.markdown("---")

    chart_col, table_col = st.columns([1.3, 1])

    with chart_col:
        st.subheader("Interactions by Target Nutrient")
        chart_df = counts_df.set_index("target_nutrient")[["Enhancers", "Inhibitors"]]
        st.bar_chart(
            chart_df,
            color=[SAGE, TERRACOTTA],
            horizontal=True,
            height=340,
        )

    with table_col:
        st.subheader("Coverage Summary")
        summary_display = counts_df.copy()
        summary_display["Total"] = summary_display["Enhancers"] + summary_display["Inhibitors"]
        summary_display = summary_display.rename(columns={"target_nutrient": "Target Nutrient"})
        st.dataframe(summary_display, use_container_width=True, hide_index=True, height=340)

    st.info(
        "**Scope note:** This app is an educational portfolio reference built on peer-reviewed "
        "nutrition literature and NIH Office of Dietary Supplements (ODS) guidance—not clinical advice."
    )

# ---------------------------------------------------------------------------
# TAB 2: PAIRING EXPLORER
# ---------------------------------------------------------------------------
with tab_explorer:
    f1, f2 = st.columns(2)
    with f1:
        targets = sorted(df["target_nutrient"].unique())
        selected_target = st.selectbox("Select a target vitamin or mineral", targets)
    with f2:
        strength_options = ["All"] + sorted(df["strength_tier"].unique())
        selected_strength = st.selectbox("Filter by evidence strength", strength_options)

    filtered = df[df["target_nutrient"] == selected_target]
    if selected_strength != "All":
        filtered = filtered[filtered["strength_tier"] == selected_strength]

    enhancers = filtered[filtered["interaction_type"].str.contains("Synergy", na=False)]
    inhibitors = filtered[filtered["interaction_type"].str.contains("Antagonism", na=False)]

    c1, c2 = st.columns(2)
    c1.metric(f"Enhancers for {selected_target}", len(enhancers))
    c2.metric(f"Inhibitors for {selected_target}", len(inhibitors))

    left, right = st.columns(2)

    with left:
        st.subheader("Pair Together (Synergies)")
        if enhancers.empty:
            st.info("No enhancer rows match this filter.")
        else:
            for _, row in enhancers.iterrows():
                with st.expander(f"{row['modifier_nutrient']}  •  {row['strength_tier']}"):
                    st.markdown('<span class="badge-enhancer">Synergy / Enhancer</span>', unsafe_allow_html=True)
                    st.write(f"**Mechanism:** {row['mechanism_summary']}")
                    st.write(f"**Guidance:** {row['practical_guidance']}")
                    st.caption(f"Source: {row['evidence_source']}")

    with right:
        st.subheader("Space Apart / Watch For (Inhibitors)")
        if inhibitors.empty:
            st.info("No inhibitor rows match this filter.")
        else:
            for _, row in inhibitors.iterrows():
                with st.expander(f"{row['modifier_nutrient']}  •  {row['strength_tier']}"):
                    st.markdown('<span class="badge-inhibitor">Antagonism / Inhibitor</span>', unsafe_allow_html=True)
                    st.write(f"**Mechanism:** {row['mechanism_summary']}")
                    st.write(f"**Guidance:** {row['practical_guidance']}")
                    st.caption(f"Source: {row['evidence_source']}")

    st.markdown("---")
    st.subheader("Filtered Interaction Table")
    st.dataframe(
        filtered[
            [
                "modifier_nutrient",
                "interaction_type",
                "strength_tier",
                "practical_guidance",
                "evidence_source",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )