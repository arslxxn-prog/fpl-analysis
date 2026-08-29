import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "fpl.db"


def main():
    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        print("============================================")
        print("DATABASE VALIDATION")
        print("============================================")

        # ----------------------------------------
        # 1. Latest snapshot
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                snapshot_id,
                snapshot_timestamp
            FROM snapshots
            ORDER BY snapshot_id DESC
            LIMIT 1
            """
        )

        snapshot = cursor.fetchone()

        print("\nLatest snapshot:")
        print(snapshot)

        # ----------------------------------------
        # 2. Top players by points
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                p.web_name,
                p.second_name,
                t.short_name,
                p.now_cost,
                p.total_points,
                p.minutes
            FROM players p
            LEFT JOIN teams t
                ON p.team_id = t.team_id
                AND p.snapshot_id = t.snapshot_id
            WHERE p.snapshot_id = (
                SELECT MAX(snapshot_id)
                FROM snapshots
            )
            ORDER BY p.total_points DESC
            LIMIT 10
            """
        )

        print("\nTop 10 players by total points:")

        for row in cursor.fetchall():
            print(row)

        # ----------------------------------------
        # 3. Team count
        # ----------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM teams
            WHERE snapshot_id = (
                SELECT MAX(snapshot_id)
                FROM snapshots
            )
            """
        )

        team_count = cursor.fetchone()[0]

        print(f"\nTeams in latest snapshot: {team_count}")

        # ----------------------------------------
        # 4. Players with valid team links
        # ----------------------------------------

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM players p
            INNER JOIN teams t
                ON p.team_id = t.team_id
                AND p.snapshot_id = t.snapshot_id
            WHERE p.snapshot_id = (
                SELECT MAX(snapshot_id)
                FROM snapshots
            )
            """
        )

        linked_players = cursor.fetchone()[0]

        cursor.execute(
            """
            SELECT COUNT(*)
            FROM players
            WHERE snapshot_id = (
                SELECT MAX(snapshot_id)
                FROM snapshots
            )
            """
        )

        total_players = cursor.fetchone()[0]

        print(
            f"Players with valid team link: "
            f"{linked_players}/{total_players}"
        )

        # ----------------------------------------
        # 5. Upcoming fixtures
        # ----------------------------------------

        cursor.execute(
            """
            SELECT
                f.gameweek_id,
                home.short_name AS home_team,
                away.short_name AS away_team,
                f.kickoff_time
            FROM fixtures f
            LEFT JOIN teams home
                ON f.team_home_id = home.team_id
                AND f.snapshot_id = home.snapshot_id
            LEFT JOIN teams away
                ON f.team_away_id = away.team_id
                AND f.snapshot_id = away.snapshot_id
            WHERE f.snapshot_id = (
                SELECT MAX(snapshot_id)
                FROM snapshots
            )
            AND f.finished = 0
            ORDER BY f.kickoff_time
            LIMIT 10
            """
        )

        print("\nNext 10 unfinished fixtures:")

        for row in cursor.fetchall():
            print(row)

        print("\n============================================")
        print("VALIDATION COMPLETE")
        print("============================================")

    finally:
        connection.close()


if __name__ == "__main__":
    main()