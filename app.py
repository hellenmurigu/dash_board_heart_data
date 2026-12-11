import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="FHS Health Data Explorer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Framingham Heart Study Data Explorer")
st.caption("An interactive dashboard for exploring cardiovascular risk factors and follow-up outcomes.")

DEFAULT_FILE = Path(__file__).parent / "fhs.csv"

@st.cache_data
def load_data(uploaded_file=None):
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    if DEFAULT_FILE.exists():
        return pd.read_csv(DEFAULT_FILE)
    return None

uploaded_file = st.sidebar.file_uploader("Upload fhs.csv (optional)", type=["csv"])
df = load_data(uploaded_file)

if df is None:
    st.warning("No dataset found. Upload your fhs.csv file in the sidebar, or place fhs.csv in the same folder as app.py.")
    st.stop()

# Clean column labels without changing the original data values.
df.columns = df.columns.astype(str).str.strip()
st.sidebar.success(f"Dataset loaded: {len(df):,} records, {len(df.columns)} columns")

# The supplied file contains repeated examination measurements (suffixes 1, 2 and 3).
baseline_numeric = [
    c for c in ["age1", "totchol1", "sysbp1", "diabp1", "bmi1",
                "heartrte1", "glucose1", "cigpday1"] if c in df.columns
]
baseline_categorical = [
    c for c in ["sex1", "cursmoke1", "diabetes1", "bpmeds1",
                "prevchd1", "prevap1", "prevmi1", "prevstrk1", "prevhyp1"] if c in df.columns
]
outcome_cols = [
    c for c in ["death", "angina", "hospmi", "mi_fchd", "anychd",
                "stroke", "cvd", "hyperten"] if c in df.columns
]

# Sidebar filters
st.sidebar.header("Filters")
filtered = df.copy()

if "sex1" in filtered.columns:
    sex_values = sorted(filtered["sex1"].dropna().astype(str).unique().tolist())
    selected_sex = st.sidebar.multiselect("Baseline sex", sex_values, default=sex_values)
    if selected_sex:
        filtered = filtered[filtered["sex1"].astype(str).isin(selected_sex)]

if "age1" in filtered.columns and filtered["age1"].notna().any():
    min_age = int(filtered["age1"].min())
    max_age = int(filtered["age1"].max())
    age_range = st.sidebar.slider("Baseline age range", min_age, max_age, (min_age, max_age))
    filtered = filtered[filtered["age1"].between(age_range[0], age_range[1])]

if "cursmoke1" in filtered.columns:
    smoke_values = sorted(filtered["cursmoke1"].dropna().astype(str).unique().tolist())
    selected_smoking = st.sidebar.multiselect("Baseline smoking status", smoke_values, default=smoke_values)
    if selected_smoking:
        filtered = filtered[filtered["cursmoke1"].astype(str).isin(selected_smoking)]

if "diabetes1" in filtered.columns:
    diabetes_values = sorted(filtered["diabetes1"].dropna().astype(str).unique().tolist())
    selected_diabetes = st.sidebar.multiselect("Baseline diabetes status", diabetes_values, default=diabetes_values)
    if selected_diabetes:
        filtered = filtered[filtered["diabetes1"].astype(str).isin(selected_diabetes)]

# Overview
tab_overview, tab_explore, tab_outcomes, tab_missing, tab_data = st.tabs(
    ["Overview", "Explore variables", "Outcomes", "Data quality", "View / download data"]
)

with tab_overview:
    st.subheader("Dataset overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Records after filters", f"{len(filtered):,}")
    c2.metric("Variables", f"{df.shape[1]:,}")
    c3.metric("Baseline mean age", f"{filtered['age1'].mean():.1f}" if "age1" in filtered and filtered["age1"].notna().any() else "N/A")
    c4.metric("Missing cells", f"{int(filtered.isna().sum().sum()):,}")

    st.markdown(
        """
        This dataset contains participant-level records, baseline measurements (variables ending in `1`),
        later examination measurements (ending in `2` and `3`), cardiovascular outcomes, and follow-up
        time variables. The dashboard focuses on descriptive exploration; it does not diagnose disease
        or provide individual medical risk predictions.
        """
    )

    if outcome_cols:
        outcome_summary = pd.DataFrame({
            "Outcome": outcome_cols,
            "Yes": [(filtered[c].astype(str).str.lower() == "yes").sum() for c in outcome_cols],
            "No": [(filtered[c].astype(str).str.lower() == "no").sum() for c in outcome_cols]
        })
        outcome_summary["Yes (%)"] = np.where(
            (outcome_summary["Yes"] + outcome_summary["No"]) > 0,
            100 * outcome_summary["Yes"] / (outcome_summary["Yes"] + outcome_summary["No"]),
            np.nan
        )
        st.subheader("Recorded outcome counts")
        st.dataframe(outcome_summary.round(1), use_container_width=True, hide_index=True)

