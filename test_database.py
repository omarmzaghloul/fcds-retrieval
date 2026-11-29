
import sqlite3
from pathlib import Path

DB_PATH = Path("database/academic.sqlite3")

if not DB_PATH.exists():
    print("Database file does not exist!")
    exit()

connection = sqlite3.connect(DB_PATH)
connection.row_factory = sqlite3.Row

print("Database connected successfully!\n")

# 1. Check tables
tables = connection.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name;
""").fetchall()

print("DATABASE TABLES:")
for table in tables:
    print("-", table["name"])

# 2. Count records
print("\nRECORD COUNTS:")

for table in [
    "PROGRAMS",
    "COURSES",
    "PROGRAM_CURRICULUM",
    "COURSE_PREREQUISITES"
]:
    count = connection.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]

    print(f"{table}: {count}")

# 3. Display programs
print("\nPROGRAMS:")
programs = connection.execute("""
    SELECT program_code, name_en, name_ar
    FROM PROGRAMS
""").fetchall()

for program in programs:
    print(dict(program))

# 4. Display sample courses
print("\nSAMPLE COURSES:")
courses = connection.execute("""
    SELECT course_code, course_name, credit_hours
    FROM COURSES
    LIMIT 10
""").fetchall()

for course in courses:
    print(dict(course))

# 5. Check foreign key errors
connection.execute("PRAGMA foreign_keys = ON")

errors = connection.execute(
    "PRAGMA foreign_key_check"
).fetchall()

print("\nFOREIGN KEY CHECK:")
print("No foreign key errors!" if not errors else [dict(e) for e in errors])

connection.close()
