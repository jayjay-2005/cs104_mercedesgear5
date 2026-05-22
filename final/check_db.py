import sqlite3

conn = sqlite3.connect('employee.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = [row[0] for row in cursor.fetchall()]
print("Tables:", tables)

for table in tables:
    cursor.execute(f"PRAGMA table_info({table});")
    columns = cursor.fetchall()
    print(f"\n{table} columns:", [(col[1], col[2]) for col in columns])
    cursor.execute(f"SELECT COUNT(*) FROM {table};")
    count = cursor.fetchone()[0]
    print(f"{table} rows:", count)
    if count > 0:
        cursor.execute(f"SELECT * FROM {table} LIMIT 1;")
        sample = cursor.fetchone()
        print(f"Sample data:", sample)

conn.close()
