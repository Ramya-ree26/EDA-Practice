from extract import extract
from load import load
from transform_elt import transform_elt
from validate import validate
import pandas as pd

from sqlalchemy import create_engine
from config import DB_CONFIG


def run_elt():

    # 1. Extract
    raw = extract()

    # 2. Load raw data into MySQL
    load(
        raw,
        table_name="passengers_raw",
        if_exists="replace"
    )

    # 3. Transform inside MySQL
    transform_elt()

    # 4. Read transformed data
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
    )

    try:
        clean = pd.read_sql_table(
            "passengers_clean",
            con=engine
        )

        # 5. Validate
        validate(clean)

        print("Final ELT pipeline completed!")
        print("Final shape:", clean.shape)

    finally:
        engine.dispose()


if __name__ == "__main__":
    run_elt()