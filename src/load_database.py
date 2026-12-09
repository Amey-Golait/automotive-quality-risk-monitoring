
import pandas as pd
import sqlite3
from pathlib import Path

# Project directories
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
DATABASE_DIR = ROOT / "data"

# Database file
DATABASE_PATH = DATABASE_DIR / "automotive_quality.db"

# Connect to SQLite database
connection = sqlite3.connect(DATABASE_PATH)

# CSV files to import
datasets = {
    "production": "production.csv",
    "inspections": "inspections.csv",
    "defects": "defects.csv",
    "suppliers": "suppliers.csv",
    "warranty": "warranty.csv"
}

# Import each CSV into a database table
for table_name, file_name in datasets.items():

    file_path = DATA_DIR / file_name

    df = pd.read_csv(file_path)

    df.to_sql(
        table_name,
        connection,
        if_exists="replace",
        index=False
    )

    print(f"{table_name} table created: {len(df)} records")

# Verify database tables
cursor = connection.cursor()

cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
)

tables = cursor.fetchall()

print("\nDATABASE TABLES")

for table in tables:
    print(table[0])

connection.close()

print("\nDATABASE CREATED SUCCESSFULLY!")
