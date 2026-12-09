
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. LOAD DATASETS
# --------------------------------

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

production = pd.read_csv(DATA_DIR / "production.csv")
inspections = pd.read_csv(DATA_DIR / "inspections.csv")
defects = pd.read_csv(DATA_DIR / "defects.csv")
suppliers = pd.read_csv(DATA_DIR / "suppliers.csv")
warranty = pd.read_csv(DATA_DIR / "warranty.csv")

datasets = {
    "Production": production,
    "Inspections": inspections,
    "Defects": defects,
    "Suppliers": suppliers,
    "Warranty": warranty
}

# --------------------------------
# 2. BASIC DATASET INFORMATION
# --------------------------------

for name, df in datasets.items():

    print("\n" + "=" * 50)
    print(f"DATASET: {name}")
    print("=" * 50)

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nDataset dimensions:")
    print(df.shape)

    print("\nColumn information:")
    df.info()

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

# --------------------------------
# 3. PRODUCTION ANALYSIS
# --------------------------------

print("\n" + "=" * 50)
print("PRODUCTION ANALYSIS")
print("=" * 50)

print("\nVehicles produced:")
print(len(production))

print("\nProduction by vehicle model:")
print(production["model"].value_counts())

print("\nProduction by plant:")
print(production["plant"].value_counts())

# --------------------------------
# 4. INSPECTION ANALYSIS
# --------------------------------

print("\n" + "=" * 50)
print("INSPECTION ANALYSIS")
print("=" * 50)

print("\nInspection results:")
print(inspections["inspection_result"].value_counts())

total_inspections = len(inspections)
failed_inspections = (
    inspections["inspection_result"] == "Fail"
).sum()

failure_rate = (
    failed_inspections / total_inspections
) * 100

print(f"\nTotal inspections: {total_inspections}")
print(f"Failed inspections: {failed_inspections}")
print(f"Inspection failure rate: {failure_rate:.2f}%")

# --------------------------------
# 5. DEFECT ANALYSIS
# --------------------------------

print("\n" + "=" * 50)
print("DEFECT ANALYSIS")
print("=" * 50)

print("\nDefects by component:")
print(defects["component"].value_counts())

print("\nDefects by severity:")
print(defects["severity"].value_counts())

# --------------------------------
# 6. SUPPLIER ANALYSIS
# --------------------------------

print("\n" + "=" * 50)
print("SUPPLIER ANALYSIS")
print("=" * 50)

print(
    suppliers[["supplier_name", "component", "quality_score"]]
    .sort_values(by="quality_score")
)

# --------------------------------
# 7. WARRANTY ANALYSIS
# --------------------------------

print("\n" + "=" * 50)
print("WARRANTY ANALYSIS")
print("=" * 50)

print("\nWarranty claim statuses:")
print(warranty["claim_status"].value_counts())

print("\nTotal warranty claim cost:")
print(warranty["claim_cost"].sum())

print("\nAverage warranty claim cost:")
print(warranty["claim_cost"].mean())

print("\nEDA COMPLETED SUCCESSFULLY!")
