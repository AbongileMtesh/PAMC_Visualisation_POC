import requests
from collections import deque
from datetime import datetime

from dash import (
    Dash,
    html,
    dcc,
    Input,
    Output,
    State
)

import plotly.graph_objects as go


# =====================================================
# CONFIGURATION
# =====================================================

API_URL = "http://127.0.0.1:8000/telemetry"

MAX_POINTS = 60


# =====================================================
# DASH APP
# =====================================================

app = Dash(
    __name__,
    title="AMC Operations Dashboard"
)


# =====================================================
# GLOBAL HISTORY
# =====================================================

history = {}

previous_conditions = {}

events = []


# =====================================================
# COLOUR PALETTE
# =====================================================

ESKOM_ORANGE = "#F58220"
ESKOM_DARK = "#202020"
ESKOM_GREY = "#F2F2F2"
WHITE = "#FFFFFF"

GREEN = "#198754"
YELLOW = "#FFC107"
RED = "#DC3545"


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def create_history():

    return {

        "time": deque(maxlen=MAX_POINTS),

        "temperature": deque(maxlen=MAX_POINTS),

        "load": deque(maxlen=MAX_POINTS),

        "voltage": deque(maxlen=MAX_POINTS),

        "vibration": deque(maxlen=MAX_POINTS),

        "health": deque(maxlen=MAX_POINTS)

    }


def get_status_colour(condition):

    if condition == "NORMAL":
        return GREEN

    elif condition in ["WARNING", "Look Into It"]:
        return YELLOW

    else:
        return RED


def create_graph(
    x,
    y,
    title,
    yaxis_title,
    colour=ESKOM_ORANGE,
    y_range=None
):

    fig = go.Figure()

    fig.add_trace(

        go.Scatter(

            x=x,

            y=y,

            mode="lines+markers",

            line=dict(
                color=colour,
                width=2
            ),

            marker=dict(
                size=4
            ),

            name=title

        )

    )

    fig.update_layout(

        title=dict(
            text=title,
            font=dict(
                size=18,
                color=ESKOM_DARK
            )
        ),

        height=350,

        xaxis=dict(
            title="Time",
            showgrid=True
        ),

        yaxis=dict(
            title=yaxis_title,
            range=y_range,
            showgrid=True
        ),

        margin=dict(
            l=50,
            r=30,
            t=60,
            b=50
        ),

        plot_bgcolor=WHITE,

        paper_bgcolor=WHITE,

        hovermode="x unified"

    )

    return fig


# =====================================================
# LAYOUT
# =====================================================

