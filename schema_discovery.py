
import os
import json
import psycopg

from dotenv import load_dotenv


# STEP 1: Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


# STEP 2: Dynamic schema discovery function
def discover_schema(db_url):

    if not db_url:
        raise ValueError("Database URL is missing!")

    schema = {}

    try:
        # Connect to the database provided by the user
        with psycopg.connect(db_url) as conn:

            print("PostgreSQL connected successfully!")

            # STEP 3: Discover all tables in the current schema
            tables = conn.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = current_schema()
                AND table_type = 'BASE TABLE'
                ORDER BY table_name;
            """).fetchall()

            # Initialize schema dictionary
            for table in tables:

                table_name = table[0]

                schema[table_name] = {
                    "columns": {},
                    "primary_keys": [],
                    "foreign_keys": []
                }

            # STEP 4: Discover columns and data types
            columns = conn.execute("""
                SELECT
                    table_name,
                    column_name,
                    data_type
                FROM information_schema.columns
                WHERE table_schema = current_schema()
                ORDER BY table_name, ordinal_position;
            """).fetchall()

            for table_name, column_name, data_type in columns:

                schema[table_name]["columns"][column_name] = data_type

            # STEP 5: Discover Primary Keys and Foreign Keys
            constraints = conn.execute("""
                SELECT
                    child.relname AS table_name,
                    child_column.attname AS column_name,
                    con.contype AS constraint_type,
                    parent.relname AS foreign_table_name,
                    parent_column.attname AS foreign_column_name

                FROM pg_constraint con

                JOIN pg_class child
                    ON child.oid = con.conrelid

                JOIN pg_namespace child_ns
                    ON child_ns.oid = child.relnamespace

                JOIN LATERAL unnest(con.conkey)
                    WITH ORDINALITY AS child_key(attnum, position)
                    ON TRUE

                JOIN pg_attribute child_column
                    ON child_column.attrelid = child.oid
                    AND child_column.attnum = child_key.attnum

                LEFT JOIN pg_class parent
                    ON parent.oid = con.confrelid

                LEFT JOIN LATERAL unnest(con.confkey)
                    WITH ORDINALITY AS parent_key(attnum, position)
                    ON parent_key.position = child_key.position

                LEFT JOIN pg_attribute parent_column
                    ON parent_column.attrelid = parent.oid
                    AND parent_column.attnum = parent_key.attnum

                WHERE child_ns.nspname = current_schema()
                AND con.contype IN ('p', 'f')

                ORDER BY
                    child.relname,
                    con.contype,
                    con.conname,
                    child_key.position;
            """).fetchall()

            for row in constraints:

                (
                    table_name,
                    column_name,
                    constraint_type,
                    foreign_table_name,
                    foreign_column_name
                ) = row

                if constraint_type == "p":

                    schema[table_name]["primary_keys"].append(
                        column_name
                    )

                elif constraint_type == "f":

                    schema[table_name]["foreign_keys"].append({
                        "column": column_name,
                        "references_table": foreign_table_name,
                        "references_column": foreign_column_name
                    })

        print("Schema discovery completed successfully!")

        return schema

    except Exception as e:

        print("Schema discovery error:", e)
        raise


# STEP 6: Test schema discovery using practice database
if __name__ == "__main__":

    if not DATABASE_URL:
        raise ValueError(
            "DATABASE_URL is missing from .env!"
        )

    discovered_schema = discover_schema(DATABASE_URL)

    # STEP 7: Save discovered schema
    with open("schema.json", "w") as file:

        json.dump(
            discovered_schema,
            file,
            indent=4
        )

    print("\nSchema saved to schema.json")

    # STEP 8: Display discovered schema
    print("\n--- DISCOVERED DATABASE SCHEMA ---")

    print(
        json.dumps(
            discovered_schema,
            indent=4
        )
    )

    print("\n--- SUMMARY ---")

    print("Total tables:", len(discovered_schema))

    for table_name, details in discovered_schema.items():

        print(
            f"{table_name}: "
            f"{len(details['columns'])} columns, "
            f"{len(details['primary_keys'])} primary key columns, "
            f"{len(details['foreign_keys'])} foreign key columns"
        )
