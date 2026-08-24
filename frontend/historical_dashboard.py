import streamlit as st
import pandas as pd
import plotly.express as px


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(

    page_title="AMC Historical Analytics",


    layout="wide"

)


# =====================================================
# DATA SOURCE
# =====================================================

DATA_FILE = (
    "Data/historical_telemetry.csv"
)


# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():

    df = pd.read_csv(
        DATA_FILE
    )

    return df


try:

    df = load_data()

except Exception as e:

    st.error(
        "Could not load historical telemetry data."
    )

    st.write(e)

    st.stop()


# =====================================================
# TITLE
# =====================================================

st.title(
    "📊 AMC Historical Analytics"
)

st.subheader(
    "Transformer Cold-Storage Data Analysis"
)

st.caption(
    "Historical transformer telemetry and condition analysis"
)


# =====================================================
# DATA INFORMATION
# =====================================================

st.divider()

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Total Records",
        f"{len(df):,}"
    )


with col2:

    st.metric(
        "Transformers",
        df["transformer_id"].nunique()
    )


with col3:

    st.metric(
        "Data Columns",
        len(df.columns)
    )


with col4:

    st.metric(
        "Data Status",
        "COLD STORAGE"
    )


# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.header(
    "Filters"
)


# -----------------------------------------------------
# TRANSFORMER FILTER
# -----------------------------------------------------

transformer_options = sorted(

    df["transformer_id"]
    .dropna()
    .unique()

)


selected_transformers = st.sidebar.multiselect(

    "Transformer",

    transformer_options,

    default=transformer_options

)


# -----------------------------------------------------
# SCENARIO FILTER
# -----------------------------------------------------

if "scenario" in df.columns:

    scenario_options = sorted(

        df["scenario"]
        .dropna()
        .unique()

    )

    selected_scenarios = st.sidebar.multiselect(

        "Scenario",

        scenario_options,

        default=scenario_options

    )

else:

    selected_scenarios = []


# =====================================================
# APPLY FILTERS
# =====================================================

filtered_df = df.copy()


filtered_df = filtered_df[
    filtered_df["transformer_id"]
    .isin(selected_transformers)
]


if "scenario" in filtered_df.columns:

    filtered_df = filtered_df[
        filtered_df["scenario"]
        .isin(selected_scenarios)
    ]


# =====================================================
# FILTERED DATA SUMMARY
# =====================================================

st.divider()

st.subheader(
    "Filtered Dataset"
)

st.write(
    f"{len(filtered_df):,} records selected"
)


# =====================================================
# HEALTH OVERVIEW
# =====================================================

if "health_index" in filtered_df.columns:

    st.subheader(
        "❤️ Health Index Overview"
    )


    avg_health = (
        filtered_df["health_index"]
        .mean()
    )


    min_health = (
        filtered_df["health_index"]
        .min()
    )


    max_health = (
        filtered_df["health_index"]
        .max()
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Average Health",
            f"{avg_health:.1f}"
        )


    with col2:

        st.metric(
            "Minimum Health",
            f"{min_health:.1f}"
        )


    with col3:

        st.metric(
            "Maximum Health",
            f"{max_health:.1f}"
        )


# =====================================================
# HEALTH BY TRANSFORMER
# =====================================================

if "health_index" in filtered_df.columns:

    health_summary = (

        filtered_df
        .groupby("transformer_id")[
            "health_index"
        ]
        .mean()
        .reset_index()

    )


    fig = px.bar(

        health_summary,

        x="transformer_id",

        y="health_index",

        title="Average Health Index by Transformer",

        labels={

            "transformer_id":
                "Transformer",

            "health_index":
                "Average Health Index"

        }

    )


    fig.update_layout(
        yaxis_range=[0, 100]
    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# TEMPERATURE ANALYSIS
# =====================================================

if "temperature_c" in filtered_df.columns:

    st.subheader(
        "🌡️ Temperature Analysis"
    )


    fig = px.line(

        filtered_df,

        x="timestamp",

        y="temperature_c",

        color="transformer_id",

        title="Historical Transformer Temperature"

    )


    fig.update_layout(

        xaxis_title="Time",

        yaxis_title="Temperature (°C)"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# LOAD ANALYSIS
# =====================================================

if "load_percent" in filtered_df.columns:

    st.subheader(
        "⚡ Load Analysis"
    )


    fig = px.line(

        filtered_df,

        x="timestamp",

        y="load_percent",

        color="transformer_id",

        title="Historical Transformer Load"

    )


    fig.update_layout(

        xaxis_title="Time",

        yaxis_title="Load (%)"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# VOLTAGE ANALYSIS
# =====================================================

if "voltage_kv" in filtered_df.columns:

    st.subheader(
        "🔌 Voltage Analysis"
    )


    fig = px.line(

        filtered_df,

        x="timestamp",

        y="voltage_kv",

        color="transformer_id",

        title="Historical Transformer Voltage"

    )


    fig.update_layout(

        xaxis_title="Time",

        yaxis_title="Voltage (kV)"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# VIBRATION ANALYSIS
# =====================================================

if "vibration_mm_s" in filtered_df.columns:

    st.subheader(
        "〽️ Vibration Analysis"
    )


    fig = px.line(

        filtered_df,

        x="timestamp",

        y="vibration_mm_s",

        color="transformer_id",

        title="Historical Transformer Vibration"

    )


    fig.update_layout(

        xaxis_title="Time",

        yaxis_title="Vibration (mm/s)"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# SCENARIO DISTRIBUTION
# =====================================================

if "scenario" in filtered_df.columns:

    st.subheader(
        "🚨 Operating Scenario Distribution"
    )


    scenario_counts = (

        filtered_df["scenario"]
        .value_counts()
        .reset_index()

    )


    scenario_counts.columns = [

        "scenario",

        "count"

    ]


    fig = px.pie(

        scenario_counts,

        names="scenario",

        values="count",

        title="Historical Operating Scenarios"

    )


    st.plotly_chart(

        fig,

        use_container_width=True

    )


# =====================================================
# DATA TABLE
# =====================================================

st.divider()

st.subheader(
    "Historical Telemetry Records"
)


st.dataframe(

    filtered_df,

    use_container_width=True,

    height=400

)