app.layout = html.Div(

    style={

        "fontFamily": "Arial, sans-serif",

        "backgroundColor": "#F5F6F7",

        "minHeight": "100vh",

        "padding": "0"

    },

    children=[

        # =================================================
        # HEADER
        # =================================================

        html.Div(

            style={

                "backgroundColor": ESKOM_DARK,

                "padding": "20px 35px",

                "borderBottom":
                    f"5px solid {ESKOM_ORANGE}",

                "color": WHITE

            },

            children=[

                html.Div(

                    style={

                        "display": "flex",

                        "justifyContent":
                            "space-between",

                        "alignItems":
                            "center"

                    },

                    children=[

                        html.Div(

                            children=[

                                html.H1(

                                    "⚡ Asset Management Centre",

                                    style={

                                        "margin": "0",

                                        "fontSize":
                                            "30px"

                                    }

                                ),

                                html.P(

                                    "Transformer Condition Monitoring & Near-Real-Time Telemetry",

                                    style={

                                        "marginTop":
                                            "6px",

                                        "marginBottom":
                                            "0",

                                        "color":
                                            "#D0D0D0"

                                    }

                                )

                            ]

                        ),

                        html.Div(

                            id="system-status",

                            style={

                                "fontWeight":
                                    "bold",

                                "fontSize":
                                    "16px"

                            }

                        )

                    ]

                )

            ]

        ),


        # =================================================
        # MAIN CONTENT
        # =================================================

        html.Div(

            style={

                "padding": "25px 35px"

            },

            children=[


                # =================================================
                # UPDATE INFORMATION
                # =================================================

                html.Div(

                    style={

                        "display": "flex",

                        "justifyContent":
                            "space-between",

                        "marginBottom":
                            "15px"

                    },

                    children=[

                        html.H2(

                            "Transformer Operations Dashboard",

                            style={

                                "margin": "0"

                            }

                        ),

                        html.Div(

                            id="last-update",

                            style={

                                "color":
                                    "#666",

                                "fontSize":
                                    "14px"

                            }

                        )

                    ]

                ),


                # =================================================
                # KPI CARDS
                # =================================================

                html.Div(

                    id="kpi-container",

                    style={

                        "display":
                            "grid",

                        "gridTemplateColumns":
                            "repeat(4, 1fr)",

                        "gap":
                            "15px",

                        "marginBottom":
                            "25px"

                    }

                ),


                # =================================================
                # ASSET HEALTH + ACTIVE EVENTS
                # =================================================

                html.Div(

                    style={

                        "display":
                            "grid",

                        "gridTemplateColumns":
                            "2fr 1fr",

                        "gap":
                            "20px",

                        "marginBottom":
                            "25px"

                    },

                    children=[


                        # ASSET HEALTH

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "20px",

                                "borderRadius":
                                    "8px",

                                "boxShadow":
                                    "0 2px 6px rgba(0,0,0,0.08)"

                            },

                            children=[

                                html.H3(
                                    "Asset Health"
                                ),

                                html.Div(
                                    id="asset-health"
                                )

                            ]

                        ),


                        # ACTIVE EVENTS

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "20px",

                                "borderRadius":
                                    "8px",

                                "boxShadow":
                                    "0 2px 6px rgba(0,0,0,0.08)"

                            },

                            children=[

                                html.H3(
                                    "🚨 Active Events"
                                ),

                                html.Div(
                                    id="active-events"
                                )

                            ]

                        )

                    ]

                ),


                # =================================================
                # TRANSFORMER SELECTOR
                # =================================================

                html.Div(

                    style={

                        "backgroundColor":
                            WHITE,

                        "padding":
                            "20px",

                        "borderRadius":
                            "8px",

                        "marginBottom":
                            "20px",

                        "boxShadow":
                            "0 2px 6px rgba(0,0,0,0.08)"

                    },

                    children=[

                        html.Label(

                            "SELECT TRANSFORMER",

                            style={

                                "fontWeight":
                                    "bold"

                            }

                        ),

                        dcc.Dropdown(

                            id="transformer-selector",

                            options=[],

                            value=None,

                            clearable=False,

                            style={

                                "marginTop":
                                    "8px"

                            }

                        )

                    ]

                ),


                # =================================================
                # SELECTED ASSET HEADER
                # =================================================

                html.Div(

                    style={

                        "backgroundColor":
                            WHITE,

                        "padding":
                            "20px",

                        "borderRadius":
                            "8px",

                        "marginBottom":
                            "20px",

                        "boxShadow":
                            "0 2px 6px rgba(0,0,0,0.08)"

                    },

                    children=[

                        html.H2(
                            id="selected-transformer-title"
                        ),

                        html.Div(

                            id="selected-kpis",

                            style={

                                "display":
                                    "grid",

                                "gridTemplateColumns":
                                    "repeat(5, 1fr)",

                                "gap":
                                    "15px"

                            }

                        )

                    ]

                ),


                # =================================================
                # TEMPERATURE + LOAD
                # =================================================

                html.Div(

                    style={

                        "display":
                            "grid",

                        "gridTemplateColumns":
                            "1fr 1fr",

                        "gap":
                            "20px"

                    },

                    children=[

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "10px",

                                "borderRadius":
                                    "8px"

                            },

                            children=[

                                dcc.Graph(
                                    id="temperature-graph"
                                )

                            ]

                        ),

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "10px",

                                "borderRadius":
                                    "8px"

                            },

                            children=[

                                dcc.Graph(
                                    id="load-graph"
                                )

                            ]

                        )

                    ]

                ),


                # =================================================
                # VOLTAGE + VIBRATION
                # =================================================

                html.Div(

                    style={

                        "display":
                            "grid",

                        "gridTemplateColumns":
                            "1fr 1fr",

                        "gap":
                            "20px",

                        "marginTop":
                            "20px"

                    },

                    children=[

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "10px",

                                "borderRadius":
                                    "8px"

                            },

                            children=[

                                dcc.Graph(
                                    id="voltage-graph"
                                )

                            ]

                        ),

                        html.Div(

                            style={

                                "backgroundColor":
                                    WHITE,

                                "padding":
                                    "10px",

                                "borderRadius":
                                    "8px"

                            },

                            children=[

                                dcc.Graph(
                                    id="vibration-graph"
                                )

                            ]

                        )

                    ]

                ),


                # =================================================
                # HEALTH INDEX
                # =================================================

                html.Div(

                    style={

                        "backgroundColor":
                            WHITE,

                        "padding":
                            "10px",

                        "borderRadius":
                            "8px",

                        "marginTop":
                            "20px"

                    },

                    children=[

                        dcc.Graph(
                            id="health-graph"
                        )

                    ]

                ),


                # =================================================
                # EVENT HISTORY
                # =================================================

                html.Div(

                    style={

                        "backgroundColor":
                            WHITE,

                        "padding":
                            "20px",

                        "borderRadius":
                            "8px",

                        "marginTop":
                            "20px",

                        "marginBottom":
                            "30px"

                    },

                    children=[

                        html.H2(
                            "📋 Event History"
                        ),

                        html.Div(
                            id="event-history"
                        )

                    ]

                )

            ]

        ),


        # =================================================
        # LIVE UPDATE TIMER
        # =================================================

        dcc.Interval(

            id="telemetry-interval",

            interval=1000,

            n_intervals=0

        )

    ]

)


