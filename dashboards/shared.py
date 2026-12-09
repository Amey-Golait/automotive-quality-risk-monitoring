
from pathlib import Path

import pandas as pd
import streamlit as st


# Project paths
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw"


# Load all datasets once and cache them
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

    warranty["claim_date"] = pd.to_datetime(
        warranty["claim_date"]
    )

    return production, inspections, defects, suppliers, warranty


# Apply common plant, model, and date filters
def filter_data(
    production,
    inspections,
    selected_plants=None,
    selected_models=None,
    start_date=None,
    end_date=None
):

    filtered_production = production.copy()

    if selected_plants:
        filtered_production = filtered_production[
            filtered_production["plant"].isin(selected_plants)
        ]

    if selected_models:
        filtered_production = filtered_production[
            filtered_production["model"].isin(selected_models)
        ]

    if start_date is not None:
        filtered_production = filtered_production[
            filtered_production["production_date"] >= pd.Timestamp(start_date)
        ]

    if end_date is not None:
        filtered_production = filtered_production[
            filtered_production["production_date"] < (
                pd.Timestamp(end_date) + pd.Timedelta(days=1)
            )
        ]

    filtered_vehicles = filtered_production.merge(
        inspections,
        on="vehicle_id",
        how="left"
    )

    filtered_vehicles["is_failed"] = (
        filtered_vehicles["inspection_result"] == "Fail"
    )

    return filtered_production, filtered_vehicles

def classify_risk(failure_rate):

    if failure_rate >= 12:
        return "High Risk"

    elif failure_rate >= 8:
        return "Medium Risk"

    else:
        return "Low Risk"
