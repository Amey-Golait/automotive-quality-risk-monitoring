
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. LOAD DATA
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

suppliers = pd.read_csv(DATA_DIR / "suppliers.csv")
defects = pd.read_csv(DATA_DIR / "defects.csv")
production = pd.read_csv(DATA_DIR / "production.csv")

total_vehicles = production["vehicle_id"].nunique()

# --------------------------------
# 2. JOIN DEFECTS WITH SUPPLIERS
# --------------------------------

supplier_defects = pd.merge(
    defects,
    suppliers.drop(columns=["component"]),
    on="supplier_id",
    how="left",
    validate="many_to_one"
)

print("\nSUPPLIER DEFECT DATA")
print(supplier_defects.head())

# --------------------------------
# 3. SUPPLIER PERFORMANCE
# --------------------------------

supplier_performance = (
    supplier_defects.groupby(
        ["supplier_id", "supplier_name", "component", "quality_score"]
    )
    .agg(
        total_defects=("defect_id", "count"),
        high_defects=(
            "severity",
            lambda x: x.isin(["High", "Critical"]).sum()
        ),
        critical_defects=(
            "severity",
            lambda x: (x == "Critical").sum()
        )
    )
    .reset_index()
)

# Normalize defect counts by production volume
supplier_performance["defects_per_1000_vehicles"] = (
    supplier_performance["total_defects"] /
    total_vehicles
) * 1000

supplier_performance = supplier_performance.sort_values(
    by="defects_per_1000_vehicles",
    ascending=False
)

print("\nSUPPLIER QUALITY PERFORMANCE")
print(supplier_performance.round(2).to_string(index=False))

# --------------------------------
# 4. LOWEST QUALITY SCORE
# --------------------------------

print("\nSUPPLIERS WITH LOWEST QUALITY SCORES")

print(
    suppliers.sort_values(
        by="quality_score"
    )[["supplier_name", "component", "quality_score"]]
    .to_string(index=False)
)

# --------------------------------
# 5. COMPONENT ANALYSIS
# --------------------------------

component_analysis = (
    supplier_defects.groupby("component")
    .agg(
        total_defects=("defect_id", "count"),
        high_defects=(
            "severity",
            lambda x: x.isin(["High", "Critical"]).sum()
        )
    )
    .reset_index()
)

component_analysis["defects_per_1000_vehicles"] = (
    component_analysis["total_defects"] /
    total_vehicles
) * 1000

component_analysis = component_analysis.sort_values(
    by="defects_per_1000_vehicles",
    ascending=False
)

print("\nCOMPONENT QUALITY ANALYSIS")
print(component_analysis.round(2).to_string(index=False))

# --------------------------------
# 6. SEVERITY ANALYSIS
# --------------------------------

print("\nDEFECT SEVERITY DISTRIBUTION")

print(
    supplier_defects["severity"]
    .value_counts()
    .to_string()
)

# --------------------------------
# 7. BUSINESS FINDINGS
# --------------------------------

worst_supplier = supplier_performance.iloc[0]

lowest_score_supplier = suppliers.loc[
    suppliers["quality_score"].idxmin()
]

print("\nBUSINESS FINDINGS")

print(
    f"Supplier with most defects: "
    f"{worst_supplier['supplier_name']}"
)

print(
    f"Defect count: {worst_supplier['total_defects']}"
)

print(
    f"Lowest quality score: "
    f"{lowest_score_supplier['supplier_name']}"
)

print(
    f"Quality score: {lowest_score_supplier['quality_score']}"
)

print("\nSUPPLIER ANALYSIS COMPLETED!")
