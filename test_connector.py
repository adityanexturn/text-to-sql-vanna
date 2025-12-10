from src.database.connector import get_db_connector

db = get_db_connector()

# Test 1: List tables
print("Tables:", db.get_table_names())

# Test 2: Get schema
print("\nEmployees schema:")
print(db.get_table_schema("employees"))

# Test 3: Get DDL
print("\nDepartments DDL:")
print(db.get_ddl("departments"))

# Test 4: Run a query
print("\nSample query:")
df = db.execute_query("SELECT * FROM employees LIMIT 3")
print(df)
