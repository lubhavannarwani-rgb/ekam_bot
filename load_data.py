
import pandas as pd
import psycopg
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

EXCEL_FILE = "grihasta_practice_data.xlsx"


# Convert Pandas data types into PostgreSQL data types
def get_postgres_type(dtype):       #This function converts Pandas data types into PostgreSQL data types.

    if pd.api.types.is_integer_dtype(dtype):
        return "BIGINT"

    elif pd.api.types.is_float_dtype(dtype):
        return "DOUBLE PRECISION"

    elif pd.api.types.is_bool_dtype(dtype):
        return "BOOLEAN"

    elif pd.api.types.is_datetime64_any_dtype(dtype):
        return "TIMESTAMP"

    else:
        return "TEXT"


# Read all Excel sheets
excel_data = pd.read_excel(
    EXCEL_FILE,
    sheet_name=None  # None tells Pandas to read all sheets, not just the first sheet.
)


# Connect to PostgreSQL
conn = psycopg.connect(DATABASE_URL)    #help to connect with database

cur = conn.cursor()    ## help for query 


# Process every Excel sheet
for sheet_name, df in excel_data.items():

    if sheet_name.lower() == "readme":
        continue

    # Create table if it does not exist
    columns = []

    for column_name, dtype in df.dtypes.items():
        postgres_type = get_postgres_type(dtype)
        columns.append(f'"{column_name}" {postgres_type}')

    columns_sql = ", ".join(columns)

    create_table_query = f'''
        CREATE TABLE IF NOT EXISTS "{sheet_name}" (
            {columns_sql}
        )
    '''

    cur.execute(create_table_query)

    # Prepare column names
    column_names = [f'"{col}"' for col in df.columns]     #Automatically gets every column name from the current sheet.
    columns_part = ", ".join(column_names)

    # Prepare placeholders
    placeholders = ", ".join(["%s"] * len(df.columns))    #If a sheet has 3 columns, it generates:%s, %s, %s These are parameter placeholders. They help safely pass values separately from the SQL query.

    # Generate INSERT query
    insert_query = f'''
        INSERT INTO "{sheet_name}" ({columns_part})
        VALUES ({placeholders})
    '''

    # Convert DataFrame rows into Python tuples
    rows = [
        tuple(None if pd.isna(value) else value for value in row)
        for row in df.itertuples(index=False, name=None)           #Converts each DataFrame row into a Python tuple.
    ]

    # Insert all rows
    cur.executemany(insert_query, rows)    #Executes the same INSERT query for multiple rows.

    print(f"[OK] Inserted {len(rows)} rows into {sheet_name}")

# Save all changes
conn.commit()

cur.close()
conn.close()

print("\nAll Excel data inserted successfully!")

