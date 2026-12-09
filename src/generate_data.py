
import pandas as pd
import numpy as np
from pathlib import Path

# Reproducible synthetic data
rng = np.random.default_rng(42)

# Project directories
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------
# 1. SUPPLIER DATA
# --------------------------------

suppliers = pd.DataFrame({
    "supplier_id": [f"S{i:03d}" for i in range(1, 11)],
    "supplier_name": [
        "AutoParts India", "Precision Motors", "Global Components",
        "Prime Auto Supply", "TechDrive Systems", "Elite Components",
        "Metro Automotive", "Reliable Parts", "Advanced Mobility",
        "Universal Auto"
    ],
    "component": [
        "Brakes", "Engine", "Transmission", "Battery", "Electrical",
        "Suspension", "Steering", "Tyres", "Cooling", "Fuel System"
    ],
    "region": rng.choice(
        ["India", "Germany", "Japan", "South Korea"],
        size=10
    ),
    "quality_score": rng.integers(75, 100, size=10)
})

# --------------------------------
# 2. PRODUCTION DATA
# --------------------------------

n = 5000

models = ["SUV", "Sedan", "Hatchback", "Electric"]
plants = ["Pune", "Chennai", "Gurugram"]

production = pd.DataFrame({
    "vehicle_id": [f"V{i:05d}" for i in range(1, n + 1)],
    "model": rng.choice(models, n, p=[0.35, 0.25, 0.25, 0.15]),
    "plant": rng.choice(plants, n, p=[0.4, 0.35, 0.25]),
    "production_date": rng.choice(
        pd.date_range("2025-01-01", "2025-12-31"),
        n
    ),
    "production_cost": rng.integers(500000, 1800000, n)
})

# --------------------------------
# 3. INSPECTION DATA
# --------------------------------

# Different plants have different simulated defect risks
plant_risk = {
    "Pune": 0.07,
    "Chennai": 0.11,
    "Gurugram": 0.15
}

failure_probability = production["plant"].map(plant_risk).to_numpy(copy=True)

# Electric vehicles receive a slightly higher simulated risk
failure_probability += (
    production["model"].eq("Electric").to_numpy() * 0.03
)

failed = rng.random(n) < failure_probability

inspections = pd.DataFrame({
    "inspection_id": [f"I{i:05d}" for i in range(1, n + 1)],
    "vehicle_id": production["vehicle_id"],
    "inspection_date": production["production_date"] +
                       pd.to_timedelta(rng.integers(0, 4, n), unit="D"),
    "inspection_result": np.where(failed, "Fail", "Pass")
})

# --------------------------------
# 4. DEFECT DATA
# --------------------------------

components = suppliers["component"].tolist()

defect_types = {
    "Brakes": ["Brake Noise", "Brake Failure"],
    "Engine": ["Engine Noise", "Oil Leakage"],
    "Transmission": ["Gear Shifting Issue", "Transmission Noise"],
    "Battery": ["Battery Drain", "Charging Failure"],
    "Electrical": ["Wiring Issue", "Sensor Failure"],
    "Suspension": ["Suspension Noise", "Shock Absorber Failure"],
    "Steering": ["Steering Vibration", "Alignment Issue"],
    "Tyres": ["Uneven Wear", "Tyre Pressure Issue"],
    "Cooling": ["Coolant Leakage", "Overheating"],
    "Fuel System": ["Fuel Leakage", "Fuel Injection Issue"]
}

severity_levels = ["Low", "Medium", "High", "Critical"]
severity_weights = [0.35, 0.35, 0.22, 0.08]

defect_rows = []
defect_number = 1

for i, vehicle in production.iterrows():
    if failed[i]:
        number_of_defects = rng.integers(1, 4)

        for _ in range(number_of_defects):
            component = rng.choice(components)
            supplier = suppliers.loc[
                suppliers["component"] == component
            ].iloc[0]

            defect_rows.append({
                "defect_id": f"D{defect_number:05d}",
                "vehicle_id": vehicle["vehicle_id"],
                "component": component,
                "defect_type": rng.choice(defect_types[component]),
                "severity": rng.choice(
                    severity_levels,
                    p=severity_weights
                ),
                "supplier_id": supplier["supplier_id"]
            })

            defect_number += 1

defects = pd.DataFrame(
    defect_rows,
    columns=[
        "defect_id", "vehicle_id", "component",
        "defect_type", "severity", "supplier_id"
    ]
)

# --------------------------------
# 5. WARRANTY DATA
# --------------------------------

# Sample warranty claims from a portion of failed vehicles
failed_vehicles = production.loc[
    failed, "vehicle_id"
].to_numpy()

claim_count = int(len(failed_vehicles) * 0.35)

claim_vehicles = rng.choice(
    failed_vehicles,
    size=claim_count,
    replace=False
) if claim_count else []

warranty = pd.DataFrame({
    "claim_id": [f"W{i:05d}" for i in range(1, claim_count + 1)],
    "vehicle_id": claim_vehicles,
    "claim_date": (
        pd.Timestamp("2026-01-01") +
        pd.to_timedelta(rng.integers(0, 180, claim_count), unit="D")
    ),
    "claim_cost": rng.integers(2000, 50000, claim_count),
    "claim_status": rng.choice(
        ["Approved", "Pending", "Rejected"],
        claim_count,
        p=[0.70, 0.20, 0.10]
    )
})

# --------------------------------
# 6. EXPORT CSV FILES
# --------------------------------

datasets = {
    "production.csv": production,
    "inspections.csv": inspections,
    "defects.csv": defects,
    "suppliers.csv": suppliers,
    "warranty.csv": warranty
}

for filename, dataframe in datasets.items():
    dataframe.to_csv(RAW_DIR / filename, index=False)
    print(f"Created {filename}: {len(dataframe)} records")

print("\nAll automotive datasets generated successfully!")
