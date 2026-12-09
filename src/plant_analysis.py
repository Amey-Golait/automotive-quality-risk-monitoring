
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. LOAD DATA
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

production = pd.read_csv(DATA_DIR / "production.csv")
inspections = pd.read_csv(DATA_DIR / "inspections.csv")
defects = pd.read_csv(DATA_DIR / "defects.csv")

# --------------------------------
# 2. JOIN PRODUCTION AND INSPECTIONS
# --------------------------------

vehicle_data = pd.merge(
    production,
    inspections,
    on="vehicle_id",
    how="inner"
)

print("\nJOINED VEHICLE DATA")
print(vehicle_data.head())

# --------------------------------
# 3. PLANT PERFORMANCE
# --------------------------------

plant_performance = (
    vehicle_data.groupby("plant")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=(
            "inspection_result",
            lambda x: (x == "Fail").sum()
        )
    )
    .reset_index()
)

plant_performance["failure_rate"] = (
    plant_performance["failed_vehicles"] /
    plant_performance["total_vehicles"]
) * 100

plant_performance = plant_performance.sort_values(
    by="failure_rate",
    ascending=False
)

print("\nPLANT QUALITY PERFORMANCE")
print(plant_performance.round(2).to_string(index=False))

# --------------------------------
# 4. VEHICLE MODEL PERFORMANCE
# --------------------------------

model_performance = (
    vehicle_data.groupby("model")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=(
            "inspection_result",
            lambda x: (x == "Fail").sum()
        )
    )
    .reset_index()
)

model_performance["failure_rate"] = (
    model_performance["failed_vehicles"] /
    model_performance["total_vehicles"]
) * 100

print("\nMODEL QUALITY PERFORMANCE")
print(
    model_performance.sort_values(
        by="failure_rate",
        ascending=False
    ).round(2).to_string(index=False)
)

# --------------------------------
# 5. DEFECTS BY PLANT
# --------------------------------

plant_defects = pd.merge(
    defects,
    production[["vehicle_id", "plant"]],
    on="vehicle_id",
    how="left"
)

defects_by_plant = (
    plant_defects.groupby("plant")
    .agg(total_defects=("defect_id", "count"))
    .reset_index()
    .sort_values(by="total_defects", ascending=False)
)

print("\nDEFECTS BY PLANT")
print(defects_by_plant.to_string(index=False))

# --------------------------------
# 6. FINAL FINDINGS
# --------------------------------

worst_plant = plant_performance.iloc[0]

print("\nBUSINESS FINDINGS")
print(
    f"Worst-performing plant: {worst_plant['plant']}"
)
print(
    f"Inspection failure rate: "
    f"{worst_plant['failure_rate']:.2f}%"
)

print("\nPLANT ANALYSIS COMPLETED!")
