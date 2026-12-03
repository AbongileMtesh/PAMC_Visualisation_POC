"""
PAMC Asset Management Centre
Run:
    pip install -r requirements.txt
    streamlit run app.py

Keep these workbooks in the same folder as this file:
    PAMC_Demo_Registry_with_Profiles.xlsx
    Measuring points.xlsx

IMPORTANT:
- The supplied registry and measuring-points workbooks contain asset/site/profile
  reference data and measurement definitions, not live historical telemetry.
- This version uses clearly-labelled DEMO/SIMULATED readings for chart previews.
- Replace demo_readings() with your approved historian/SCADA/CMMS data connector
  before using this dashboard operationally.
"""

from pathlib import Path
from datetime import datetime
import hashlib

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
REGISTRY_FILE = BASE_DIR / "PAMC_Demo_Registry_with_Profiles.xlsx"
MEASUREMENT_FILE = BASE_DIR / "Measuring points.xlsx"

st.set_page_config(
    page_title="PAMC | Asset Management Centre",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

ASSET_CLASS_ORDER = ["Transformer", "CT/VT", "Breaker", "Battery"]
CATEGORY_ORDER = [
    "Online / Real Time",
    "Offline / Maintenance",
    "Business Performance",
    "Maintenance Performance",
    "Alarms",
    "Substation Map",
]

# ---------- Styling ----------
st.markdown("""
<style>
    .block-container {padding-top: 1.3rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: #192b45; border: 1px solid #e4eaf2;
        padding: 13px 16px; border-radius: 10px;
    }
    .page-note {color:#e9edf2; font-size:0.88rem;}
    div[data-testid="stDataFrame"] {border: 1px solid #e5e7eb; border-radius: 8px;}
</style>
""", unsafe_allow_html=True)


# ---------- Workbook loading ----------
@st.cache_data(show_spinner="Loading PAMC workbooks...")
def load_data():
    missing = [p.name for p in (REGISTRY_FILE, MEASUREMENT_FILE) if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "The following workbook(s) are missing from the project folder: "
            + ", ".join(missing)
        )

    sites = pd.read_excel(REGISTRY_FILE, sheet_name="Sites")
    assets = pd.read_excel(REGISTRY_FILE, sheet_name="Asset_Registry")
    profiles = pd.read_excel(REGISTRY_FILE, sheet_name="Asset_Profiles")

    # The workbook has three introductory rows before the reference-table header.
    points = pd.read_excel(
        MEASUREMENT_FILE, sheet_name="Measurement Min-Max", header=3
    )

    for df in (sites, assets, profiles, points):
        df.columns = [str(c).strip() for c in df.columns]

    required_site = {"Site ID", "Site Name", "Longitude", "Latitude"}
    required_asset = {"Asset ID", "Asset Class", "Site ID", "Site Name"}
    required_points = {
        "Asset", "Category", "Measurement Point", "Unit", "Min", "Max"
    }
    if not required_site.issubset(sites.columns):
        raise ValueError(f"Sites sheet is missing: {required_site - set(sites.columns)}")
    if not required_asset.issubset(assets.columns):
        raise ValueError(f"Asset_Registry is missing: {required_asset - set(assets.columns)}")
    if not required_points.issubset(points.columns):
        raise ValueError(
            f"Measurement Min-Max sheet is missing: {required_points - set(points.columns)}"
        )

    sites["Longitude"] = pd.to_numeric(sites["Longitude"], errors="coerce")
    sites["Latitude"] = pd.to_numeric(sites["Latitude"], errors="coerce")
    points["Min"] = pd.to_numeric(points["Min"], errors="coerce")
    points["Max"] = pd.to_numeric(points["Max"], errors="coerce")
    assets["Asset ID"] = assets["Asset ID"].astype(str)
    profiles["Asset ID"] = profiles["Asset ID"].astype(str)
    sites["Site ID"] = sites["Site ID"].astype(str)
    assets["Site ID"] = assets["Site ID"].astype(str)
    return sites, assets, profiles, points


def clean_class(value):
    text = str(value).strip().lower()
    if "transform" in text:
        return "Transformer"
    if "ct" in text or "vt" in text:
        return "CT/VT"
    if "breaker" in text:
        return "Breaker"
    if "batter" in text:
        return "Battery"
    return str(value).strip()


def measurement_asset_name(value):
    # Names used by the Measuring points workbook.
    return {"Battery": "Batterys"}.get(clean_class(value), clean_class(value) + "s"
        if clean_class(value) in ["Transformer", "Breaker"] else clean_class(value))


def safe_number(value):
    try:
        number = float(value)
        return number if np.isfinite(number) else np.nan
    except (TypeError, ValueError):
        return np.nan


def demo_readings(asset_id, measurement, minimum, maximum, count=48):
    """
    Synthetic demonstration values only.
    Deterministic per asset/measurement so charts do not jump on every rerun.
    """
    seed_text = f"{asset_id}|{measurement}"
    seed = int(hashlib.sha256(seed_text.encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    low, high = safe_number(minimum), safe_number(maximum)

    if not np.isfinite(low):
        low = 0.0
    if not np.isfinite(high) or high <= low:
        high = low + max(abs(low) * 0.2, 10.0)

    centre = low + (high - low) * 0.55
    sigma = max((high - low) * 0.07, 0.005)
    values = rng.normal(centre, sigma, count)

    # Inject a small number of visible out-of-range demo cases.
    if seed % 9 == 0 and count > 4:
        values[-1] = high + (high - low) * 0.08

    timestamps = pd.date_range(end=pd.Timestamp.now().floor("min"),
                               periods=count, freq="h")
    return timestamps, values


def measurement_chart(asset_id, point):
    name = str(point["Measurement Point"])
    unit = str(point.get("Unit", ""))
    low, high = safe_number(point.get("Min")), safe_number(point.get("Max"))
    times, values = demo_readings(asset_id, name, low, high)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=times, y=values, mode="lines+markers", name=name,
        line={"width": 2}, marker={"size": 4},
        hovertemplate="%{x|%d %b %Y %H:%M}<br>%{y:.2f} " + unit + "<extra></extra>"
    ))
    if np.isfinite(low):
        fig.add_hline(y=low, line_dash="dash", line_color="#d97706",
                      annotation_text=f"Reference min: {low:g}")
    if np.isfinite(high):
        fig.add_hline(y=high, line_dash="dash", line_color="#dc2626",
                      annotation_text=f"Reference max: {high:g}")
    fig.update_layout(
        title={"text": name, "x": 0.02},
        height=315, margin={"l": 15, "r": 15, "t": 55, "b": 25},
        xaxis_title="Time", yaxis_title=unit,
        hovermode="x unified", template="plotly_white",
        legend={"orientation": "h", "y": 1.12}
    )
    latest = float(values[-1])
    status = "Normal"
    if np.isfinite(low) and latest < low:
        status = "Below reference range"
    if np.isfinite(high) and latest > high:
        status = "Above reference range"
    return fig, latest, status


def get_category_points(points, asset_class, category):
    workbook_asset = measurement_asset_name(asset_class)
    return points[
        (points["Asset"].astype(str).str.strip().str.lower() == workbook_asset.lower())
        & (points["Category"].astype(str).str.strip().str.lower() == category.lower())
    ].copy()


def asset_filter(assets, key_prefix):
    c1, c2 = st.columns([1, 1])
    classes = ["All asset classes"] + ASSET_CLASS_ORDER
    selected_class = c1.selectbox("Asset class", classes, key=f"{key_prefix}_class")
    subset = assets.copy()
    if selected_class != "All asset classes":
        subset = subset[subset["Asset Class"].apply(clean_class) == selected_class]

    site_names = ["All substations"] + sorted(
        subset["Site Name"].dropna().astype(str).unique().tolist()
    )
    selected_site = c2.selectbox("Substation", site_names, key=f"{key_prefix}_site")
    if selected_site != "All substations":
        subset = subset[subset["Site Name"].astype(str) == selected_site]
    return subset


def select_asset(assets, key):
    if assets.empty:
        st.warning("No assets match the selected filters.")
        return None
    ids = assets["Asset ID"].astype(str).tolist()
    chosen = st.selectbox("Select asset", ids, key=key)
    return assets[assets["Asset ID"].astype(str) == chosen].iloc[0]


def show_asset_measurements(assets, points, category, key):
    filtered = asset_filter(assets, key)
    selected = select_asset(filtered, f"{key}_asset")
    if selected is None:
        return

    asset_id = str(selected["Asset ID"])
    asset_class = clean_class(selected["Asset Class"])
    relevant = get_category_points(points, asset_class, category)

    st.subheader(str(selected.get("Asset Description", asset_id)))
    st.caption(
        f"Asset ID: {asset_id}  |  Substation: {selected.get('Site Name', '—')}  |  "
        f"Asset class: {asset_class}"
    )
    if relevant.empty:
        st.info(f"No measurement-point definitions were supplied for {asset_class} / {category}.")
        return

    results = []
    chart_cols = st.columns(2)
    for index, (_, point) in enumerate(relevant.iterrows()):
        fig, latest, status = measurement_chart(asset_id, point)
        with chart_cols[index % 2]:
            st.plotly_chart(fig, use_container_width=True,
                            key=f"{key}_{asset_id}_{index}")
            st.caption(
                f"Latest demo reading: **{latest:.2f} {point.get('Unit', '')}** "
                f"· {status}"
            )
        results.append({
            "Measurement": point["Measurement Point"],
            "Latest demo reading": round(latest, 3),
            "Unit": point.get("Unit", ""),
            "Reference min": point.get("Min", ""),
            "Reference max": point.get("Max", ""),
            "Demo status": status,
        })
    with st.expander("View measurement summary table"):
        st.dataframe(pd.DataFrame(results), use_container_width=True, hide_index=True)


# ---------- Dashboard pages ----------
def online_page(sites, assets, points):
    st.title("Online / Real Time")
    st.caption("Refresh requirement: every 60 minutes. Current charts are demonstration data.")
    total_assets = len(assets)
    total_sites = sites["Site ID"].nunique()
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Registered assets", f"{total_assets:,}")
    k2.metric("Substations", f"{total_sites:,}")
    for col, cls in zip((k3, k4), ("Transformer", "Breaker")):
        col.metric(f"{cls}s", f"{assets['Asset Class'].apply(clean_class).eq(cls).sum():,}")

    st.subheader("Asset inventory by class")
    class_counts = assets["Asset Class"].apply(clean_class).value_counts().reindex(
        ASSET_CLASS_ORDER, fill_value=0
    )
    fig = go.Figure(go.Bar(
        x=class_counts.index, y=class_counts.values,
        text=class_counts.values, textposition="outside",
        marker={"color": "#2563eb"}
    ))
    fig.update_layout(template="plotly_white", height=340,
                      xaxis_title="Asset class", yaxis_title="Number of assets")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Online measurements by asset")
    show_asset_measurements(assets, points, "Online/Real Time", "online")


def offline_page(assets, points):
    st.title("Offline / Maintenance")
    st.caption("Refresh requirement: each asset at least once a month, on random days.")
    st.info(
        "The workbook lists the offline test types. Actual test dates and test results "
        "must come from a maintenance/testing system. The charts below preview the "
        "defined measurement points using simulated values."
    )
    show_asset_measurements(assets, points, "Offline/Maintenance", "offline")


def business_page(assets, profiles, points):
    st.title("Business Performance")
    st.caption("Refresh requirement: per asset, at least once a week.")
    filtered = asset_filter(assets, "business")
    selected = select_asset(filtered, "business_asset")
    if selected is None:
        return
    asset_id = str(selected["Asset ID"])
    profile_rows = profiles[profiles["Asset ID"].astype(str) == asset_id]
    profile = profile_rows.iloc[0] if not profile_rows.empty else pd.Series(dtype=object)

    metric_definitions = [
        ("Uptime", "Uptime Base (%)", "%"),
        ("Efficiency", "Efficiency Base (%)", "%"),
        ("Forced outage rate", "Forced Outage Rate per Year", "/year"),
        ("MTTF", "MTTF Base (h)", "hours"),
        ("Annual maintenance budget", "Annual Maint Budget (ZAR)", "ZAR"),
    ]
    metric_cols = st.columns(len(metric_definitions))
    for col, (label, field, suffix) in zip(metric_cols, metric_definitions):
        value = safe_number(profile.get(field, np.nan))
        col.metric(label, "—" if not np.isfinite(value) else f"{value:,.2f} {suffix}")

    st.subheader("Business performance indicators")
    asset_class = clean_class(selected["Asset Class"])
    relevant = get_category_points(points, asset_class, "Business Performance")
    if relevant.empty:
        st.info(f"No business performance points defined for {asset_class}.")
        return
    cols = st.columns(2)
    for i, (_, point) in enumerate(relevant.iterrows()):
        fig, latest, status = measurement_chart(asset_id, point)
        with cols[i % 2]:
            st.plotly_chart(fig, use_container_width=True,
                            key=f"business_graph_{asset_id}_{i}")
            st.caption(f"Latest demo value: {latest:.2f} {point.get('Unit','')} · {status}")


def maintenance_page(assets, points):
    st.title("Maintenance Performance")
    st.caption("Refresh requirement: per asset, at least once a week.")
    show_asset_measurements(assets, points, "Maintenance Perf", "maintenance")


def alarms_page(assets, points):
    st.title("Alarms")
    st.caption("Refresh requirement: every 5 minutes. Alarm readings are simulated in this prototype.")
    filtered = asset_filter(assets, "alarms")
    selected = select_asset(filtered, "alarms_asset")
    if selected is None:
        return

    asset_id = str(selected["Asset ID"])
    asset_class = clean_class(selected["Asset Class"])
    relevant = get_category_points(points, asset_class, "Alarms")
    if relevant.empty:
        st.info(f"No alarm definitions supplied for {asset_class}.")
        return

    alarm_rows = []
    for _, point in relevant.iterrows():
        _, latest, status = measurement_chart(asset_id, point)
        alarm_rows.append({
            "Alarm / measurement": point["Measurement Point"],
            "Latest demo reading": round(latest, 3),
            "Unit": point.get("Unit", ""),
            "Reference min": point.get("Min", ""),
            "Reference max": point.get("Max", ""),
            "Status": "ALARM" if status != "Normal" else "Normal",
        })
    alarm_df = pd.DataFrame(alarm_rows)
    alarm_count = int((alarm_df["Status"] == "ALARM").sum())
    a, b, c = st.columns(3)
    a.metric("Alarm points configured", len(alarm_df))
    b.metric("Active demo alarms", alarm_count)
    c.metric("Normal demo points", len(alarm_df) - alarm_count)

    st.subheader(f"Alarm status — {asset_id}")
    st.dataframe(alarm_df, use_container_width=True, hide_index=True)
    st.caption("Alarm definitions are from the Measuring points workbook. Values are synthetic.")


# ---------- Substation map ----------
def make_south_africa_map(sites, assets):
    map_sites = sites.dropna(subset=["Longitude", "Latitude"]).copy()
    map_sites["Asset count from registry"] = map_sites["Site ID"].astype(str).map(
        assets.groupby("Site ID").size()
    ).fillna(0).astype(int)

    custom = []
    for _, row in map_sites.iterrows():
        custom.append([
            str(row.get("Site ID", "")),
            str(row.get("Site Name", "")),
            str(row.get("Province", "")),
            str(row.get("Voltage (kV)", "")),
            str(row.get("Site Type", "")),
            int(row.get("Total Assets", 0) if pd.notna(row.get("Total Assets")) else 0),
            int(row.get("Transformers", 0) if pd.notna(row.get("Transformers")) else 0),
            int(row.get("Breakers", 0) if pd.notna(row.get("Breakers")) else 0),
            int(row.get("CT/VT", 0) if pd.notna(row.get("CT/VT")) else 0),
            int(row.get("Battery Banks", 0) if pd.notna(row.get("Battery Banks")) else 0),
            int(row.get("Asset count from registry", 0)),
        ])

    fig = go.Figure(go.Scattergeo(
        lon=map_sites["Longitude"],
        lat=map_sites["Latitude"],
        mode="markers",
        text=map_sites["Site Name"],
        customdata=custom,
        marker={
            "size": 11,
            "color": map_sites["Voltage (kV)"].fillna(0),
            "colorscale": "Viridis",
            "showscale": True,
            "colorbar": {"title": "Voltage (kV)"},
            "line": {"width": 1, "color": "white"},
            "opacity": 0.9,
        },
        hovertemplate=(
            "<b>%{customdata[1]}</b><br>"
            "Site ID: %{customdata[0]}<br>"
            "Province: %{customdata[2]}<br>"
            "Voltage: %{customdata[3]} kV<br>"
            "Assets: %{customdata[5]}<extra>Click marker for summary</extra>"
        ),
    ))
    fig.update_geos(
        scope="africa",
        projection_type="mercator",
        lonaxis_range=[15, 34],
        lataxis_range=[-35, -21],
        showcountries=True,
        countrycolor="#94a3b8",
        showland=True,
        landcolor="#f1f5f9",
        showocean=True,
        oceancolor="#eaf3fb",
        showlakes=True,
        lakecolor="#eaf3fb",
        showcoastlines=True,
        coastlinecolor="#64748b",
        fitbounds="locations",
    )
    fig.update_layout(
        title="Substations across South Africa",
        height=650,
        margin={"l": 0, "r": 0, "t": 55, "b": 0},
        template="plotly_white",
    )
    return fig, map_sites


def render_site_dialog(site, site_assets):
    # Streamlit dialog gives the requested click-to-open modal pop-up.
    @st.dialog(f"{site['Site Name']} — Substation Summary", width="large")
    def _dialog():
        st.caption(
            f"Site ID: {site['Site ID']}  |  Province: {site.get('Province', '—')}  |  "
            f"Grid: {site.get('Grid', '—')}"
        )
        a, b, c, d = st.columns(4)
        a.metric("Voltage", f"{site.get('Voltage (kV)', '—')} kV")
        b.metric("Assets (Sites sheet)", int(site.get("Total Assets", 0)))
        c.metric("Site type", str(site.get("Site Type", "—")))
        d.metric("Commissioned", str(site.get("Site Commissioned Year (simulated)", "—")))

        st.subheader("Asset breakdown")
        x1, x2, x3, x4, x5 = st.columns(5)
        x1.metric("Total", int(site.get("Total Assets", 0)))
        x2.metric("Transformers", int(site.get("Transformers", 0)))
        x3.metric("Breakers", int(site.get("Breakers", 0)))
        x4.metric("CT/VT", int(site.get("CT/VT", 0)))
        x5.metric("Battery banks", int(site.get("Battery Banks", 0)))

        st.subheader("Registered assets at this substation")
        if site_assets.empty:
            st.info("No matching asset records were found in Asset_Registry.")
        else:
            display_cols = [
                c for c in [
                    "Asset ID", "Asset Class", "Asset Type", "Asset Description",
                    "Bay ID", "Rated Voltage (kV)", "Technology", "Rating", "Rating Unit",
                    "Install Date", "Age (yrs)", "Age % of Design Life"
                ] if c in site_assets.columns
            ]
            st.dataframe(
                site_assets[display_cols].sort_values(["Asset Class", "Asset ID"]),
                use_container_width=True, hide_index=True
            )

        st.subheader("Site information")
        details = {
            "Climate zone": site.get("Climate Zone", "—"),
            "Ambient mean temperature": site.get("Ambient Mean (C)", "—"),
            "Load profile": site.get("Load Profile", "—"),
            "Site stewardship": site.get("Site Stewardship (0-1)", "—"),
            "Longitude": site.get("Longitude", "—"),
            "Latitude": site.get("Latitude", "—"),
        }
        st.dataframe(
            pd.DataFrame([{"Information": k, "Value": v} for k, v in details.items()]),
            use_container_width=True, hide_index=True
        )
    _dialog()


def substation_map_page(sites, assets):
    st.title("South Africa Substation Map")
    st.caption("Click a substation marker to open its summary pop-up.")
    fig, map_sites = make_south_africa_map(sites, assets)
    st.caption(
        f"Showing {len(map_sites)} substations with valid longitude/latitude coordinates."
    )

    # Streamlit Plotly chart selection captures a marker click and triggers rerun.
    event = st.plotly_chart(
        fig,
        use_container_width=True,
        key="south_africa_substation_map",
        on_select="rerun",
        selection_mode="points",
    )
    selected_points = []
    try:
        selected_points = event.selection.points
    except (AttributeError, TypeError):
        pass

    if selected_points:
        point_index = selected_points[0].get("point_index")
        if point_index is not None and 0 <= int(point_index) < len(map_sites):
            site = map_sites.iloc[int(point_index)]
            site_assets = assets[assets["Site ID"].astype(str) == str(site["Site ID"])]
            render_site_dialog(site, site_assets)
    else:
        st.info("Select any marker on the map to view that substation's summary.")


# ---------- Main application ----------
def main():
    st.sidebar.title("⚡ PAMC")
    st.sidebar.caption("Asset Management Centre")
    try:
        sites, assets, profiles, points = load_data()
    except Exception as exc:
        st.error(f"Unable to load project data: {exc}")
        st.stop()

    page = st.sidebar.radio("DASHBOARDS", CATEGORY_ORDER)
    st.sidebar.divider()
    st.sidebar.caption(f"Substations: {sites['Site ID'].nunique():,}")
    st.sidebar.caption(f"Registered assets: {len(assets):,}")
    st.sidebar.caption("Prototype data: simulated measurements")

    if page == "Online / Real Time":
        online_page(sites, assets, points)
    elif page == "Offline / Maintenance":
        offline_page(assets, points)
    elif page == "Business Performance":
        business_page(assets, profiles, points)
    elif page == "Maintenance Performance":
        maintenance_page(assets, points)
    elif page == "Alarms":
        alarms_page(assets, points)
    elif page == "Substation Map":
        substation_map_page(sites, assets)


if __name__ == "__main__":
    main()
