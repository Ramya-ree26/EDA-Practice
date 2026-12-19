import pandas as pd

# TRANSFORM: Clean the extracted data and create analytical features.
INPUT_FILE = "extracted_food_orders.csv"
OUTPUT_FILE = "transformed_food_orders.csv"

def transform_data():
    data = pd.read_csv(INPUT_FILE)

    # Remove duplicate orders using the order identifier.
    data = data.drop_duplicates(subset=["Order ID"], keep="first").copy()

    # Convert monetary columns to numeric and fill missing values with median.
    numeric_columns = [
        "Order Value",
        "Delivery Fee",
        "Commission Fee",
        "Payment Processing Fee",
        "Refunds/Chargebacks"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        median_value = data[column].median()
        if pd.notna(median_value):
            data[column] = data[column].fillna(median_value)

    # Fill missing categorical values.
    data["Payment Method"] = data["Payment Method"].fillna("Unknown")

    # Use "No Discount" only if a blank discount means no offer was applied
    # in the source system. Otherwise use "Unknown" or "Not Specified".
    data["Discounts and Offers"] = (
        data["Discounts and Offers"].fillna("No Discount")
    )

    for column in ["Weather Condition", "Order Channel"]:
        data[column] = data[column].fillna("Unknown")

    # Convert date/time fields.
    data["Order Date and Time"] = pd.to_datetime(
        data["Order Date and Time"], errors="coerce"
    )
    data["Delivery Date and Time"] = pd.to_datetime(
        data["Delivery Date and Time"], errors="coerce"
    )

    # Feature engineering: add exactly three columns.
    data["Delivery Duration (Minutes)"] = (
        data["Delivery Date and Time"] - data["Order Date and Time"]
    ).dt.total_seconds() / 60

    data["Order Date"] = data["Order Date and Time"].dt.date
    data["Order Hour"] = data["Order Date and Time"].dt.hour

    data.to_csv(OUTPUT_FILE, index=False)

    print("Transformation completed.")
    print("Rows after duplicate removal:", len(data))
    print("Columns after feature engineering:", len(data.columns))
    print(f"Transformed data saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    transform_data()
