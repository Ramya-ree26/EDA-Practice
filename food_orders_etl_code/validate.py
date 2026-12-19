import pandas as pd
import sqlite3
from pathlib import Path

# VALIDATION: Check the final CSV and SQLite table after loading.
CSV_FILE = "processed_food_orders.csv"
DATABASE_FILE = "food_orders.db"
TABLE_NAME = "food_orders"
REPORT_FILE = "validation_report.txt"

def validate_data():
    data = pd.read_csv(CSV_FILE)

    checks = []

    def record_check(name, passed, details):
        status = "PASS" if passed else "FAIL"
        checks.append((name, status, details))
        print(f"{status}: {name} - {details}")

    # 1. Expected row count after duplicate Order IDs are removed.
    record_check(
        "Expected row count",
        len(data) == 1000,
        f"Found {len(data)} rows; expected 1000 for this source file."
    )

    # 2. Expected columns: 14 original + 3 engineered features.
    record_check(
        "Expected column count",
        len(data.columns) == 17,
        f"Found {len(data.columns)} columns; expected 17."
    )

    # 3. Missing values.
    missing_count = int(data.isna().sum().sum())
    record_check(
        "No missing values",
        missing_count == 0,
        f"Total missing cells: {missing_count}."
    )

    # 4. Duplicate order IDs.
    duplicate_orders = int(data["Order ID"].duplicated().sum())
    record_check(
        "No duplicate Order IDs",
        duplicate_orders == 0,
        f"Duplicate Order IDs: {duplicate_orders}."
    )

    # 5. Negative monetary values.
    money_columns = [
        "Order Value", "Delivery Fee", "Commission Fee",
        "Payment Processing Fee", "Refunds/Chargebacks"
    ]
    negative_counts = {}
    for column in money_columns:
        values = pd.to_numeric(data[column], errors="coerce")
        negative_counts[column] = int((values < 0).sum())

    negative_total = sum(negative_counts.values())
    record_check(
        "No negative monetary values",
        negative_total == 0,
        f"Negative values by column: {negative_counts}."
    )

    # 6. Delivery must not be earlier than order.
    order_time = pd.to_datetime(data["Order Date and Time"], errors="coerce")
    delivery_time = pd.to_datetime(data["Delivery Date and Time"], errors="coerce")
    invalid_time_count = int((delivery_time < order_time).sum())
    record_check(
        "Delivery timestamp follows order timestamp",
        invalid_time_count == 0,
        f"Invalid timestamp pairs: {invalid_time_count}."
    )

    # 7. Delivery duration should not be negative.
    duration = pd.to_numeric(
        data["Delivery Duration (Minutes)"], errors="coerce"
    )
    negative_duration_count = int((duration < 0).sum())
    record_check(
        "No negative delivery durations",
        negative_duration_count == 0,
        f"Negative delivery durations: {negative_duration_count}."
    )

    # 8. Verify that the SQLite table was loaded and has matching row count.
    try:
        with sqlite3.connect(DATABASE_FILE) as connection:
            db_count = pd.read_sql_query(
                f"SELECT COUNT(*) AS count FROM {TABLE_NAME}", connection
            )["count"].iloc[0]
        record_check(
            "SQLite row count matches CSV",
            int(db_count) == len(data),
            f"CSV rows: {len(data)}; SQLite rows: {db_count}."
        )
    except Exception as error:
        record_check("SQLite table available", False, str(error))

    # Save a validation report.
    with open(REPORT_FILE, "w", encoding="utf-8") as report:
        report.write("FOOD ORDERS ETL VALIDATION REPORT\n")
        report.write("=" * 40 + "\n")
        for name, status, details in checks:
            report.write(f"{status}: {name} - {details}\n")

        passed = sum(status == "PASS" for _, status, _ in checks)
        report.write(f"\nPassed: {passed}/{len(checks)} checks\n")

    print(f"\nValidation report saved to {REPORT_FILE}")

if __name__ == "__main__":
    validate_data()
