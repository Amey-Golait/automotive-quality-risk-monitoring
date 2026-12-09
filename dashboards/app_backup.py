
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Automotive Quality Monitoring",
    page_icon="🚗",
    layout="wide"
)

# --------------------------------
# CUSTOM DASHBOARD STYLING
# --------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    h1 {
        color: #172033;
        font-weight: 750;
        letter-spacing: -1px;
    }

    h2, h3 {
        color: #243247;
        font-weight: 650;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 20px 18px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #172033;
        font-weight: 750;
    }

    section[data-testid="stSidebar"] {
        background-color: #F1F5F9;
        border-right: 1px solid #E2E8F0;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px;
    }

    hr {
        border-color: #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------
# PROJECT PATHS
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw"

# --------------------------------
# LOAD DATA
# --------------------------------

@st.cache_data
def load_data():
    production = pd.read_csv(DATA_PATH / "production.csv")
    inspections = pd.read_csv(DATA_PATH / "inspections.csv")
    defects = pd.read_csv(DATA_PATH / "defects.csv")
    suppliers = pd.read_csv(DATA_PATH / "suppliers.csv")
    warranty = pd.read_csv(DATA_PATH / "warranty.csv")

    production["production_date"] = pd.to_datetime(
        production["production_date"]
    )

    inspections["inspection_date"] = pd.to_datetime(
        inspections["inspection_date"]
    )

    return production, inspections, defects, suppliers, warranty


production, inspections, defects, suppliers, warranty = load_data()

# --------------------------------
# SIDEBAR FILTERS
# --------------------------------

st.sidebar.title("Dashboard Filters")

selected_plants = st.sidebar.multiselect(
    "Select Plant",
    options=sorted(production["plant"].unique()),
    default=sorted(production["plant"].unique())
)

selected_models = st.sidebar.multiselect(
    "Select Vehicle Model",
    options=sorted(production["model"].unique()),
    default=sorted(production["model"].unique())
)

min_date = production["production_date"].min().date()
max_date = production["production_date"].max().date()

selected_dates = st.sidebar.date_input(
    "Production Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# --------------------------------
# FILTER DATA
# --------------------------------

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = selected_dates[0]
    end_date = selected_dates[0]

filtered_production = production[
    (production["plant"].isin(selected_plants)) &
    (production["model"].isin(selected_models)) &
    (production["production_date"] >= pd.Timestamp(start_date)) &
    (production["production_date"] < (
        pd.Timestamp(end_date) + pd.Timedelta(days=1)
    ))
].copy()

filtered_data = filtered_production.merge(
    inspections,
    on="vehicle_id",
    how="left"
)

filtered_data["is_failed"] = (
    filtered_data["inspection_result"] == "Fail"
)

# --------------------------------
# HEADER
# --------------------------------

st.title("🚗 Automotive Quality & Risk Monitoring")

st.caption(
    "Manufacturing Quality | Supplier Performance | Warranty Analytics"
)

st.divider()

# --------------------------------
# EXECUTIVE SUMMARY
# --------------------------------

total_vehicles = filtered_data["vehicle_id"].nunique()

failed_vehicles = filtered_data.loc[
    filtered_data["is_failed"], "vehicle_id"
].nunique()

failure_rate = (
    failed_vehicles / total_vehicles * 100
    if total_vehicles > 0 else 0
)

filtered_warranty = warranty[
    warranty["vehicle_id"].isin(filtered_data["vehicle_id"])
]

total_warranty_cost = filtered_warranty["claim_cost"].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Vehicles", f"{total_vehicles:,}")
col2.metric("Failed Vehicles", f"{failed_vehicles:,}")
col3.metric("Failure Rate", f"{failure_rate:.2f}%")
col4.metric("Warranty Cost", f"₹{total_warranty_cost:,.0f}")

st.divider()

# --------------------------------
# PLANT PERFORMANCE
# --------------------------------

st.subheader("Plant Performance Analysis")

plant_analysis = (
    filtered_data.groupby("plant")
    .agg(
        total_vehicles=("vehicle_id", "nunique"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

plant_analysis["failure_rate"] = (
    plant_analysis["failed_vehicles"] /
    plant_analysis["total_vehicles"] * 100
)

fig_plant = px.bar(
    plant_analysis.sort_values("failure_rate", ascending=False),
    x="plant",
    y="failure_rate",
    text_auto=".2f",
    color="failure_rate",
    color_continuous_scale="Reds",
    hover_data=["total_vehicles", "failed_vehicles"],
    labels={
        "plant": "Manufacturing Plant",
        "failure_rate": "Failure Rate (%)"
    },
    title="Failure Rate by Manufacturing Plant"
)

fig_plant.update_layout(
    showlegend=False,
    coloraxis_showscale=False,
    yaxis_title="Failure Rate (%)",
    xaxis_title=""
)

st.plotly_chart(fig_plant, use_container_width=True)

# --------------------------------
# VEHICLE MODEL PERFORMANCE
# --------------------------------

st.subheader("Vehicle Model Performance")

model_analysis = (
    filtered_data.groupby("model")
    .agg(
        total_vehicles=("vehicle_id", "nunique"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

model_analysis["failure_rate"] = (
    model_analysis["failed_vehicles"] /
    model_analysis["total_vehicles"] * 100
)

fig_model = px.bar(
    model_analysis.sort_values("failure_rate", ascending=False),
    x="model",
    y="failure_rate",
    text_auto=".2f",
    color="failure_rate",
    color_continuous_scale="Oranges",
    hover_data=["total_vehicles", "failed_vehicles"],
    labels={
        "model": "Vehicle Model",
        "failure_rate": "Failure Rate (%)"
    },
    title="Failure Rate by Vehicle Model"
)

fig_model.update_layout(
    showlegend=False,
    coloraxis_showscale=False,
    yaxis_title="Failure Rate (%)",
    xaxis_title=""
)

st.plotly_chart(fig_model, use_container_width=True)


# --------------------------------
# SUPPLIER & COMPONENT ANALYSIS
# --------------------------------

st.divider()
st.header("Supplier & Component Quality Analysis")

# Filter defects using the selected vehicles
filtered_defects = defects[
    defects["vehicle_id"].isin(filtered_data["vehicle_id"])
].copy()

# Remove duplicate component column from supplier lookup
supplier_defects = filtered_defects.merge(
    suppliers.drop(columns=["component"]),
    on="supplier_id",
    how="left"
)

col1, col2 = st.columns(2)

# COMPONENT DEFECT ANALYSIS
with col1:
    component_analysis = (
        filtered_defects.groupby("component")
        .agg(total_defects=("defect_id", "count"))
        .reset_index()
        .sort_values("total_defects", ascending=True)
    )

    fig_component = px.bar(
        component_analysis,
        x="total_defects",
        y="component",
        orientation="h",
        text="total_defects",
        title="Defects by Component",
        labels={
            "total_defects": "Number of Defects",
            "component": "Component"
        },
        color="total_defects",
        color_continuous_scale="Oranges"
    )

    fig_component.update_layout(
        showlegend=False,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig_component, use_container_width=True)

# SUPPLIER DEFECT ANALYSIS
with col2:
    supplier_analysis = (
        supplier_defects.groupby("supplier_name")
        .agg(
            total_defects=("defect_id", "count"),
            quality_score=("quality_score", "first")
        )
        .reset_index()
        .sort_values("total_defects", ascending=True)
    )

    fig_supplier = px.bar(
        supplier_analysis,
        x="total_defects",
        y="supplier_name",
        orientation="h",
        text="total_defects",
        title="Defects Associated with Each Supplier",
        labels={
            "total_defects": "Number of Defects",
            "supplier_name": "Supplier"
        },
        color="total_defects",
        color_continuous_scale="Reds",
        hover_data=["quality_score"]
    )

    fig_supplier.update_layout(
        showlegend=False,
        coloraxis_showscale=False
    )

    st.plotly_chart(fig_supplier, use_container_width=True)


# --------------------------------
# DEFECT SEVERITY ANALYSIS
# --------------------------------

st.subheader("Defect Severity Distribution")

severity_analysis = (
    filtered_defects["severity"]
    .value_counts()
    .reset_index()
)

severity_analysis.columns = ["severity", "total_defects"]

fig_severity = px.pie(
    severity_analysis,
    names="severity",
    values="total_defects",
    hole=0.55,
    title="Distribution of Defects by Severity"
)

fig_severity.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

st.plotly_chart(fig_severity, use_container_width=True)


# --------------------------------
# WARRANTY ANALYSIS
# --------------------------------

st.divider()
st.header("Warranty Cost Analysis")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Total Warranty Claims",
        f"{len(filtered_warranty):,}"
    )

    st.metric(
        "Average Claim Cost",
        f"₹{filtered_warranty['claim_cost'].mean():,.2f}"
        if not filtered_warranty.empty else "₹0.00"
    )

with col2:
    warranty_analysis = (
        filtered_warranty.groupby("claim_status")
        .agg(
            total_claims=("claim_id", "count"),
            total_cost=("claim_cost", "sum")
        )
        .reset_index()
    )

    fig_warranty = px.bar(
        warranty_analysis,
        x="claim_status",
        y="total_cost",
        text_auto=",.0f",
        color="claim_status",
        title="Warranty Cost by Claim Status",
        labels={
            "claim_status": "Claim Status",
            "total_cost": "Warranty Cost (₹)"
        }
    )

    fig_warranty.update_layout(
        showlegend=False,
        xaxis_title="Claim Status",
        yaxis_title="Warranty Cost (₹)"
    )

    st.plotly_chart(fig_warranty, use_container_width=True)


# --------------------------------
# MONTHLY PRODUCTION QUALITY TREND
# --------------------------------

st.divider()
st.header("Production Quality Trends")

st.caption(
    "Track vehicle inspection failures based on their production month."
)

if not filtered_data.empty:

    monthly_data = filtered_data.copy()

    monthly_data["production_month"] = (
        monthly_data["production_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    monthly_analysis = (
        monthly_data.groupby("production_month")
        .agg(
            total_vehicles=("vehicle_id", "nunique"),
            failed_vehicles=("is_failed", "sum")
        )
        .reset_index()
        .sort_values("production_month")
    )

    monthly_analysis["failure_rate"] = (
        monthly_analysis["failed_vehicles"]
        / monthly_analysis["total_vehicles"] * 100
    )

    fig_trend = px.line(
        monthly_analysis,
        x="production_month",
        y="failure_rate",
        markers=True,
        title="Monthly Vehicle Failure Rate",
        hover_data=[
            "total_vehicles",
            "failed_vehicles"
        ],
        labels={
            "production_month": "Production Month",
            "failure_rate": "Failure Rate (%)"
        }
    )

    fig_trend.update_traces(
        line=dict(width=3),
        marker=dict(size=8)
    )

    fig_trend.update_layout(
        xaxis_title="Production Month",
        yaxis_title="Failure Rate (%)",
        hovermode="x unified"
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )

    st.dataframe(
        monthly_analysis,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No production records available for this selection.")


# --------------------------------
# INTERACTIVE DATA EXPLORER
# --------------------------------

st.divider()
st.header("Data Explorer")

st.caption(
    "Explore the underlying records using the dashboard filters."
)

vehicle_tab, defect_tab, warranty_tab = st.tabs(
    ["Vehicle Records", "Defect Records", "Warranty Records"]
)

with vehicle_tab:

    st.write("Filtered production and inspection records")

    st.dataframe(
        filtered_data[
            [
                "vehicle_id",
                "model",
                "plant",
                "production_date",
                "inspection_result"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

with defect_tab:

    st.write("Defects associated with the selected vehicles")

    st.dataframe(
        filtered_defects,
        use_container_width=True,
        hide_index=True
    )

with warranty_tab:

    st.write("Warranty claims associated with the selected vehicles")

    st.dataframe(
        filtered_warranty,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------
# DATA DISCLAIMER
# --------------------------------

st.divider()

st.caption(
    "Note: This project uses simulated automotive manufacturing "
    "data for analytical and demonstration purposes."
)


# --------------------------------
# EXECUTIVE INSIGHTS & RISK MONITORING
# --------------------------------

st.divider()
st.header("Executive Insights & Risk Monitoring")

st.caption(
    "Automatically generated observations based on the currently selected filters."
)

# Create four insight columns
insight1, insight2 = st.columns(2)

# HIGHEST-RISK PLANT
with insight1:
    if not plant_analysis.empty:
        highest_risk_plant = plant_analysis.loc[
            plant_analysis["failure_rate"].idxmax()
        ]

        st.warning(
            f"**Plant requiring attention:** {highest_risk_plant['plant']} "
            f"has the highest failure rate of "
            f"{highest_risk_plant['failure_rate']:.2f}%."
        )
    else:
        st.info("No plant data available for the selected filters.")

# HIGHEST-RISK MODEL
with insight2:
    if not model_analysis.empty:
        highest_risk_model = model_analysis.loc[
            model_analysis["failure_rate"].idxmax()
        ]

        st.warning(
            f"**Vehicle model requiring attention:** "
            f"{highest_risk_model['model']} has the highest failure "
            f"rate of {highest_risk_model['failure_rate']:.2f}%."
        )
    else:
        st.info("No model data available for the selected filters.")

insight3, insight4 = st.columns(2)

# MOST AFFECTED COMPONENT
with insight3:
    if not component_analysis.empty:
        worst_component = component_analysis.loc[
            component_analysis["total_defects"].idxmax()
        ]

        st.info(
            f"**Most affected component:** {worst_component['component']} "
            f"with {int(worst_component['total_defects'])} recorded defects."
        )
    else:
        st.info("No component defect data available.")

# LOWEST SUPPLIER QUALITY SCORE
with insight4:
    if not supplier_analysis.empty:
        lowest_supplier = supplier_analysis.loc[
            supplier_analysis["quality_score"].idxmin()
        ]

        st.info(
            f"**Lowest supplier quality score:** "
            f"{lowest_supplier['supplier_name']} "
            f"with a score of {lowest_supplier['quality_score']}."
        )
    else:
        st.info("No supplier data available.")

# --------------------------------
# DOWNLOADABLE REPORTS
# --------------------------------

st.divider()
st.header("Download Analytical Reports")

st.caption(
    "Download data corresponding to the currently selected dashboard filters."
)

download_col1, download_col2 = st.columns(2)

with download_col1:
    vehicle_report = filtered_data.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Vehicle Analysis CSV",
        data=vehicle_report,
        file_name="automotive_vehicle_analysis.csv",
        mime="text/csv"
    )

with download_col2:
    defect_report = filtered_defects.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Defect Analysis CSV",
        data=defect_report,
        file_name="automotive_defect_analysis.csv",
        mime="text/csv"
    )
