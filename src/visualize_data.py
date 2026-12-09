
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Project directory
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

# Create reports directory if it doesn't exist
REPORT_DIR.mkdir(exist_ok=True)

# Load datasets
production = pd.read_csv(DATA_DIR / "production.csv")
inspections = pd.read_csv(DATA_DIR / "inspections.csv")
defects = pd.read_csv(DATA_DIR / "defects.csv")
suppliers = pd.read_csv(DATA_DIR / "suppliers.csv")
warranty = pd.read_csv(DATA_DIR / "warranty.csv")

# Combine production and inspection data
data = pd.merge(
    production,
    inspections,
    on="vehicle_id",
    how="inner"
)

# Calculate failure rate by plant
plant_analysis = (
    data.groupby("plant")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("inspection_result", lambda x: (x == "Fail").sum())
    )
    .reset_index()
)

plant_analysis["failure_rate"] = (
    plant_analysis["failed_vehicles"] /
    plant_analysis["total_vehicles"]
) * 100

# Display results
print("\nFAILURE RATE BY PLANT")
print(plant_analysis.round(2).to_string(index=False))

# Create chart
sns.set_theme(style="whitegrid")

plt.figure(figsize=(9, 5))

sns.barplot(
    data=plant_analysis,
    x="plant",
    y="failure_rate"
)

plt.title("Vehicle Failure Rate by Manufacturing Plant")
plt.xlabel("Manufacturing Plant")
plt.ylabel("Failure Rate (%)")

plt.tight_layout()

# Save chart
plt.savefig(
    REPORT_DIR / "failure_rate_by_plant.png",
    dpi=300
)

plt.show()

print("\nChart saved successfully!")


# ----------------------------------
# Visualization 2: Failure Rate by Vehicle Model
# ----------------------------------

model_analysis = (
    data.groupby("model")
    .agg(
        total_vehicles=("vehicle_id", "count"),
        failed_vehicles=("inspection_result", lambda x: (x == "Fail").sum())
    )
    .reset_index()
)

model_analysis["failure_rate"] = (
    model_analysis["failed_vehicles"] /
    model_analysis["total_vehicles"]
) * 100

# Sort by failure rate (highest first)
model_analysis = model_analysis.sort_values(
    by="failure_rate",
    ascending=False
)

print("\nFAILURE RATE BY VEHICLE MODEL")
print(model_analysis.round(2).to_string(index=False))

# Create chart
plt.figure(figsize=(9, 5))

sns.barplot(
    data=model_analysis,
    x="model",
    y="failure_rate"
)

plt.title("Vehicle Failure Rate by Model")
plt.xlabel("Vehicle Model")
plt.ylabel("Failure Rate (%)")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "failure_rate_by_model.png",
    dpi=300
)

plt.show()

print("\nModel chart saved successfully!")


# ----------------------------------
# Visualization 3: Defects by Component
# ----------------------------------

component_analysis = (
    defects.groupby("component")
    .agg(
        total_defects=("defect_id", "count")
    )
    .reset_index()
)

# Sort components by defect count
component_analysis = component_analysis.sort_values(
    by="total_defects",
    ascending=False
)

print("\nDEFECTS BY COMPONENT")
print(component_analysis.to_string(index=False))

# Create horizontal bar chart
plt.figure(figsize=(10, 6))

sns.barplot(
    data=component_analysis,
    x="total_defects",
    y="component"
)

plt.title("Total Defects by Vehicle Component")
plt.xlabel("Number of Defects")
plt.ylabel("Vehicle Component")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "defects_by_component.png",
    dpi=300
)

plt.show()

print("\nComponent chart saved successfully!")


# ----------------------------------
# Visualization 4: Supplier Quality Scores
# ----------------------------------

supplier_analysis = suppliers.sort_values(
    by="quality_score",
    ascending=True
)

print("\nSUPPLIER QUALITY SCORES")
print(
    supplier_analysis[
        ["supplier_name", "component", "quality_score"]
    ].to_string(index=False)
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=supplier_analysis,
    x="quality_score",
    y="supplier_name"
)

plt.title("Supplier Quality Score Comparison")
plt.xlabel("Quality Score")
plt.ylabel("Supplier")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "supplier_quality_scores.png",
    dpi=300
)

plt.show()

print("\nSupplier chart saved successfully!")

# ----------------------------------
# Visualization 5: Defect Severity Distribution
# ----------------------------------

severity_analysis = (
    defects["severity"]
    .value_counts()
    .reset_index()
)

severity_analysis.columns = ["severity", "total_defects"]

print("\nDEFECT SEVERITY DISTRIBUTION")
print(severity_analysis.to_string(index=False))

# Create pie chart
plt.figure(figsize=(8, 8))

plt.pie(
    severity_analysis["total_defects"],
    labels=severity_analysis["severity"],
    autopct="%1.1f%%",
    startangle=90
)

plt.title("Defect Severity Distribution")

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "defect_severity_distribution.png",
    dpi=300
)

plt.show()

print("\nSeverity chart saved successfully!")


# ----------------------------------
# Visualization 6: Warranty Claim Cost Analysis
# ----------------------------------

warranty_analysis = (
    warranty.groupby("claim_status")
    .agg(
        total_claims=("claim_id", "count"),
        total_cost=("claim_cost", "sum")
    )
    .reset_index()
)

warranty_analysis = warranty_analysis.sort_values(
    by="total_cost",
    ascending=False
)

print("\nWARRANTY CLAIM COST ANALYSIS")
print(warranty_analysis.round(2).to_string(index=False))

# Display overall warranty metrics
total_warranty_cost = warranty["claim_cost"].sum()
average_claim_cost = warranty["claim_cost"].mean()
total_claims = warranty["claim_id"].nunique()

print(f"\nTotal warranty cost: ₹{total_warranty_cost:,.2f}")
print(f"Average claim cost: ₹{average_claim_cost:,.2f}")
print(f"Total warranty claims: {total_claims}")

# Create chart
plt.figure(figsize=(9, 5))

sns.barplot(
    data=warranty_analysis,
    x="claim_status",
    y="total_cost"
)

plt.title("Warranty Claim Cost by Status")
plt.xlabel("Claim Status")
plt.ylabel("Total Claim Cost (₹)")

plt.ticklabel_format(
    style="plain",
    axis="y"
)

plt.tight_layout()

plt.savefig(
    REPORT_DIR / "warranty_claim_costs.png",
    dpi=300
)

plt.show()

print("\nWarranty chart saved successfully!")
