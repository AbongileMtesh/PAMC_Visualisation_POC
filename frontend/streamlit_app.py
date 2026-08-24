import streamlit as st
import requests
import plotly.graph_objects as go
from collections import deque
from datetime import datetime


# =====================================================
# CONFIGURATION
# =====================================================

API_URL = "http://127.0.0.1:8000/telemetry"

MAX_POINTS = 60


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AMC Operations Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# SESSION STATE
# =====================================================

if "history" not in st.session_state:

    st.session_state.history = {}


if "events" not in st.session_state:

    st.session_state.events = []


if "previous_conditions" not in st.session_state:

    st.session_state.previous_conditions = {}


# =====================================================
# API CONNECTION
# =====================================================

try:

    response = requests.get(
        API_URL,
        timeout=2
    )

    response.raise_for_status()

    data = response.json()

except requests.exceptions.RequestException:

    st.error(
        "Unable to connect to AMC Telemetry API."
    )

    st.info(
        "Make sure FastAPI is running on port 8000."
    )

    st.stop()


# =====================================================
# DATA
# =====================================================

transformers = data["transformers"]

api_timestamp = data["timestamp"]


# =====================================================
# INITIALISE HISTORY
# =====================================================

for transformer_id in transformers:

    if transformer_id not in st.session_state.history:

        st.session_state.history[transformer_id] = {

            "time": deque(maxlen=MAX_POINTS),

            "temperature": deque(maxlen=MAX_POINTS),

            "load": deque(maxlen=MAX_POINTS),

            "voltage": deque(maxlen=MAX_POINTS),

            "vibration": deque(maxlen=MAX_POINTS),

            "health": deque(maxlen=MAX_POINTS)

        }


# =====================================================
# UPDATE HISTORY
# =====================================================

for transformer_id, telemetry in transformers.items():

    history = st.session_state.history[
        transformer_id
    ]

    history["time"].append(
        telemetry["timestamp"]
    )

    history["temperature"].append(
        telemetry["temperature_c"]
    )

    history["load"].append(
        telemetry["load_percent"]
    )

    history["voltage"].append(
        telemetry["voltage_kv"]
    )

    history["vibration"].append(
        telemetry["vibration_mm_s"]
    )

    history["health"].append(
        telemetry["health_index"]
    )


# =====================================================
# EVENT DETECTION
# =====================================================

for transformer_id, telemetry in transformers.items():

    current_condition = telemetry["condition"]

    previous_condition = (
        st.session_state.previous_conditions
        .get(transformer_id)
    )

    if (
        previous_condition is not None
        and current_condition != previous_condition
    ):

        event = {

            "timestamp":
                telemetry["timestamp"],

            "transformer":
                transformer_id,

            "scenario":
                telemetry["scenario"],

            "condition":
                current_condition,

            "health":
                telemetry["health_index"],

            "temperature":
                telemetry["temperature_c"],

            "load":
                telemetry["load_percent"]

        }

        st.session_state.events.insert(
            0,
            event
        )

        st.session_state.events = (
            st.session_state.events[:50]
        )


    st.session_state.previous_conditions[
        transformer_id
    ] = current_condition


# =====================================================
# HEADER
# =====================================================

st.title(
    "⚡ Asset Management Centre"
)

st.caption(
    "Transformer Condition Monitoring & Near-Real-Time Telemetry"
)


col1, col2, col3 = st.columns(
    [6, 2, 2]
)


with col1:

    st.markdown(
        "### Transformer Operations Dashboard"
    )


with col2:

    st.success(
        "● SYSTEM ONLINE"
    )


with col3:

    st.caption(
        f"Last update: {api_timestamp}"
    )


# =====================================================
# KPI CALCULATIONS
# =====================================================

total_assets = len(transformers)

normal_assets = sum(

    1

    for telemetry in transformers.values()

    if telemetry["condition"] == "NORMAL"

)

warning_assets = sum(

    1

    for telemetry in transformers.values()

    if telemetry["condition"] == "Look Into It"

)

critical_assets = sum(

    1

    for telemetry in transformers.values()

    if telemetry["condition"] == "CRITICAL"

)


# =====================================================
# KPI CARDS
# =====================================================

st.divider()

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "TOTAL ASSETS",
        total_assets
    )


with col2:

    st.metric(
        "NORMAL",
        normal_assets
    )


with col3:

    st.metric(
        "Look Into It",
        warning_assets
    )


with col4:

    st.metric(
        "CRITICAL",
        critical_assets
    )


# =====================================================
# ASSET STATUS + EVENTS
# =====================================================

st.divider()

left, right = st.columns(
    [2, 1]
)


# =====================================================
# ASSET HEALTH
# =====================================================

with left:

    st.subheader(
        "Asset Health"
    )

    for transformer_id, telemetry in transformers.items():

        health = telemetry["health_index"]

        condition = telemetry["condition"]


        if condition == "NORMAL":

            icon = "🟢"

        elif condition == "WARNING":

            icon = "🟡"

        else:

            icon = "🔴"


        col1, col2, col3 = st.columns(
            [2, 5, 1]
        )


        with col1:

            st.write(
                f"{icon} **{transformer_id}**"
            )


        with col2:

            st.progress(
                min(
                    max(
                        int(health),
                        0
                    ),
                    100
                )
            )


        with col3:

            st.write(
                f"**{health:.1f}**"
            )


