
import streamlit as st
import pandas as pd
import plotly.express as px

from shared import load_data

st.set_page_config(
    page_title="Warranty Analysis",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Warranty Analysis")
st.caption("Monitor warranty claims, costs, claim statuses, and vehicle-model impact.")

# Load data
production, inspections, defects, suppliers, warranty = load_data()

if warranty.empty:
    st.warning("No warranty records are available.")
    st.stop()

# Add vehicle model to warranty records
warranty_analysis = warranty.merge(
    production[["vehicle_id", "model", "plant"]],
    on="vehicle_id",
    how="left"
)

# Sidebar filters
st.sidebar.header("Warranty Filters")

available_statuses = sorted(
    warranty_analysis["claim_status"].dropna().unique().tolist()
)

selected_statuses = st.sidebar.multiselect(
    "Claim Status",
    options=available_statuses,
    default=available_statuses
)

available_models = sorted(
    warranty_analysis["model"].dropna().unique().tolist()
)

selected_models = st.sidebar.multiselect(
    "Vehicle Model",
    options=available_models,
    default=available_models
)

filtered = warranty_analysis.copy()

if selected_statuses:
    filtered = filtered[
        filtered["claim_status"].isin(selected_statuses)
    ]

if selected_models:
    filtered = filtered[
        filtered["model"].isin(selected_models)
    ]

if filtered.empty:
    st.warning("No warranty records match the selected filters.")
    st.stop()

# KPI calculations
total_claims = len(filtered)
total_cost = filtered["claim_cost"].sum()
average_cost = filtered["claim_cost"].mean()

pending_claims = (
    filtered["claim_status"].astype(str).str.lower() == "pending"
).sum()

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Claims", f"{total_claims:,}")
col2.metric("Total Warranty Cost", f"₹{total_cost:,.0f}")
col3.metric("Average Claim Cost", f"₹{average_cost:,.0f}")
col4.metric("Pending Claims", f"{pending_claims:,}")

st.divider()

# Claim status analysis
st.subheader("Claim Status Distribution")

status_counts = (
    filtered["claim_status"]
    .value_counts()
    .reset_index()
)

status_counts.columns = ["claim_status", "claim_count"]

col1, col2 = st.columns(2)

with col1:
    fig_status = px.pie(
        status_counts,
        names="claim_status",
        values="claim_count",
        hole=0.45,
        title="Claims by Status"
    )
    st.plotly_chart(fig_status, use_container_width=True)

with col2:
    fig_status_bar = px.bar(
        status_counts,
        x="claim_status",
        y="claim_count",
        color="claim_status",
        text="claim_count",
        title="Number of Claims by Status"
    )
    fig_status_bar.update_layout(
        xaxis_title="Claim Status",
        yaxis_title="Number of Claims",
        showlegend=False
    )
    st.plotly_chart(fig_status_bar, use_container_width=True)

st.divider()

# Warranty cost by vehicle model
st.subheader("Warranty Cost by Vehicle Model")

model_cost = (
    filtered.groupby("model", as_index=False)
    .agg(
        total_claims=("claim_id", "count"),
        total_warranty_cost=("claim_cost", "sum"),
        average_claim_cost=("claim_cost", "mean")
    )
    .sort_values("total_warranty_cost", ascending=False)
)

fig_model_cost = px.bar(
    model_cost,
    x="model",
    y="total_warranty_cost",
    color="model",
    text_auto=".2s",
    title="Total Warranty Cost by Vehicle Model"
)

fig_model_cost.update_layout(
    xaxis_title="Vehicle Model",
    yaxis_title="Warranty Cost (₹)",
    showlegend=False
)

st.plotly_chart(fig_model_cost, use_container_width=True)

st.dataframe(
    model_cost.style.format({
        "total_warranty_cost": "₹{:,.0f}",
        "average_claim_cost": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.divider()

# Monthly warranty trend
st.subheader("Monthly Warranty Cost Trend")

if "claim_date" in filtered.columns:
    monthly_data = filtered.dropna(subset=["claim_date"]).copy()

    if not monthly_data.empty:
        monthly_data["month"] = (
            monthly_data["claim_date"].dt.to_period("M").astype(str)
        )

        monthly_cost = (
            monthly_data.groupby("month", as_index=False)
            .agg(
                total_warranty_cost=("claim_cost", "sum"),
                total_claims=("claim_id", "count")
            )
            .sort_values("month")
        )

        fig_monthly = px.line(
            monthly_cost,
            x="month",
            y="total_warranty_cost",
            markers=True,
            title="Monthly Warranty Cost"
        )

        fig_monthly.update_layout(
            xaxis_title="Month",
            yaxis_title="Warranty Cost (₹)"
        )

        st.plotly_chart(fig_monthly, use_container_width=True)
    else:
        st.info("No valid claim dates are available for the monthly trend.")

# Warranty records
st.divider()
st.subheader("Warranty Claim Records")

display_columns = [
    column for column in [
        "claim_id",
        "vehicle_id",
        "model",
        "plant",
        "claim_date",
        "claim_cost",
        "claim_status"
    ]
    if column in filtered.columns
]

st.dataframe(
    filtered[display_columns].sort_values(
        by="claim_date",
        ascending=False
    ) if "claim_date" in display_columns else filtered[display_columns],
    use_container_width=True,
    hide_index=True
)

# Download
csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Warranty Data",
    data=csv_data,
    file_name="filtered_warranty_analysis.csv",
    mime="text/csv"
)

st.caption(
    "Note: This project uses simulated automotive warranty data. "
    "The results demonstrate analytical methods and do not represent "
    "actual company warranty performance."
)
