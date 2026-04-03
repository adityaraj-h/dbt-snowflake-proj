import snowflake.connector
import csv
import os

SNOWFLAKE_CONFIG = {
    "user": "ADITYARAJH25",
    "password": os.environ.get("SNOWFLAKE_PASSWORD"),
    "account": "NWKPJVO-NH89794", 
    "warehouse": "COMPUTE_WH",
    "database": "ANALYTICS",
    "schema": "RAW",
}

CSV_FILE_PATH = "GoldUSD.csv"
TABLE_NAME = "Gold_data"  


def infer_columns_from_csv(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
    # everything as VARCHAR for raw ingestion — no type assumptions
    return [(h.strip().replace(" ", "_"), "VARCHAR") for h in headers]


def create_table(cursor, table_name, columns):
    col_defs = ", ".join(f"{name} VARCHAR" for name, _ in columns)
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
    cursor.execute(f"CREATE TABLE {table_name} ({col_defs})")
    print(f"Table {table_name} created.")



def load_csv(cursor, table_name, filepath, columns):
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [
            tuple(row.get(col.replace("_", " "), "") for col, _ in columns)
            for row in reader
        ]
    placeholders = ", ".join(["%s"] * len(columns))
    insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
    cursor.executemany(insert_sql, rows)
    print(f"Loaded {len(rows)} rows into {table_name}.")

conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
cursor = conn.cursor()

columns = infer_columns_from_csv(CSV_FILE_PATH)
create_table(cursor, TABLE_NAME, columns)
load_csv(cursor, TABLE_NAME, CSV_FILE_PATH, columns)

conn.commit()
cursor.close()
conn.close()
print("Done.")