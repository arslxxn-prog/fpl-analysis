import sqlite3
from pathlib import Path


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Database and schema locations
DB_PATH = PROJECT_ROOT / "data" / "fpl.db"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def create_database():
    """Create the SQLite database using schema.sql."""

    # Make sure the data directory exists
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to SQLite
    connection = sqlite3.connect(DB_PATH)

    try:
        # Read the SQL schema
        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        # Execute the entire schema
        connection.executescript(schema)

        # Save changes
        connection.commit()

        print(f"Database created successfully:")
        print(DB_PATH)

    finally:
        connection.close()


if __name__ == "__main__":
    create_database()