# load.py
from urllib.parse import quote_plus
 
import pandas as pd
from sqlalchemy import create_engine
 
from config import DB_CONFIG
 
 
def load(df, table_name="passengers2", if_exists="replace"):
    """Load a DataFrame into MySQL, retrieve the stored data, and return it as a DataFrame."""
 
    user = quote_plus(str(DB_CONFIG["user"]))
    password = quote_plus(str(DB_CONFIG["password"]))
    host = DB_CONFIG.get("host", "localhost")
    port = DB_CONFIG.get("port", 3306)
    database = quote_plus(str(DB_CONFIG["database"]))
 
    conn_str = (
        f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}"
    )
 
    engine = create_engine(conn_str)
 
    try:
        # Step 1: Load the DataFrame into MySQL
        df.to_sql(
            table_name,
            con=engine,
            if_exists=if_exists,
            index=False
        )
 
        print(
            f"Loaded {len(df)} rows into '{table_name}' "
            f"table (mode: {if_exists})"
        )
 
        # Step 2: Retrieve the stored data from MySQL
        with engine.connect() as connection:
            result_df = pd.read_sql_table(
                table_name,
                con=connection
            )
 
        print("Data retrieved successfully from MySQL.")
 
        # Step 3: Return the retrieved data as a DataFrame
        return result_df
 
    finally:
        engine.dispose()
 
 