# =====================================================
# INITIAL DATA / TRANSFORMER DROPDOWN
# =====================================================

@app.callback(

    Output(
        "transformer-selector",
        "options"
    ),

    Output(
        "transformer-selector",
        "value"
    ),

    Input(
        "telemetry-interval",
        "n_intervals"
    ),

    State(
        "transformer-selector",
        "value"
    )

)

def update_transformer_list(
    n_intervals,
    current_value
):

    try:

        response = requests.get(
            API_URL,
            timeout=2
        )

        response.raise_for_status()

        data = response.json()

        transformers = data["transformers"]

        options = [

            {
                "label": transformer_id,
                "value": transformer_id
            }

            for transformer_id in transformers
        ]

        if current_value in transformers:

            value = current_value

        elif transformers:

            value = list(transformers.keys())[0]

        else:

            value = None

        return options, value

    except Exception:

        return [], None


# =====================================================
# MAIN DASHBOARD UPDATE
# =====================================================

@app.callback(

    Output(
        "system-status",
        "children"
    ),

    Output(
        "last-update",
        "children"
    ),

    Output(
        "kpi-container",
        "children"
    ),

    Output(
        "asset-health",
        "children"
    ),

    Output(
        "active-events",
        "children"
    ),

    Output(
        "selected-transformer-title",
        "children"
    ),

    Output(
        "selected-kpis",
        "children"
    ),

    Output(
        "temperature-graph",
        "figure"
    ),

    Output(
        "load-graph",
        "figure"
    ),

    Output(
        "voltage-graph",
        "figure"
    ),

    Output(
        "vibration-graph",
        "figure"
    ),

    Output(
        "health-graph",
        "figure"
    ),

    Output(
        "event-history",
        "children"
    ),

    Input(
        "telemetry-interval",
        "n_intervals"
    ),

    Input(
        "transformer-selector",
        "value"
    )

)

