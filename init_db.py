
"""
IS 211 - Week 12 Assignment
Student Quiz Management System
Database Initialization
"""

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "hw13.db"
SCHEMA = BASE_DIR / "schema.sql"


def initialize_database():
    connection = sqlite3.connect(DATABASE)

    try:
        with SCHEMA.open("r", encoding="utf-8") as file:
            connection.executescript(file.read())

        connection.commit()

        print("Database initialized successfully.")
        print(f"Database location: {DATABASE}")

        for table in ("students", "quizzes", "results"):
            records = connection.execute(
                f"SELECT * FROM {table}"
            ).fetchall()

            print(f"\n{table.upper()}:")
            for record in records:
                print(record)

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
