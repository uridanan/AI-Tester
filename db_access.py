import os
from dotenv import load_dotenv
import psycopg2  # Or import redshift_connector
import pandas as pd
from sqlalchemy import create_engine, text
from my_logs import *


# Load environment variables from .env file
load_dotenv()

# Redshift Configuration
REDSHIFT_HOST = os.getenv('REDSHIFT_HOST')
REDSHIFT_PORT = os.getenv('REDSHIFT_PORT', '5439')
REDSHIFT_DBNAME = os.getenv('REDSHIFT_DBNAME')
REDSHIFT_USER = os.getenv('REDSHIFT_USER')
REDSHIFT_PASSWORD = os.getenv('REDSHIFT_PASSWORD')


def run_sql_query(query):

    # Create connection string
    connection_string = f'redshift+psycopg2://{REDSHIFT_USER}:{REDSHIFT_PASSWORD}@{REDSHIFT_HOST}:{REDSHIFT_PORT}/{REDSHIFT_DBNAME}'
    # test_query = "SELECT * FROM public.ai_roas LIMIT 10"

    try:
        # Create SQLAlchemy engine
        engine = create_engine(connection_string)

        # Execute query and load into DataFrame
        # df = pd.read_sql_query(query, engine)

        # Execute the query with parameters
        with engine.connect() as connection:
            result = connection.execute(text(query), {})

            # Use mappings to get dictionaries
            rows = result.mappings().all()

            # Create DataFrame directly from list of dictionaries
            df = pd.DataFrame(rows)

            logging.info(f"{df.head()}")
            return df

    except Exception as err:
        logging.error(f"Error executing query on Redshift: {err}")
        return pd.DataFrame({'Error': [str(e)]})  # Return a DataFrame with the error