def update_dashboard(
    n_intervals,
    selected_transformer
):

    global history
    global previous_conditions
    global events


    # =================================================
    # API REQUEST
    # =================================================

    try:

        response = requests.get(
            API_URL,
            timeout=2
        )

        response.raise_for_status()

        data = response.json()

    except Exception as e:

        empty_fig = go.Figure()

        empty_fig.update_layout(
            title="Unable to retrieve telemetry"
        )

        message = html.Div(

            [

                html.H3(
                    "🔴 SYSTEM OFFLINE"
                ),

                html.P(
                    "Unable to connect to AMC Telemetry API."
                ),

                html.P(
                    "Make sure FastAPI is running on port 8000."
                )

            ],

            style={

                "color": RED,

                "padding": "20px"

            }

        )

        return (

            "🔴 SYSTEM OFFLINE",

            "API unavailable",

            [message],

            message,

            message,

            "No transformer selected",

            [],

            empty_fig,

            empty_fig,

            empty_fig,

            empty_fig,

            empty_fig,

            message

        )


    transformers = data["transformers"]

    api_timestamp = data["timestamp"]


    # =================================================
    # INITIALISE HISTORY
    # =================================================

    for transformer_id in transformers:

        if transformer_id not in history:

            history[transformer_id] = create_history()


    # =================================================
    # UPDATE HISTORY
    # =================================================

    for transformer_id, telemetry in transformers.items():

        h = history[transformer_id]

        h["time"].append(
            telemetry["timestamp"]
        )

        h["temperature"].append(
            telemetry["temperature_c"]
        )

        h["load"].append(
            telemetry["load_percent"]
        )

        h["voltage"].append(
            telemetry["voltage_kv"]
        )

        h["vibration"].append(
            telemetry["vibration_mm_s"]
        )

        h["health"].append(
            telemetry["health_index"]
        )


    # =================================================
    # EVENT DETECTION
    # =================================================

    for transformer_id, telemetry in transformers.items():

        current_condition = telemetry["condition"]

        previous_condition = previous_conditions.get(
            transformer_id
        )


        if (

            previous_condition is not None

            and

            current_condition != previous_condition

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

            events.insert(
                0,
                event
            )

            events = events[:50]


        previous_conditions[
            transformer_id
        ] = current_condition


    # =================================================
    # KPI CALCULATIONS
    # =================================================

    total_assets = len(transformers)

    normal_assets = sum(

        1

        for telemetry in transformers.values()

        if telemetry["condition"] == "NORMAL"

    )

    warning_assets = sum(

        1

        for telemetry in transformers.values()

        if telemetry["condition"] in [
            "WARNING",
            "Look Into It"
        ]

    )

    critical_assets = sum(

        1

        for telemetry in transformers.values()

        if telemetry["condition"] == "CRITICAL"

    )


    # =================================================
    # KPI CARD FUNCTION
    # =================================================

    def kpi_card(
        title,
        value,
        colour
    ):

        return html.Div(

            [

                html.P(

                    title,

                    style={

                        "margin": "0",

                        "fontSize":
                            "14px",

                        "color":
                            "#666"

                    }

                ),

                html.H2(

                    value,

                    style={

                        "margin":
                            "8px 0 0 0",

                        "color":
                            colour

                    }

                )

            ],

            style={

                "backgroundColor":
                    WHITE,

                "padding":
                    "20px",

                "borderRadius":
                    "8px",

                "borderLeft":
                    f"5px solid {colour}",

                "boxShadow":
                    "0 2px 6px rgba(0,0,0,0.08)"

            }

        )


    kpis = [

        kpi_card(
            "TOTAL ASSETS",
            total_assets,
            ESKOM_ORANGE
        ),

        kpi_card(
            "NORMAL",
            normal_assets,
            GREEN
        ),

        kpi_card(
            "WARNING",
            warning_assets,
            YELLOW
        ),

        kpi_card(
            "CRITICAL",
            critical_assets,
            RED
        )

    ]


    # =================================================
    # ASSET HEALTH
    # =================================================

    asset_health_components = []


    for transformer_id, telemetry in transformers.items():

        health = telemetry["health_index"]

        condition = telemetry["condition"]

        colour = get_status_colour(condition)


        asset_health_components.append(

            html.Div(

                [

                    html.Div(

                        [

                            html.Strong(
                                transformer_id
                            ),

                            html.Span(

                                f"  {condition}",

                                style={

                                    "color":
                                        colour,

                                    "fontWeight":
                                        "bold",

                                    "marginLeft":
                                        "10px"

                                }

                            )

                        ],

                        style={

                            "width":
                                "180px"

                        }

                    ),

                    html.Div(

                        [

                            html.Div(

                                style={

                                    "width":
                                        f"{max(0, min(health, 100))}%",

                                    "height":
                                        "12px",

                                    "backgroundColor":
                                        colour,

                                    "borderRadius":
                                        "6px"

                                }

                            )

                        ],

                        style={

                            "flex":
                                "1",

                            "backgroundColor":
                                "#E5E5E5",

                            "borderRadius":
                                "6px"

                        }

                    ),

                    html.Strong(

                        f"{health:.1f}",

                        style={

                            "width":
                                "60px",

                            "textAlign":
                                "right"

                        }

                    )

                ],

                style={

                    "display":
                        "flex",

                    "alignItems":
                        "center",

                    "gap":
                        "15px",

                    "marginBottom":
                        "15px"

                }

            )

        )


    # =================================================
    # ACTIVE EVENTS
    # =================================================

    active_events = []


    for transformer_id, telemetry in transformers.items():

        if telemetry["condition"] != "NORMAL":

            colour = get_status_colour(
                telemetry["condition"]
            )


            active_events.append(

                html.Div(

                    [

                        html.Strong(
                            f"⚠ {transformer_id}"
                        ),

                        html.P(

                            f"{telemetry['scenario'].upper()} EVENT",

                            style={
                                "margin": "5px 0"
                            }

                        ),

                        html.P(

                            f"Health: {telemetry['health_index']:.1f}",

                            style={
                                "margin": "0"
                            }

                        )

                    ],

                    style={

                        "borderLeft":
                            f"5px solid {colour}",

                        "padding":
                            "10px",

                        "marginBottom":
                            "10px",

                        "backgroundColor":
                            "#FAFAFA"

                    }

                )

            )


    if not active_events:

        active_events = [

            html.Div(

                "🟢 No active events",

                style={

                    "color":
                        GREEN,

                    "padding":
                        "15px"

                }

            )

        ]


    # =================================================
    # SELECTED TRANSFORMER
    # =================================================

    if selected_transformer not in transformers:

        selected_transformer = (
            list(transformers.keys())[0]
            if transformers
            else None
        )


    if selected_transformer:

        selected_data = transformers[
            selected_transformer
        ]

        selected_history = history[
            selected_transformer
        ]

    else:

        selected_data = None

        selected_history = create_history()


    # =================================================
    # SELECTED KPI CARDS
    # =================================================

    if selected_data:

        selected_kpis = [

            kpi_card(
                "HEALTH INDEX",
                f"{selected_data['health_index']:.1f}",
                get_status_colour(
                    selected_data["condition"]
                )
            ),

            kpi_card(
                "LOAD",
                f"{selected_data['load_percent']:.1f}%",
                ESKOM_ORANGE
            ),

            kpi_card(
                "TEMPERATURE",
                f"{selected_data['temperature_c']:.1f} °C",
                ESKOM_ORANGE
            ),

            kpi_card(
                "VOLTAGE",
                f"{selected_data['voltage_kv']:.1f} kV",
                ESKOM_ORANGE
            ),

            kpi_card(
                "SCENARIO",
                selected_data["scenario"].upper(),
                get_status_colour(
                    selected_data["condition"]
                )
            )

        ]

        selected_title = (
            f"{selected_transformer} — Live Condition"
        )

    else:

        selected_kpis = []

        selected_title = "No transformer selected"


    # =================================================
    # GRAPHS
    # =================================================

    temperature_fig = create_graph(

        list(selected_history["time"]),

        list(selected_history["temperature"]),

        "🌡️ Temperature",

        "°C"

    )


    load_fig = create_graph(

        list(selected_history["time"]),

        list(selected_history["load"]),

        "⚡ Load",

        "%"

    )


    voltage_fig = create_graph(

        list(selected_history["time"]),

        list(selected_history["voltage"]),

        "🔌 Voltage",

        "kV"

    )


    vibration_fig = create_graph(

        list(selected_history["time"]),

        list(selected_history["vibration"]),

        "〽️ Vibration",

        "mm/s"

    )


    health_fig = create_graph(

        list(selected_history["time"]),

        list(selected_history["health"]),

        "❤️ Asset Health Index",

        "Health Index",

        colour=GREEN,

        y_range=[0, 100]

    )


    # =================================================
    # EVENT HISTORY
    # =================================================

    event_components = []


    for event in events[:15]:

        colour = get_status_colour(
            event["condition"]
        )


        event_components.append(

            html.Div(

                [

                    html.Strong(
                        f"{event['timestamp']} | "
                    ),

                    html.Strong(
                        f"{event['transformer']} | "
                    ),

                    html.Span(
                        f"{event['scenario'].upper()} | "
                    ),

                    html.Span(

                        event["condition"],

                        style={

                            "color":
                                colour,

                            "fontWeight":
                                "bold"

                        }

                    )

                ],

                style={

                    "padding":
                        "10px",

                    "borderBottom":
                        "1px solid #E5E5E5"

                }

            )

        )


    if not event_components:

        event_components = [

            html.Div(

                "No condition changes detected yet.",

                style={

                    "color":
                        "#777",

                    "padding":
                        "15px"

                }

            )

        ]


    # =================================================
    # RETURN EVERYTHING
    # =================================================

    return (

        "🟢 SYSTEM ONLINE",

        f"Last update: {api_timestamp}",

        kpis,

        asset_health_components,

        active_events,

        selected_title,

        selected_kpis,

        temperature_fig,

        load_fig,

        voltage_fig,

        vibration_fig,

        health_fig,

        event_components

    )


# =====================================================
# RUN DASH
# =====================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=8050
    )