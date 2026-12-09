
import streamlit as st
import plotly.express as px
import pandas as pd

from shared import load_data, filter_data, classify_risk


st.set_page_config(
    page_title="Automotive Quality Monitoring",
    page_icon="🚗",
    layout="wide"
)


# Load datasets
production, inspections, defects, suppliers, warranty = load_data()


# Dashboard title
st.title("🚗 Automotive Quality & Risk Monitoring")
st.caption("Executive Overview | Production Quality Performance")


# Sidebar filters
st.sidebar.header("Dashboard Filters")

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

date_range = st.sidebar.date_input(
    "Production Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# Handle date selection
if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date


# Apply filters
filtered_production, filtered_vehicles = filter_data(
    production,
    inspections,
    selected_plants,
    selected_models,
    start_date,
    end_date
)


# Filter warranty claims for selected vehicles
filtered_warranty = warranty[
    warranty["vehicle_id"].isin(filtered_production["vehicle_id"])
]


# KPI calculations
total_vehicles = len(filtered_vehicles)
failed_vehicles = int(filtered_vehicles["is_failed"].sum())

failure_rate = (
    failed_vehicles / total_vehicles * 100
    if total_vehicles > 0 else 0
)

total_warranty_cost = filtered_warranty["claim_cost"].sum()

overall_risk = classify_risk(failure_rate)


# KPI display
st.subheader("Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Vehicles", f"{total_vehicles:,}")
col2.metric("Failed Vehicles", f"{failed_vehicles:,}")
col3.metric("Failure Rate", f"{failure_rate:.2f}%")
col4.metric("Warranty Cost", f"₹{total_warranty_cost:,.0f}")


# Overall risk status
st.divider()
st.subheader("Overall Quality Risk Status")

if total_vehicles == 0:
    st.info("No vehicles found for the selected filters.")
elif overall_risk == "High Risk":
    st.error(f"🔴 {overall_risk} — Failure rate is {failure_rate:.2f}%.")
elif overall_risk == "Medium Risk":
    st.warning(f"🟠 {overall_risk} — Failure rate is {failure_rate:.2f}%.")
else:
    st.success(f"🟢 {overall_risk} — Failure rate is {failure_rate:.2f}%.")


# Plant analysis
plant_analysis = (
    filtered_vehicles.groupby("plant")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

if not plant_analysis.empty:
    plant_analysis["failure_rate"] = (
        plant_analysis["failed_vehicles"]
        / plant_analysis["total_vehicles"] * 100
    )

    plant_analysis["risk_level"] = plant_analysis["failure_rate"].apply(
        classify_risk
    )


# Model analysis
model_analysis = (
    filtered_vehicles.groupby("model")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

if not model_analysis.empty:
    model_analysis["failure_rate"] = (
        model_analysis["failed_vehicles"]
        / model_analysis["total_vehicles"] * 100
    )

    model_analysis["risk_level"] = model_analysis["failure_rate"].apply(
        classify_risk
    )


# Executive insights
st.subheader("Executive Insights")

if total_vehicles == 0:
    st.info("Adjust the dashboard filters to view quality insights.")
else:
    insight_col1, insight_col2 = st.columns(2)

    if not plant_analysis.empty:
        highest_plant = plant_analysis.loc[
            plant_analysis["failure_rate"].idxmax()
        ]

        with insight_col1:
            st.markdown("**Highest-Risk Plant**")
            st.metric(
                label=highest_plant["plant"],
                value=f'{highest_plant["failure_rate"]:.2f}%',
                delta=highest_plant["risk_level"],
                delta_color="inverse"
            )
            st.caption(
                f'{int(highest_plant["failed_vehicles"])} failures '
                f'out of {int(highest_plant["total_vehicles"])} vehicles.'
            )

    if not model_analysis.empty:
        highest_model = model_analysis.loc[
            model_analysis["failure_rate"].idxmax()
        ]

        with insight_col2:
            st.markdown("**Highest-Risk Vehicle Model**")
            st.metric(
                label=highest_model["model"],
                value=f'{highest_model["failure_rate"]:.2f}%',
                delta=highest_model["risk_level"],
                delta_color="inverse"
            )
            st.caption(
                f'{int(highest_model["failed_vehicles"])} failures '
                f'out of {int(highest_model["total_vehicles"])} vehicles.'
            )


st.divider()


# Failure rate by plant
st.subheader("Plant Quality Performance")

if not plant_analysis.empty:
    fig_plant = px.bar(
        plant_analysis,
        x="plant",
        y="failure_rate",
        text="failure_rate",
        color="risk_level",
        color_discrete_map={
            "Low Risk": "green",
            "Medium Risk": "orange",
            "High Risk": "red"
        },
        title="Failure Rate by Plant",
        hover_data=[
            "total_vehicles",
            "failed_vehicles",
            "risk_level"
        ],
        labels={
            "plant": "Plant",
            "failure_rate": "Failure Rate (%)",
            "risk_level": "Risk Level"
        }
    )

    fig_plant.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_plant.update_layout(
        yaxis_title="Failure Rate (%)",
        xaxis_title="Plant"
    )

    st.plotly_chart(fig_plant, use_container_width=True)

    st.dataframe(
        plant_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No plant data available for the selected filters.")


# Model analysis
st.subheader("Vehicle Model Quality Performance")

if not model_analysis.empty:
    fig_model = px.bar(
        model_analysis,
        x="model",
        y="failure_rate",
        text="failure_rate",
        color="risk_level",
        color_discrete_map={
            "Low Risk": "green",
            "Medium Risk": "orange",
            "High Risk": "red"
        },
        title="Failure Rate by Vehicle Model",
        hover_data=[
            "total_vehicles",
            "failed_vehicles",
            "risk_level"
        ],
        labels={
            "model": "Vehicle Model",
            "failure_rate": "Failure Rate (%)",
            "risk_level": "Risk Level"
        }
    )

    fig_model.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_model.update_layout(
        yaxis_title="Failure Rate (%)",
        xaxis_title="Vehicle Model"
    )

    st.plotly_chart(fig_model, use_container_width=True)

    st.dataframe(
        model_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No vehicle model data available for the selected filters.")


# Monthly quality trend
st.subheader("Monthly Production Quality Trend")

monthly_analysis = filtered_vehicles.copy()

if not monthly_analysis.empty:
    monthly_analysis["month"] = (
        monthly_analysis["production_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_analysis = (
        monthly_analysis.groupby("month")
        .agg(
            total_vehicles=("vehicle_id", "count"),
            failed_vehicles=("is_failed", "sum")
        )
        .reset_index()
    )

    monthly_analysis["failure_rate"] = (
        monthly_analysis["failed_vehicles"]
        / monthly_analysis["total_vehicles"] * 100
    )

    fig_trend = px.line(
        monthly_analysis,
        x="month",
        y="failure_rate",
        markers=True,
        title="Monthly Failure Rate",
        hover_data=[
            "total_vehicles",
            "failed_vehicles"
        ],
        labels={
            "month": "Production Month",
            "failure_rate": "Failure Rate (%)"
        }
    )

    fig_trend.update_layout(
        yaxis_title="Failure Rate (%)",
        xaxis_title="Production Month"
    )

    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("No monthly trend data available.")


# Risk guide
st.divider()
st.subheader("Risk Classification Guide")

risk_col1, risk_col2, risk_col3 = st.columns(3)

risk_col1.success("**Low Risk**\n\nFailure rate below 8%")
risk_col2.warning("**Medium Risk**\n\nFailure rate from 8% to below 12%")
risk_col3.error("**High Risk**\n\nFailure rate of 12% or above")


st.caption(
    "Note: This project uses simulated automotive production, "
    "inspection, defect, and warranty data. Risk thresholds are "
    "project-defined for demonstration and are not official industry standards."
)
