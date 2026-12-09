
import streamlit as st
import plotly.express as px

from shared import load_data, filter_data, classify_risk


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Plant & Model Analysis",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 Plant & Model Analysis")
st.caption(
    "Compare manufacturing quality across plants "
    "and vehicle models."
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

production, inspections, defects, suppliers, warranty = load_data()


# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Analysis Filters")

selected_plants = st.sidebar.multiselect(
    "Select Plant",
    sorted(production["plant"].unique()),
    default=sorted(production["plant"].unique()),
    key="plant_page_plants"
)

selected_models = st.sidebar.multiselect(
    "Select Model",
    sorted(production["model"].unique()),
    default=sorted(production["model"].unique()),
    key="plant_page_models"
)

min_date = production["production_date"].min().date()
max_date = production["production_date"].max().date()

date_range = st.sidebar.date_input(
    "Production Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="plant_page_dates"
)

if len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_production, filtered_vehicles = filter_data(
    production,
    inspections,
    selected_plants,
    selected_models,
    start_date,
    end_date
)


# --------------------------------------------------
# PLANT PERFORMANCE ANALYSIS
# --------------------------------------------------

st.subheader("Plant Performance")

plant_analysis = (
    filtered_vehicles.groupby("plant")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

plant_analysis["failure_rate"] = (
    plant_analysis["failed_vehicles"]
    / plant_analysis["total_vehicles"] * 100
)

plant_analysis["risk_level"] = (
    plant_analysis["failure_rate"].apply(classify_risk)
)


# Plant KPIs
col1, col2 = st.columns(2)

if not plant_analysis.empty:

    highest_plant = plant_analysis.loc[
        plant_analysis["failure_rate"].idxmax()
    ]

    with col1:
        st.metric(
            "Highest Plant Failure Rate",
            f"{highest_plant['failure_rate']:.2f}%",
            delta=highest_plant["risk_level"],
            delta_color="inverse"
        )

else:
    with col1:
        st.metric("Highest Plant Failure Rate", "N/A")

with col2:
    st.metric(
        "Plants Analysed",
        len(plant_analysis)
    )


# Plant chart
if not plant_analysis.empty:

    fig_plant = px.bar(
        plant_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        x="plant",
        y="failure_rate",
        color="risk_level",
        text="failure_rate",
        color_discrete_map={
            "Low Risk": "#16A34A",
            "Medium Risk": "#F59E0B",
            "High Risk": "#DC2626"
        },
        title="Failure Rate by Plant",
        hover_data=[
            "total_vehicles",
            "failed_vehicles",
            "risk_level"
        ],
        category_orders={
            "risk_level": [
                "Low Risk",
                "Medium Risk",
                "High Risk"
            ]
        }
    )

    fig_plant.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_plant.update_layout(
        yaxis_title="Failure Rate (%)",
        xaxis_title="Plant",
        yaxis_ticksuffix="%",
        legend_title="Risk Category"
    )

    st.plotly_chart(
        fig_plant,
        use_container_width=True
    )

    st.subheader("Plant Performance Details")

    st.dataframe(
        plant_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No plant records match the selected filters.")


st.divider()


# --------------------------------------------------
# VEHICLE MODEL ANALYSIS
# --------------------------------------------------

st.subheader("Vehicle Model Performance")

model_analysis = (
    filtered_vehicles.groupby("model")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("is_failed", "sum")
    )
    .reset_index()
)

model_analysis["failure_rate"] = (
    model_analysis["failed_vehicles"]
    / model_analysis["total_vehicles"] * 100
)

model_analysis["risk_level"] = (
    model_analysis["failure_rate"].apply(classify_risk)
)


# Model chart
if not model_analysis.empty:

    fig_model = px.bar(
        model_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        x="model",
        y="failure_rate",
        color="risk_level",
        text="failure_rate",
        color_discrete_map={
            "Low Risk": "#16A34A",
            "Medium Risk": "#F59E0B",
            "High Risk": "#DC2626"
        },
        title="Failure Rate by Vehicle Model",
        hover_data=[
            "total_vehicles",
            "failed_vehicles",
            "risk_level"
        ],
        category_orders={
            "risk_level": [
                "Low Risk",
                "Medium Risk",
                "High Risk"
            ]
        }
    )

    fig_model.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_model.update_layout(
        yaxis_title="Failure Rate (%)",
        xaxis_title="Vehicle Model",
        yaxis_ticksuffix="%",
        legend_title="Risk Category"
    )

    st.plotly_chart(
        fig_model,
        use_container_width=True
    )

    st.subheader("Vehicle Model Performance Details")

    st.dataframe(
        model_analysis.sort_values(
            "failure_rate",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No vehicle model records match the selected filters.")


st.divider()


# --------------------------------------------------
# PRODUCTION VOLUME ANALYSIS
# --------------------------------------------------

st.subheader("Production Volume by Plant")

production_volume = (
    filtered_production.groupby("plant")
    .size()
    .reset_index(name="vehicles_produced")
)

if not production_volume.empty:

    fig_volume = px.pie(
        production_volume,
        names="plant",
        values="vehicles_produced",
        hole=0.45,
        title="Share of Total Production"
    )

    fig_volume.update_traces(
        textinfo="label+percent"
    )

    st.plotly_chart(
        fig_volume,
        use_container_width=True
    )

else:
    st.info("No production records match the selected filters.")


# --------------------------------------------------
# RISK CLASSIFICATION GUIDE
# --------------------------------------------------

st.divider()

st.subheader("Risk Classification Guide")

col1, col2, col3 = st.columns(3)

col1.success("Low Risk\n\nFailure rate below 8%")

col2.warning("Medium Risk\n\nFailure rate from 8% to below 12%")

col3.error("High Risk\n\nFailure rate of 12% or above")


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Note: All project records are simulated. "
    "Risk thresholds are project-defined monitoring criteria, "
    "not official automotive industry standards."
)
