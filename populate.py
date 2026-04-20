import mysql.connector

# Connect without database
conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="root",
    charset="utf8mb4"
)

cur = conn.cursor()

# Read and execute init.sql
with open('init.sql', 'r', encoding='utf-8') as f:
    sql = f.read()

# Split by semicolon to execute multiple statements
statements = sql.split(';')
for statement in statements:
    statement = statement.strip()
    if statement:
        cur.execute(statement)

conn.commit()
cur.close()
conn.close()

print("Database initialized and populated successfully.")