import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "fpl.db"


def main():
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                s.snapshot_id,
                s.snapshot_timestamp,

                (
                    SELECT COUNT(*)
                    FROM players p
                    WHERE p.snapshot_id = s.snapshot_id
                ) AS players,

                (
                    SELECT COUNT(*)
                    FROM teams t
                    WHERE t.snapshot_id = s.snapshot_id
                ) AS teams,

                (
                    SELECT COUNT(*)
                    FROM gameweeks g
                    WHERE g.snapshot_id = s.snapshot_id
                ) AS gameweeks,

                (
                    SELECT COUNT(*)
                    FROM fixtures f
                    WHERE f.snapshot_id = s.snapshot_id
                ) AS fixtures,

                (
                    SELECT COUNT(*)
                    FROM gw_player_stats h
                    WHERE h.snapshot_id = s.snapshot_id
                ) AS player_history

            FROM snapshots s
            ORDER BY s.snapshot_id;
            """
        )

        rows = cursor.fetchall()

        print("============================================")
        print("SNAPSHOT HISTORY")
        print("============================================")

        for row in rows:
            (
                snapshot_id,
                timestamp,
                players,
                teams,
                gameweeks,
                fixtures,
                player_history,
            ) = row

            print()
            print(f"Snapshot ID:      {snapshot_id}")
            print(f"Timestamp:        {timestamp}")
            print(f"Players:          {players}")
            print(f"Teams:            {teams}")
            print(f"Gameweeks:        {gameweeks}")
            print(f"Fixtures:         {fixtures}")
            print(f"Player history:   {player_history}")

        print()
        print("============================================")
        print(f"Total snapshots: {len(rows)}")
        print("============================================")

    finally:
        connection.close()


if __name__ == "__main__":
    main()