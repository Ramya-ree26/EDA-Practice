import pandas as pd
import sqlite3

# LOAD: Save transformed data as a final CSV and SQLite table.
INPUT_FILE = "transformed_food_orders.csv"
OUTPUT_FILE = "processed_food_orders.csv"
DATABASE_FILE = "food_orders.db"
TABLE_NAME = "food_orders"

def load_data():
    data = pd.read_csv(INPUT_FILE)

    # Load to CSV.
    data.to_csv(OUTPUT_FILE, index=False)

    # Load to SQLite database.
    with sqlite3.connect(DATABASE_FILE) as connection:
        data.to_sql(TABLE_NAME, connection, if_exists="replace", index=False)

    print("Load completed.")
    print("Final shape:", data.shape)
    print(f"CSV saved as {OUTPUT_FILE}")
    print(f"SQLite table: {TABLE_NAME} in {DATABASE_FILE}")

if __name__ == "__main__":
    load_data()
