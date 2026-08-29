import sqlite3
from pathlib import Path

import pandas as pd


# ============================================
# PROJECT PATHS
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_ROOT / "data" / "fpl.db"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"


# ============================================
# TABLES TO EXPORT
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
# VIEWS TO EXPORT
# ============================================

VIEWS = [
    "vw_player_explorer",
]


# ============================================
# MAIN
# ============================================

def main():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(DB_PATH)

    try:

        # ------------------------------------
        # Export tables
        # ------------------------------------

        for table in TABLES:

            print(f"Exporting {table}...")

            dataframe = pd.read_sql_query(
                f"SELECT * FROM {table}",
                connection,
            )

            output_path = OUTPUT_DIR / f"{table}.csv"

            dataframe.to_csv(
                output_path,
                index=False,
                encoding="utf-8",
            )

            print(
                f"  Rows: {len(dataframe)}"
            )

            print(
                f"  Saved: {output_path}"
            )

        # ------------------------------------
        # Export analytical views
        # ------------------------------------

        for view in VIEWS:

            print(f"Exporting {view}...")

            dataframe = pd.read_sql_query(
                f"SELECT * FROM {view}",
                connection,
            )

            output_path = OUTPUT_DIR / f"{view}.csv"

            dataframe.to_csv(
                output_path,
                index=False,
                encoding="utf-8",
            )

            print(
                f"  Rows: {len(dataframe)}"
            )

            print(
                f"  Saved: {output_path}"
            )

        print()
        print("============================================")
        print("CSV EXPORT COMPLETE")
        print("============================================")

    finally:

        connection.close()


if __name__ == "__main__":
    main()