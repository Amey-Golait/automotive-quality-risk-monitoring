
import streamlit as st
import pandas as pd
import plotly.express as px

from shared import load_data


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Supplier & Component Quality",
    page_icon="🔧",
    layout="wide"
)

st.title("🔧 Supplier & Component Quality")
st.caption(
    "Monitor component defects, supplier performance, "
    "and defect severity."
)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

production, inspections, defects, suppliers, warranty = load_data()


# --------------------------------------------------
# RISK CLASSIFICATION
# --------------------------------------------------

def classify_supplier_risk(severe_defect_rate):

    if severe_defect_rate >= 35:
        return "High Risk"

    elif severe_defect_rate >= 25:
        return "Medium Risk"

    else:
        return "Low Risk"


risk_colors = {
    "Low Risk": "#16A34A",
    "Medium Risk": "#F59E0B",
    "High Risk": "#DC2626"
}


# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

total_defects = len(defects)

high_defects = len(
    defects[defects["severity"] == "High"]
)

critical_defects = len(
    defects[defects["severity"] == "Critical"]
)

severe_defects = high_defects + critical_defects

severe_defect_percentage = (
    severe_defects / total_defects * 100
    if total_defects > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Defects", f"{total_defects:,}")
col2.metric("High Severity", f"{high_defects:,}")
col3.metric("Critical Defects", f"{critical_defects:,}")
col4.metric("Severe Defect Share", f"{severe_defect_percentage:.2f}%")


st.divider()


# --------------------------------------------------
# COMPONENT DEFECT ANALYSIS
# --------------------------------------------------

st.subheader("Defects by Component")

component_analysis = (
    defects.groupby("component")
    .size()
    .reset_index(name="defect_count")
    .sort_values("defect_count", ascending=False)
)

if not component_analysis.empty:

    fig_component = px.bar(
        component_analysis,
        x="component",
        y="defect_count",
        color="defect_count",
        text="defect_count",
        color_continuous_scale="Reds",
        title="Defect Count by Component"
    )

    fig_component.update_traces(
        textposition="outside"
    )

    fig_component.update_layout(
        xaxis_title="Component",
        yaxis_title="Number of Defects",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        fig_component,
        use_container_width=True
    )

    st.dataframe(
        component_analysis,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No component defect records available.")


st.divider()


# --------------------------------------------------
# SUPPLIER PERFORMANCE ANALYSIS
# --------------------------------------------------

st.subheader("Supplier Performance")


# Merge defect records with supplier information
supplier_defects = pd.merge(
    defects,
    suppliers.drop(columns=["component"]),
    on="supplier_id",
    how="left",
    validate="many_to_one"
)


# Aggregate supplier defect information
supplier_analysis = (
    supplier_defects.groupby(
        ["supplier_id", "supplier_name", "quality_score"]
    )
    .agg(
        total_defects=("defect_id", "count"),

        high_defects=(
            "severity",
            lambda x: (x == "High").sum()
        ),

        critical_defects=(
            "severity",
            lambda x: (x == "Critical").sum()
        )
    )
    .reset_index()
)


# Calculate severe defects
supplier_analysis["severe_defects"] = (
    supplier_analysis["high_defects"]
    + supplier_analysis["critical_defects"]
)


# Calculate percentage of severe defects
supplier_analysis["severe_defect_rate"] = (
    supplier_analysis["severe_defects"]
    / supplier_analysis["total_defects"] * 100
)


# Assign supplier risk
supplier_analysis["risk_level"] = (
    supplier_analysis["severe_defect_rate"]
    .apply(classify_supplier_risk)
)


# Supplier chart
if not supplier_analysis.empty:

    fig_supplier = px.bar(
        supplier_analysis.sort_values(
            "severe_defect_rate",
            ascending=False
        ),
        x="supplier_name",
        y="severe_defect_rate",
        color="risk_level",
        text="severe_defect_rate",
        color_discrete_map=risk_colors,
        title="Supplier Risk Based on Severe Defect Share",
        hover_data=[
            "total_defects",
            "high_defects",
            "critical_defects",
            "quality_score",
            "risk_level"
        ]
    )

    fig_supplier.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig_supplier.update_layout(
        xaxis_title="Supplier",
        yaxis_title="High and Critical Defects (%)",
        yaxis_ticksuffix="%",
        legend_title="Risk Category"
    )

    st.plotly_chart(
        fig_supplier,
        use_container_width=True
    )


    # Supplier summary table
    st.subheader("Supplier Quality Summary")

    st.dataframe(
        supplier_analysis.sort_values(
            ["critical_defects", "severe_defect_rate"],
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No supplier defect records available.")


st.divider()


# --------------------------------------------------
# DEFECT SEVERITY ANALYSIS
# --------------------------------------------------

st.subheader("Defect Severity Distribution")

severity_analysis = (
    defects.groupby("severity")
    .size()
    .reset_index(name="defect_count")
)

if not severity_analysis.empty:

    fig_severity = px.pie(
        severity_analysis,
        names="severity",
        values="defect_count",
        hole=0.45,
        title="Distribution of Defect Severity"
    )

    st.plotly_chart(
        fig_severity,
        use_container_width=True
    )

else:
    st.info("No defect severity records available.")


st.divider()


# --------------------------------------------------
# SUPPLIER RISK CLASSIFICATION GUIDE
# --------------------------------------------------

st.subheader("Supplier Risk Classification Guide")

col1, col2, col3 = st.columns(3)

col1.success(
    "Low Risk\n\nSevere defect share below 25%"
)

col2.warning(
    "Medium Risk\n\nSevere defect share from 25% to below 35%"
)

col3.error(
    "High Risk\n\nSevere defect share of 35% or above"
)


# --------------------------------------------------
# DOWNLOAD SUPPLIER REPORT
# --------------------------------------------------

st.divider()

st.subheader("Download Supplier Report")

csv_data = supplier_analysis.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Supplier Analysis CSV",
    data=csv_data,
    file_name="supplier_quality_report.csv",
    mime="text/csv"
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.caption(
    "Note: All supplier scores and defect records are simulated. "
    "Supplier risk is based on the share of high and critical defects. "
    "These are project-defined thresholds, not industry standards. "
    "Defect counts do not establish supplier fault."
)
