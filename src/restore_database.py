import sqlite3
import sys
from pathlib import Path

import pandas as pd


# ============================================
# PROJECT PATHS
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "fpl.db"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
DATA_DIR = PROJECT_ROOT / "data" / "processed"


# ============================================
# TABLES TO RESTORE
# ============================================

TABLES = [
    "snapshots",
    "players",
    "teams",
    "gameweeks",
    "fixtures",
    "gw_player_stats",
]


# ============================================
# MAIN
# ============================================

def main():

    # Use a custom database path when supplied.
    if len(sys.argv) > 1:
        db_path = PROJECT_ROOT / sys.argv[1]
    else:
        db_path = DEFAULT_DB_PATH

    print("============================================")
    print("RESTORING DATABASE FROM CSV ARCHIVE")
    print("============================================")

    print(f"Database: {db_path}")
    print()

    # ----------------------------------------
    # Make sure database directory exists
    # ----------------------------------------

    db_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    # ----------------------------------------
    # Create SQLite database
    # ----------------------------------------

    connection = sqlite3.connect(db_path)

    try:

        schema = SCHEMA_PATH.read_text(
            encoding="utf-8"
        )

        connection.executescript(schema)

        print("Database schema created.")
        print()

        # ------------------------------------
        # Restore each table
        # ------------------------------------

        for table in TABLES:

            csv_path = DATA_DIR / f"{table}.csv"

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Required CSV not found: {csv_path}"
                )

            print(f"Restoring {table}...")

            dataframe = pd.read_csv(
                csv_path
            )

            dataframe.to_sql(
                table,
                connection,
                if_exists="append",
                index=False,
            )

            print(
                f"  Restored rows: {len(dataframe)}"
            )

        connection.commit()

        # ------------------------------------
        # Verify row counts
        # ------------------------------------

        print()
        print("============================================")
        print("RESTORE VALIDATION")
        print("============================================")

        cursor = connection.cursor()

        expected_counts = {}

        for table in TABLES:

            csv_path = DATA_DIR / f"{table}.csv"

            dataframe = pd.read_csv(
                csv_path
            )

            expected_counts[table] = len(dataframe)

        for table in TABLES:

            cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            )

            actual_count = cursor.fetchone()[0]

            expected_count = expected_counts[table]

            print(
                f"{table:<20} "
                f"{actual_count:>6} / "
                f"{expected_count:<6}",
                end=" "
            )

            if actual_count == expected_count:
                print("OK")
            else:
                print("ERROR")

                raise RuntimeError(
                    f"Row count mismatch for {table}: "
                    f"expected {expected_count}, "
                    f"got {actual_count}"
                )

        print()
        print("============================================")
        print("DATABASE RESTORE COMPLETE")
        print("============================================")

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


if __name__ == "__main__":
    main()