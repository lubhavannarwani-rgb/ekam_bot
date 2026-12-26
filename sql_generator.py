
import os
import json
import sqlglot
import psycopg

from sqlglot import exp
from openai import OpenAI
from dotenv import load_dotenv


# STEP 1: Load environment variables
load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")
DATABASE_URL = os.getenv("DATABASE_URL")

if not all([LLM_API_KEY, LLM_BASE_URL, LLM_MODEL]):
    raise ValueError("Missing LLM environment variables!")


# STEP 2: Initialize Gemini client
client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_BASE_URL
)

print("Gemini client initialized successfully!")


# STEP 3: Load database schema
with open("schema.json", "r") as file:
    schema = json.load(file)

schema_text = json.dumps(schema, indent=2)


# STEP 4: Generate SQL using Gemini
def generate_sql(user_question):

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {
                "role": "system",
                "content": f"""
You are a PostgreSQL SQL expert.

Database schema:
{schema_text}

Generate exactly one valid PostgreSQL SELECT query.
Use only tables and columns present in the schema.
Use correct JOIN conditions based on foreign keys.
Do not generate INSERT, UPDATE, DELETE, DROP,
ALTER, CREATE or other modification queries.
Do not explain the query.
Do not use Markdown code fences.
"""
            },
            {
                "role": "user",
                "content": user_question
            }
        ],
        max_tokens=300
    )

    return response.choices[0].message.content.strip()


# STEP 5: Validate SQL query
def validate_sql(query):

    try:
        parsed_queries = sqlglot.parse(
            query,
            read="postgres"
        )

        if len(parsed_queries) != 1 or parsed_queries[0] is None:
            return False

        parsed_query = parsed_queries[0]

        if not isinstance(parsed_query, exp.Select):
            print("Only SELECT queries are allowed!")
            return False

        schema_tables = {
            name.lower(): info
            for name, info in schema.items()
        }

        tables = list(parsed_query.find_all(exp.Table))

        if not tables:
            print("Query must reference a database table!")
            return False

        alias_map = {}

        for table in tables:

            table_name = table.name.lower()

            if table.db or table.catalog:
                print("Schema-qualified tables are not allowed!")
                return False

            if table_name not in schema_tables:
                print(f"Unknown table found: {table.name}")
                return False

            alias = table.alias_or_name.lower()
            alias_map[alias] = table_name

        for column in parsed_query.find_all(exp.Column):

            column_name = column.name.lower()
            qualifier = column.table.lower() if column.table else None

            if column_name == "*":
                if qualifier and qualifier not in alias_map:
                    print(f"Unknown table alias: {qualifier}")
                    return False
                continue

            if qualifier:

                if qualifier not in alias_map:
                    print(f"Unknown table alias: {qualifier}")
                    return False

                actual_table = alias_map[qualifier]

                available_columns = {
                    name.lower()
                    for name in schema_tables[actual_table]["columns"]
                }

                if column_name not in available_columns:
                    print(f"Unknown column: {qualifier}.{column.name}")
                    return False

            else:

                matching_tables = []

                for table_name in set(alias_map.values()):

                    available_columns = {
                        name.lower()
                        for name in schema_tables[table_name]["columns"]
                    }

                    if column_name in available_columns:
                        matching_tables.append(table_name)

                if len(matching_tables) == 0:
                    print(f"Unknown column: {column.name}")
                    return False

                if len(matching_tables) > 1:
                    print(f"Ambiguous column: {column.name}")
                    return False

        return True

    except Exception as e:
        print("SQL validation error:", e)
        return False


# STEP 6: Execute SQL using a dynamic database URL
def execute_sql(query, db_url):

    if not db_url:
        print("Database URL is missing!")
        return None

    if not validate_sql(query):
        print("Query rejected. Execution cancelled.")
        return None

    try:
        parsed_query = sqlglot.parse_one(
            query,
            read="postgres"
        )

        safe_query = parsed_query.limit(100).sql(
            dialect="postgres"
        )

        # Connect to the database supplied to this function
        with psycopg.connect(db_url) as conn:

            conn.execute("SET TRANSACTION READ ONLY")

            conn.execute(
                "SET LOCAL statement_timeout = '5000ms'"
            )

            cursor = conn.execute(safe_query)

            column_names = [
                column.name
                for column in cursor.description
            ]

            rows = cursor.fetchmany(100)

            results = [
                dict(zip(column_names, row))
                for row in rows
            ]

            return results

    except Exception as e:
        print("Database execution error:", e)
        return None


# STEP 7: Test with our practice database
user_question = "Show the total number of customers."

print("\n--- USER QUESTION ---")
print(user_question)


# STEP 8: Generate SQL
generated_sql = generate_sql(user_question)

print("\n--- GENERATED SQL ---")
print(generated_sql)


# STEP 9: Execute using the practice database URL
print("\n--- DATABASE EXECUTION ---")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is missing from .env for local testing!")

results = execute_sql(
    generated_sql,
    DATABASE_URL
)

if results is not None:

    print("\n--- DATABASE RESULTS ---")

    for row in results:
        print(row)

else:
    print("Could not retrieve database results.")
