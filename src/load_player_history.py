import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import requests


# ============================================
# PROJECT PATHS
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "fpl.db"


# ============================================
# API
# ============================================

BASE_URL = "https://fantasy.premierleague.com/api/element-summary/"


# ============================================
# HELPERS
# ============================================

def get_json(url: str):
    """Download JSON from the FPL API."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def to_int(value):
    """Convert a value to int while preserving None."""
    if value is None:
        return None
    return int(value)


def to_float(value):
    """Convert a value to float while preserving None."""
    if value is None:
        return None
    return float(value)


# ============================================
# MAIN
# ============================================

def main():

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # ----------------------------------------
        # Get latest snapshot
        # ----------------------------------------

        cursor.execute(
            """
            SELECT MAX(snapshot_id)
            FROM snapshots
            """
        )

        snapshot_id = cursor.fetchone()[0]

        if snapshot_id is None:
            raise RuntimeError("No snapshot exists in the database.")

        print(f"Using snapshot ID: {snapshot_id}")

        # ----------------------------------------
        # Get players from latest snapshot
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                player_id,
                player_code,
                web_name
            FROM players
            WHERE snapshot_id = ?
            ORDER BY player_id
            """,
            (snapshot_id,),
        )

        players = cursor.fetchall()

        print(f"Players to process: {len(players)}")
        print()

        inserted = 0
        skipped = 0

        # ----------------------------------------
        # Process players
        # ----------------------------------------

        for index, (player_id, player_code, web_name) in enumerate(players, start=1):

            print(
                f"[{index}/{len(players)}] "
                f"{web_name} "
                f"(ID {player_id})"
            )

            url = f"{BASE_URL}{player_id}/"

            try:
                data = get_json(url)

            except requests.RequestException as error:
                print(f"  API error: {error}")
                skipped += 1
                continue

            history = data.get("history", [])

            print(f"  History rows: {len(history)}")

            # ------------------------------------
            # Insert each gameweek
            # ------------------------------------

            for row in history:

                gameweek_id = to_int(row["round"])

                cursor.execute(
                    """
                    INSERT OR REPLACE INTO gw_player_stats (
                        snapshot_id,
                        gameweek_id,
                        player_code,
                        player_id,
                        minutes,
                        starts,
                        goals_scored,
                        assists,
                        clean_sheets,
                        goals_conceded,
                        own_goals,
                        penalties_saved,
                        penalties_missed,
                        yellow_cards,
                        red_cards,
                        saves,
                        bonus,
                        bps,
                        tackles,
                        clearances_blocks_interceptions,
                        recoveries,
                        defensive_contribution,
                        expected_goals,
                        expected_assists,
                        expected_goal_involvements,
                        expected_goals_conceded,
                        total_points
                    )
                    VALUES (
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?, ?
                    )
                    """,
                    (
                        snapshot_id,
                        gameweek_id,
                        player_code,
                        player_id,
                        to_int(row["minutes"]),
                        to_int(row["starts"]),
                        to_int(row["goals_scored"]),
                        to_int(row["assists"]),
                        to_int(row["clean_sheets"]),
                        to_int(row["goals_conceded"]),
                        to_int(row["own_goals"]),
                        to_int(row["penalties_saved"]),
                        to_int(row["penalties_missed"]),
                        to_int(row["yellow_cards"]),
                        to_int(row["red_cards"]),
                        to_int(row["saves"]),
                        to_int(row["bonus"]),
                        to_int(row["bps"]),
                        to_int(row["tackles"]),
                        to_int(row["clearances_blocks_interceptions"]),
                        to_int(row["recoveries"]),
                        to_int(row["defensive_contribution"]),
                        to_float(row["expected_goals"]),
                        to_float(row["expected_assists"]),
                        to_float(row["expected_goal_involvements"]),
                        to_float(row["expected_goals_conceded"]),
                        to_int(row["total_points"]),
                    ),
                )

                inserted += 1

            # ------------------------------------
            # Small delay
            # ------------------------------------

            time.sleep(0.15)

        connection.commit()

        print()
        print("============================================")
        print("PLAYER HISTORY LOAD COMPLETE")
        print("============================================")
        print(f"Players processed: {len(players)}")
        print(f"Players skipped:   {skipped}")
        print(f"History rows:      {inserted}")
        print(f"Snapshot ID:       {snapshot_id}")

    finally:
        connection.close()


if __name__ == "__main__":
    main()