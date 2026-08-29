import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import requests


# ============================================
# PROJECT PATHS
# ============================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "fpl.db"


# ============================================
# FPL API ENDPOINTS
# ============================================

BOOTSTRAP_URL = "https://fantasy.premierleague.com/api/bootstrap-static/"
FIXTURES_URL = "https://fantasy.premierleague.com/api/fixtures/"


# ============================================
# API HELPER
# ============================================

def get_json(url: str):
    """Download JSON data from the FPL API."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


# ============================================
# TYPE HELPERS
# ============================================

def to_int(value):
    """Convert a value to int, preserving None."""
    if value is None:
        return None
    return int(value)


def to_float(value):
    """Convert a value to float, preserving None."""
    if value is None:
        return None
    return float(value)


def to_bool_int(value):
    """Convert True/False to SQLite 1/0."""
    if value is None:
        return None
    return int(bool(value))


# ============================================
# MAIN SNAPSHOT
# ============================================

def create_snapshot():

    print("Downloading FPL bootstrap data...")
    bootstrap = get_json(BOOTSTRAP_URL)

    print("Downloading FPL fixtures...")
    fixtures = get_json(FIXTURES_URL)

    players = bootstrap["elements"]
    teams = bootstrap["teams"]
    gameweeks = bootstrap["events"]

    now = datetime.now(timezone.utc)

    snapshot_timestamp = now.isoformat()
    snapshot_date = now.date().isoformat()

    print()
    print("Data received:")
    print(f"Players:   {len(players)}")
    print(f"Teams:     {len(teams)}")
    print(f"Gameweeks: {len(gameweeks)}")
    print(f"Fixtures:  {len(fixtures)}")
    print()

    # ========================================
    # BASIC DATA VALIDATION
    # ========================================

    assert len(players) > 0, "Player data is empty."
    assert len(teams) == 20, "Expected 20 teams."
    assert len(gameweeks) == 38, "Expected 38 gameweeks."
    assert len(fixtures) > 0, "Fixture data is empty."

    # ========================================
    # DATABASE CONNECTION
    # ========================================

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # ====================================
        # PREVENT DUPLICATE DAILY SNAPSHOTS
        # ====================================

        cursor.execute(
            """
            SELECT
                snapshot_id,
                snapshot_timestamp
            FROM snapshots
            WHERE DATE(snapshot_timestamp) = ?
            ORDER BY snapshot_id DESC
            LIMIT 1
            """,
            (snapshot_date,),
        )

        existing_snapshot = cursor.fetchone()

        if existing_snapshot:
           existing_snapshot_id = existing_snapshot[0]

           print(
           f"Snapshot already exists for {snapshot_date}: "
           f"ID {existing_snapshot_id}"
           )
           print("No new snapshot created.")

           return existing_snapshot_id

        # ====================================
        # CREATE SNAPSHOT
        # ====================================

        cursor.execute(
            """
            INSERT INTO snapshots (
                snapshot_timestamp
            )
            VALUES (?)
            """,
            (snapshot_timestamp,),
        )

        snapshot_id = cursor.lastrowid

        print(f"Created snapshot ID: {snapshot_id}")

        # ====================================
        # INSERT TEAMS
        # ====================================

        team_columns = [
            "snapshot_id",
            "team_id",
            "team_code",
            "name",
            "short_name",
            "strength",
            "strength_overall_home",
            "strength_overall_away",
            "strength_attack_home",
            "strength_attack_away",
            "strength_defence_home",
            "strength_defence_away",
            "team_division",
            "position",
            "played",
            "wins",
            "draws",
            "losses",
            "points",
            "form",
            "unavailable",
        ]

        team_placeholders = ", ".join(["?"] * len(team_columns))

        team_sql = f"""
            INSERT INTO teams (
                {", ".join(team_columns)}
            )
            VALUES (
                {team_placeholders}
            )
        """

        for team in teams:

            values = (
                snapshot_id,
                to_int(team["id"]),
                to_int(team["code"]),
                team["name"],
                team["short_name"],
                to_int(team["strength"]),
                to_int(team["strength_overall_home"]),
                to_int(team["strength_overall_away"]),
                to_int(team["strength_attack_home"]),
                to_int(team["strength_attack_away"]),
                to_int(team["strength_defence_home"]),
                to_int(team["strength_defence_away"]),
                team["team_division"],
                to_int(team["position"]),
                to_int(team["played"]),
                to_int(team["win"]),
                to_int(team["draw"]),
                to_int(team["loss"]),
                to_int(team["points"]),
                team["form"],
                to_bool_int(team["unavailable"]),
            )

            assert len(values) == len(team_columns)

            cursor.execute(team_sql, values)

        print(f"Inserted teams: {len(teams)}")

        # ====================================
        # INSERT GAMEWEEKS
        # ====================================

        gameweek_columns = [
            "snapshot_id",
            "gameweek_id",
            "name",
            "deadline_time",
            "deadline_time_epoch",
            "finished",
            "is_current",
            "is_next",
            "is_previous",
            "average_entry_score",
            "highest_score",
            "most_selected",
            "most_transferred_in",
            "most_captained",
            "most_vice_captained",
            "transfers_made",
            "ranked_count",
        ]

        gameweek_placeholders = ", ".join(["?"] * len(gameweek_columns))

        gameweek_sql = f"""
            INSERT INTO gameweeks (
                {", ".join(gameweek_columns)}
            )
            VALUES (
                {gameweek_placeholders}
            )
        """

        for gameweek in gameweeks:

            values = (
                snapshot_id,
                to_int(gameweek["id"]),
                gameweek["name"],
                gameweek["deadline_time"],
                to_int(gameweek["deadline_time_epoch"]),
                to_bool_int(gameweek["finished"]),
                to_bool_int(gameweek["is_current"]),
                to_bool_int(gameweek["is_next"]),
                to_bool_int(gameweek["is_previous"]),
                to_int(gameweek["average_entry_score"]),
                to_int(gameweek["highest_score"]),
                to_int(gameweek["most_selected"]),
                to_int(gameweek["most_transferred_in"]),
                to_int(gameweek["most_captained"]),
                to_int(gameweek["most_vice_captained"]),
                to_int(gameweek["transfers_made"]),
                to_int(gameweek["ranked_count"]),
            )

            assert len(values) == len(gameweek_columns)

            cursor.execute(gameweek_sql, values)

        print(f"Inserted gameweeks: {len(gameweeks)}")

        # ====================================
        # INSERT PLAYERS
        # ====================================

        player_columns = [
            "snapshot_id",
            "player_id",
            "player_code",
            "first_name",
            "second_name",
            "web_name",
            "known_name",
            "team_id",
            "team_code",
            "element_type",
            "status",
            "can_select",
            "can_transact",
            "removed",
            "birth_date",
            "region",
            "now_cost",
            "cost_change_event",
            "cost_change_event_fall",
            "cost_change_start",
            "cost_change_start_fall",
            "selected_by_percent",
            "total_points",
            "event_points",
            "points_per_game",
            "form",
            "minutes",
            "starts",
            "goals_scored",
            "assists",
            "clean_sheets",
            "goals_conceded",
            "own_goals",
            "penalties_saved",
            "penalties_missed",
            "yellow_cards",
            "red_cards",
            "saves",
            "bonus",
            "bps",
            "tackles",
            "clearances_blocks_interceptions",
            "recoveries",
            "defensive_contribution",
            "expected_goals",
            "expected_assists",
            "expected_goal_involvements",
            "expected_goals_conceded",
            "expected_goals_per_90",
            "expected_assists_per_90",
            "expected_goal_involvements_per_90",
            "expected_goals_conceded_per_90",
            "clean_sheets_per_90",
            "goals_conceded_per_90",
            "saves_per_90",
            "starts_per_90",
            "defensive_contribution_per_90",
            "chance_of_playing_this_round",
            "chance_of_playing_next_round",
            "ep_this",
            "ep_next",
            "selected_rank",
            "selected_rank_type",
            "form_rank",
            "form_rank_type",
            "points_per_game_rank",
            "points_per_game_rank_type",
            "news",
            "news_added",
        ]

        player_placeholders = ", ".join(["?"] * len(player_columns))

        player_sql = f"""
            INSERT INTO players (
                {", ".join(player_columns)}
            )
            VALUES (
                {player_placeholders}
            )
        """

        for player in players:

            values = (
                snapshot_id,
                to_int(player["id"]),
                to_int(player["code"]),
                player["first_name"],
                player["second_name"],
                player["web_name"],
                player["known_name"],
                to_int(player["team"]),
                to_int(player["team_code"]),
                to_int(player["element_type"]),
                player["status"],
                to_bool_int(player["can_select"]),
                to_bool_int(player["can_transact"]),
                to_bool_int(player["removed"]),
                player["birth_date"],
                to_int(player["region"]),
                to_int(player["now_cost"]),
                to_int(player["cost_change_event"]),
                to_int(player["cost_change_event_fall"]),
                to_int(player["cost_change_start"]),
                to_int(player["cost_change_start_fall"]),
                to_float(player["selected_by_percent"]),
                to_int(player["total_points"]),
                to_int(player["event_points"]),
                to_float(player["points_per_game"]),
                to_float(player["form"]),
                to_int(player["minutes"]),
                to_int(player["starts"]),
                to_int(player["goals_scored"]),
                to_int(player["assists"]),
                to_int(player["clean_sheets"]),
                to_int(player["goals_conceded"]),
                to_int(player["own_goals"]),
                to_int(player["penalties_saved"]),
                to_int(player["penalties_missed"]),
                to_int(player["yellow_cards"]),
                to_int(player["red_cards"]),
                to_int(player["saves"]),
                to_int(player["bonus"]),
                to_int(player["bps"]),
                to_int(player["tackles"]),
                to_int(player["clearances_blocks_interceptions"]),
                to_int(player["recoveries"]),
                to_int(player["defensive_contribution"]),
                to_float(player["expected_goals"]),
                to_float(player["expected_assists"]),
                to_float(player["expected_goal_involvements"]),
                to_float(player["expected_goals_conceded"]),
                to_float(player["expected_goals_per_90"]),
                to_float(player["expected_assists_per_90"]),
                to_float(player["expected_goal_involvements_per_90"]),
                to_float(player["expected_goals_conceded_per_90"]),
                to_float(player["clean_sheets_per_90"]),
                to_float(player["goals_conceded_per_90"]),
                to_float(player["saves_per_90"]),
                to_float(player["starts_per_90"]),
                to_float(player["defensive_contribution_per_90"]),
                to_int(player["chance_of_playing_this_round"]),
                to_int(player["chance_of_playing_next_round"]),
                to_float(player["ep_this"]),
                to_float(player["ep_next"]),
                to_int(player["selected_rank"]),
                to_int(player["selected_rank_type"]),
                to_int(player["form_rank"]),
                to_int(player["form_rank_type"]),
                to_int(player["points_per_game_rank"]),
                to_int(player["points_per_game_rank_type"]),
                player["news"],
                player["news_added"],
            )

            assert len(values) == len(player_columns), (
                f"Player column/value mismatch: "
                f"{len(player_columns)} columns vs {len(values)} values"
            )

            cursor.execute(player_sql, values)

        print(f"Inserted players: {len(players)}")

        # ====================================
        # INSERT FIXTURES
        # ====================================

        fixture_columns = [
            "snapshot_id",
            "fixture_id",
            "fixture_code",
            "gameweek_id",
            "kickoff_time",
            "team_home_id",
            "team_away_id",
            "team_home_score",
            "team_away_score",
            "team_home_difficulty",
            "team_away_difficulty",
            "finished",
            "finished_provisional",
            "started",
            "minutes",
            "provisional_start_time",
        ]

        fixture_placeholders = ", ".join(["?"] * len(fixture_columns))

        fixture_sql = f"""
            INSERT INTO fixtures (
                {", ".join(fixture_columns)}
            )
            VALUES (
                {fixture_placeholders}
            )
        """

        for fixture in fixtures:

            values = (
                snapshot_id,
                to_int(fixture["id"]),
                to_int(fixture["code"]),
                to_int(fixture["event"]),
                fixture["kickoff_time"],
                to_int(fixture["team_h"]),
                to_int(fixture["team_a"]),
                to_int(fixture["team_h_score"]),
                to_int(fixture["team_a_score"]),
                to_int(fixture["team_h_difficulty"]),
                to_int(fixture["team_a_difficulty"]),
                to_bool_int(fixture["finished"]),
                to_bool_int(fixture["finished_provisional"]),
                to_bool_int(fixture["started"]),
                to_int(fixture["minutes"]),
                to_bool_int(fixture["provisional_start_time"]),
            )

            assert len(values) == len(fixture_columns)

            cursor.execute(fixture_sql, values)

        print(f"Inserted fixtures: {len(fixtures)}")

        # ====================================
        # COMMIT
        # ====================================

        connection.commit()

        print()
        print("============================================")
        print("SNAPSHOT COMPLETE")
        print("============================================")
        print(f"Snapshot ID: {snapshot_id}")
        print(f"Players:     {len(players)}")
        print(f"Teams:       {len(teams)}")
        print(f"Gameweeks:   {len(gameweeks)}")
        print(f"Fixtures:    {len(fixtures)}")
        print(f"Database:    {DB_PATH}")

        return snapshot_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    snapshot_id = create_snapshot()

    if snapshot_id is not None:
        print(f"Snapshot ID returned: {snapshot_id}")