with tab_explore:
    st.subheader("Explore a variable")
    available = baseline_numeric + baseline_categorical
    if available:
        chosen = st.selectbox("Choose a baseline variable", available)
        series = filtered[chosen].dropna()
        if pd.api.types.is_numeric_dtype(filtered[chosen]):
            left, right = st.columns(2)
            with left:
                fig = px.histogram(filtered, x=chosen, nbins=30, title=f"Distribution of {chosen}")
                st.plotly_chart(fig, use_container_width=True)
            with right:
                fig = px.box(filtered, y=chosen, points="outliers", title=f"Boxplot of {chosen}")
                st.plotly_chart(fig, use_container_width=True)
            stats = series.describe().to_frame("Value")
            st.dataframe(stats.round(2), use_container_width=True)
        else:
            counts = filtered[chosen].fillna("Missing").astype(str).value_counts().rename_axis("Category").reset_index(name="Count")
            fig = px.bar(counts, x="Category", y="Count", text="Count", title=f"Counts for {chosen}")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No recognized baseline variables were found.")

    st.divider()
    st.subheader("Compare a numeric measure by group")
    numeric_options = [c for c in baseline_numeric if filtered[c].notna().any()]
    group_options = [c for c in baseline_categorical if filtered[c].nunique(dropna=True) > 1]
    if numeric_options and group_options:
        col_a, col_b = st.columns(2)
        with col_a:
            measure = st.selectbox("Numeric measure", numeric_options, key="compare_measure")
        with col_b:
            group = st.selectbox("Group variable", group_options, key="compare_group")
        fig = px.box(filtered, x=group, y=measure, points="outliers", title=f"{measure} by {group}")
        st.plotly_chart(fig, use_container_width=True)

with tab_outcomes:
    st.subheader("Cardiovascular outcomes")
    if outcome_cols:
        outcome_choice = st.selectbox("Select outcome", outcome_cols)
        outcome_counts = filtered[outcome_choice].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Count")
        fig = px.bar(outcome_counts, x="Status", y="Count", text="Count", title=f"{outcome_choice}: recorded status")
        st.plotly_chart(fig, use_container_width=True)

        if "age1" in filtered.columns:
            outcome_age = filtered[["age1", outcome_choice]].dropna().copy()
            outcome_age[outcome_choice] = outcome_age[outcome_choice].astype(str)
            fig = px.box(outcome_age, x=outcome_choice, y="age1", points="outliers",
                         title=f"Baseline age by {outcome_choice} status")
            st.plotly_chart(fig, use_container_width=True)
        st.caption("These are descriptive associations in the supplied dataset, not evidence that one variable causes another.")
    else:
        st.info("No recognized outcome columns were found.")

    st.subheader("Follow-up time variables")
    time_options = [c for c in ["timeap", "timemi", "timemifc", "timechd", "timestrk", "timecvd", "timedth", "timehyp"] if c in filtered.columns]
    if time_options:
        selected_time = st.selectbox("Choose a follow-up time variable", time_options)
        fig = px.histogram(filtered, x=selected_time, nbins=30, title=f"Distribution of {selected_time}")
        st.plotly_chart(fig, use_container_width=True)
        st.write(filtered[selected_time].describe().to_frame("Value").round(2))

with tab_missing:
    st.subheader("Missing-data assessment")
    missing = filtered.isna().sum().sort_values(ascending=False)
    missing = missing[missing > 0]
    if len(missing):
        missing_df = pd.DataFrame({
            "Variable": missing.index,
            "Missing count": missing.values,
            "Missing (%)": (100 * missing.values / max(len(filtered), 1)).round(2)
        })
        st.dataframe(missing_df, use_container_width=True, hide_index=True)
        fig = px.bar(missing_df.head(25).sort_values("Missing (%)"), x="Missing (%)", y="Variable",
                     orientation="h", title="Variables with the most missing values (top 25)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No missing values in the filtered records.")

    st.caption("Missing values are displayed as missing; this app does not automatically impute or replace them.")

with tab_data:
    st.subheader("Filtered records")
    st.write(f"Showing {len(filtered):,} records.")
    st.dataframe(filtered, use_container_width=True, height=420)
    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered data as CSV",
        data=csv_bytes,
        file_name="fhs_filtered.csv",
        mime="text/csv"
    )

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit, pandas and Plotly.")
