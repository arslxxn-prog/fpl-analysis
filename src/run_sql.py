import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_ROOT / "data" / "fpl.db"
SQL_PATH = PROJECT_ROOT / "sql" / "exploration.sql"


def main():

    connection = sqlite3.connect(DB_PATH)

    try:

        sql = SQL_PATH.read_text(
            encoding="utf-8"
        )

        cursor = connection.cursor()

        statements = [
            statement.strip()
            for statement in sql.split(";")
            if statement.strip()
        ]

        for statement in statements:

            print()
            print("=" * 60)
            print(statement)
            print("=" * 60)

            cursor.execute(statement)

            # SELECT statements return rows.
            if cursor.description:

                rows = cursor.fetchall()

                for row in rows:
                    print(row)

        # Persist CREATE VIEW / DROP VIEW / other changes.
        connection.commit()

        print()
        print("SQL execution complete.")

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


if __name__ == "__main__":
    main()