
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = ROOT / "data" / "automotive_quality.db"
SQL_FILE = ROOT / "sql" / "analysis.sql"

connection = sqlite3.connect(DATABASE_PATH)

with open(SQL_FILE, "r") as file:
    sql_script = file.read()

cursor = connection.cursor()

# Execute each query separately
queries = sql_script.split(";")

for query in queries:
    if query.strip():
        print("\nQUERY RESULT")
        print("-" * 50)

        cursor.execute(query)

        if cursor.description:
            columns = [column[0] for column in cursor.description]
            print(columns)

            for row in cursor.fetchall():
                print(row)

connection.close()
