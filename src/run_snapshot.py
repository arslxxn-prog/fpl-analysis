import sqlite3
import subprocess
import sys
from pathlib import Path


# ============================================
# PROJECT PATHS
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = PROJECT_ROOT / "data" / "fpl.db"


# ============================================
# RUN SCRIPT
# ============================================

def run_script(script_name: str):
    """Run another Python script and stop if it fails."""

    script_path = PROJECT_ROOT / "src" / script_name

    print()
    print("=" * 50)
    print(f"RUNNING: {script_name}")
    print("=" * 50)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"{script_name} failed with exit code "
            f"{result.returncode}"
        )


# ============================================
# GET LATEST SNAPSHOT
# ============================================

def get_latest_snapshot_id():
    """Return the latest snapshot ID from SQLite."""

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT MAX(snapshot_id)
            FROM snapshots
            """
        )

        result = cursor.fetchone()

        return result[0]

    finally:
        connection.close()


# ============================================
# CHECK HISTORY
# ============================================

def history_exists(snapshot_id: int) -> bool:
    """Check whether player history already exists for a snapshot."""

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM gw_player_stats
            WHERE snapshot_id = ?
            """,
            (snapshot_id,),
        )

        count = cursor.fetchone()[0]

        return count > 0

    finally:
        connection.close()


# ============================================
# MAIN
# ============================================

def main():

    print("============================================")
    print("FPL FULL SNAPSHOT")
    print("============================================")

    # ----------------------------------------
    # Step 1: Create/check snapshot
    # ----------------------------------------

    run_script("fpl_snapshot.py")

    # ----------------------------------------
    # Step 2: Find latest snapshot
    # ----------------------------------------

    snapshot_id = get_latest_snapshot_id()

    if snapshot_id is None:
        raise RuntimeError(
            "No snapshot exists after running fpl_snapshot.py."
        )

    print()
    print(f"Latest snapshot ID: {snapshot_id}")

    # ----------------------------------------
    # Step 3: Load history only if necessary
    # ----------------------------------------

    if history_exists(snapshot_id):

        print(
            f"Player history already exists for "
            f"snapshot {snapshot_id}."
        )

        print("Skipping history download.")

    else:

        print(
            f"No player history found for "
            f"snapshot {snapshot_id}."
        )

        print("Loading player history...")

        run_script("load_player_history.py")

    # ----------------------------------------
    # Complete
    # ----------------------------------------

    print()
    print("============================================")
    print("FULL SNAPSHOT COMPLETE")
    print("============================================")


if __name__ == "__main__":
    main()