# =====================================================
# ACTIVE EVENTS
# =====================================================

with right:

    st.subheader(
        "🚨 Active Events"
    )


    active_events = []


    for transformer_id, telemetry in transformers.items():

        if telemetry["condition"] != "NORMAL":

            active_events.append(
                telemetry
            )


    if not active_events:

        st.success(
            "No active events"
        )


    else:

        for telemetry in active_events:

            if telemetry["condition"] == "CRITICAL":

                st.error(

                    f"🔴 **{telemetry['transformer_id']}**\n\n"
                    f"{telemetry['scenario'].upper()} EVENT\n\n"
                    f"Health: {telemetry['health_index']}"

                )

            else:

                st.warning(

                    f"🟡 **{telemetry['transformer_id']}**\n\n"
                    f"{telemetry['scenario'].upper()} EVENT\n\n"
                    f"Health: {telemetry['health_index']}"

                )


# =====================================================
# ASSET SELECTOR
# =====================================================

st.divider()

selected_transformer = st.selectbox(

    "SELECT TRANSFORMER",

    list(transformers.keys())

)


selected_data = transformers[
    selected_transformer
]

history = st.session_state.history[
    selected_transformer
]


# =====================================================
# SELECTED ASSET HEADER
# =====================================================

st.subheader(
    f"{selected_transformer} — Live Condition"
)


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Health Index",
        selected_data["health_index"]
    )


with col2:

    st.metric(
        "Load",
        f"{selected_data['load_percent']}%"
    )


with col3:

    st.metric(
        "Temperature",
        f"{selected_data['temperature_c']} °C"
    )


with col4:

    st.metric(
        "Voltage",
        f"{selected_data['voltage_kv']} kV"
    )


with col5:

    st.metric(
        "Scenario",
        selected_data["scenario"]
    )


# =====================================================
# TEMPERATURE + LOAD
# =====================================================

st.divider()

col1, col2 = st.columns(2)


with col1:

    st.subheader(
        "🌡️ Temperature"
    )

    fig = go.Figure()


    fig.add_trace(

        go.Scatter(

            x=list(history["time"]),

            y=list(history["temperature"]),

            mode="lines",

            name="Temperature"

        )

    )


    fig.update_layout(

        height=350,

        xaxis_title="Time",

        yaxis_title="°C",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    st.subheader(
        "⚡ Load"
    )

    fig = go.Figure()


    fig.add_trace(

        go.Scatter(

            x=list(history["time"]),

            y=list(history["load"]),

            mode="lines",

            name="Load"

        )

    )


    fig.update_layout(

        height=350,

        xaxis_title="Time",

        yaxis_title="%",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# VOLTAGE + VIBRATION
# =====================================================

col1, col2 = st.columns(2)


with col1:

    st.subheader(
        "🔌 Voltage"
    )

    fig = go.Figure()


    fig.add_trace(

        go.Scatter(

            x=list(history["time"]),

            y=list(history["voltage"]),

            mode="lines",

            name="Voltage"

        )

    )


    fig.update_layout(

        height=350,

        xaxis_title="Time",

        yaxis_title="kV",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


with col2:

    st.subheader(
        "〽️ Vibration"
    )

    fig = go.Figure()


    fig.add_trace(

        go.Scatter(

            x=list(history["time"]),

            y=list(history["vibration"]),

            mode="lines",

            name="Vibration"

        )

    )


    fig.update_layout(

        height=350,

        xaxis_title="Time",

        yaxis_title="mm/s",

        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )

    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# HEALTH INDEX
# =====================================================

st.divider()

st.subheader(
    "❤️ Asset Health Index"
)


fig = go.Figure()


fig.add_trace(

    go.Scatter(

        x=list(history["time"]),

        y=list(history["health"]),

        mode="lines",

        name="Health Index"

    )

)


fig.update_layout(

    height=400,

    xaxis_title="Time",

    yaxis_title="Health Index",

    yaxis=dict(
        range=[0, 100]
    ),

    margin=dict(
        l=20,
        r=20,
        t=20,
        b=20
    )

)


st.plotly_chart(
    fig,
    use_container_width=True
)


# =====================================================
# EVENT HISTORY
# =====================================================

st.divider()

st.subheader(
    "📋 Event History"
)


if not st.session_state.events:

    st.info(
        "No condition changes detected yet."
    )

else:

    for event in st.session_state.events[:15]:

        timestamp = event["timestamp"]

        transformer = event["transformer"]

        scenario = event["scenario"]

        condition = event["condition"]

        if condition == "CRITICAL":

            st.error(

                f"🔴 {timestamp} | "
                f"**{transformer}** | "
                f"{scenario.upper()} | "
                f"{condition}"

            )

        else:

            st.warning(

                f"🟡 {timestamp} | "
                f"**{transformer}** | "
                f"{scenario.upper()} | "
                f"{condition}"

            )


# =====================================================
# AUTO REFRESH
# =====================================================

st.rerun()