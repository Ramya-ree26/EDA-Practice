# load.py
from urllib.parse import quote_plus
 
from sqlalchemy import create_engine
 
from config import DB_CONFIG
 
 
def load(df, table_name="passengers", if_exists="replace"):
    """Load a DataFrame into MySQL. Use 'replace' for a fresh table or 'append' for later batches."""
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
        df.to_sql(table_name, con=engine, if_exists=if_exists, index=False)
        print(f"Loaded {len(df)} rows into '{table_name}' table (mode: {if_exists})")
    finally:
        engine.dispose()
 
 