import pandas as pd

# EXTRACT: Read the original CSV and save a working copy.
SOURCE_FILE = "food_orders.csv"
EXTRACTED_FILE = "extracted_food_orders.csv"

def extract_data():
    data = pd.read_csv(SOURCE_FILE)
    print("Extraction completed.")
    print("Rows:", data.shape[0])
    print("Columns:", data.shape[1])

    data.to_csv(EXTRACTED_FILE, index=False)
    print(f"Extracted data saved to {EXTRACTED_FILE}")

if __name__ == "__main__":
    extract_data()
