import sqlglot
from sqlglot.optimizer.scope import traverse_scope

queries = [
    """
    WITH customer_data AS (
        SELECT customer_id, city FROM customers
    )
    SELECT city FROM customer_data
    """,
    """
    SELECT * FROM customers
    WHERE customer_id IN (
        SELECT customer_id FROM orders
    )
    """
]

for query in queries:
    print("\n" + "=" * 60)
    print("QUERY:", query)

    parsed = sqlglot.parse_one(query, read="postgres")

    print("\nROOT TYPE:", type(parsed).__name__)

    for i, scope in enumerate(traverse_scope(parsed)):
        print(f"\n--- SCOPE {i} ---")
        print("Expression:", scope.expression.sql())
        print("Sources:")

        for alias, source in scope.sources.items():
            print(
                "Alias:", alias,
                "| Type:", type(source).__name__
            )

            if hasattr(source, "expression") and source.expression is not None:
                print("Source expression:", source.expression.sql())

        print("Columns:")

        for column in scope.columns:
            print(
                "Name:", column.name,
                "| Table:", column.table
            )

        print("External columns:", scope.external_columns)