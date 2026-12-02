"""Checks that Python can talk to our PostgreSQL database."""
import os

import psycopg2


def load_settings(file_name=".env"):
    """Read the database settings (and password) from the .env file."""
    with open(file_name, encoding="utf-8") as settings_file:
        for line in settings_file:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip()


load_settings()

connection = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
)
cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM patients")
print("Connected! Patients in the database:", cursor.fetchone()[0])

cursor.execute("SELECT full_name FROM patients ORDER BY patient_id LIMIT 3")
for row in cursor.fetchall():
    print(" -", row[0])

print()
cursor.execute("SELECT current_database(), inet_server_port(), version()")
database_name, port, version = cursor.fetchone()
print("Python is using database: [" + database_name + "] on port", port)
print(version)

print()
print("All databases on this server:")
cursor.execute("SELECT datname FROM pg_database ORDER BY datname")
for row in cursor.fetchall():
    print("  [" + row[0] + "]")

connection.close()