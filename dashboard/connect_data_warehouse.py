import os

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv

def query_flights(query="SELECT * FROM mart_flight_punctuality"):
    # Läser inloggningen från .env i projektroten

    load_dotenv()

    with snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        private_key_file=os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH"), 
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
        role=os.getenv("SNOWFLAKE_ROLE"),

    ) as conn:
        df = pd.read_sql(query, conn)

        return df
