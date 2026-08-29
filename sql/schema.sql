-- ============================================
-- FPL ANALYSIS PROJECT
-- Database Schema
-- ============================================

PRAGMA foreign_keys = ON;


-- ============================================
-- SNAPSHOTS
-- One record for every time we pull the API
-- ============================================

CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_timestamp TEXT NOT NULL
);


-- ============================================
-- TEAMS
-- code is used as the persistent cross-season key
-- ============================================

CREATE TABLE IF NOT EXISTS teams (
    snapshot_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    team_code INTEGER NOT NULL,
    name TEXT NOT NULL,
    short_name TEXT,
    strength INTEGER,
    strength_overall_home INTEGER,
    strength_overall_away INTEGER,
    strength_attack_home INTEGER,
    strength_attack_away INTEGER,
    strength_defence_home INTEGER,
    strength_defence_away INTEGER,
    team_division TEXT,
    position INTEGER,
    played INTEGER,
    wins INTEGER,
    draws INTEGER,
    losses INTEGER,
    points INTEGER,
    form TEXT,
    unavailable INTEGER,

    PRIMARY KEY (snapshot_id, team_code),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
);


-- ============================================
-- PLAYERS
-- code is our persistent player identifier
-- id is season-specific
-- ============================================

CREATE TABLE IF NOT EXISTS players (
    snapshot_id INTEGER NOT NULL,
    player_id INTEGER NOT NULL,
    player_code INTEGER NOT NULL,

    first_name TEXT,
    second_name TEXT,
    web_name TEXT,
    known_name TEXT,

    team_id INTEGER,
    team_code INTEGER,
    element_type INTEGER,

    status TEXT,
    can_select INTEGER,
    can_transact INTEGER,
    removed INTEGER,

    birth_date TEXT,
    region INTEGER,

    now_cost INTEGER,
    cost_change_event INTEGER,
    cost_change_event_fall INTEGER,
    cost_change_start INTEGER,
    cost_change_start_fall INTEGER,

    selected_by_percent REAL,
    total_points INTEGER,
    event_points INTEGER,
    points_per_game REAL,
    form REAL,

    minutes INTEGER,
    starts INTEGER,

    goals_scored INTEGER,
    assists INTEGER,
    clean_sheets INTEGER,
    goals_conceded INTEGER,
    own_goals INTEGER,
    penalties_saved INTEGER,
    penalties_missed INTEGER,
    yellow_cards INTEGER,
    red_cards INTEGER,
    saves INTEGER,

    bonus INTEGER,
    bps INTEGER,

    tackles INTEGER,
    clearances_blocks_interceptions INTEGER,
    recoveries INTEGER,
    defensive_contribution INTEGER,

    expected_goals REAL,
    expected_assists REAL,
    expected_goal_involvements REAL,
    expected_goals_conceded REAL,

    expected_goals_per_90 REAL,
    expected_assists_per_90 REAL,
    expected_goal_involvements_per_90 REAL,
    expected_goals_conceded_per_90 REAL,

    clean_sheets_per_90 REAL,
    goals_conceded_per_90 REAL,
    saves_per_90 REAL,
    starts_per_90 REAL,
    defensive_contribution_per_90 REAL,

    chance_of_playing_this_round INTEGER,
    chance_of_playing_next_round INTEGER,

    ep_this REAL,
    ep_next REAL,

    selected_rank INTEGER,
    selected_rank_type INTEGER,
    form_rank INTEGER,
    form_rank_type INTEGER,
    points_per_game_rank INTEGER,
    points_per_game_rank_type INTEGER,

    news TEXT,
    news_added TEXT,

    PRIMARY KEY (snapshot_id, player_code),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
);


-- ============================================
-- GAMEWEEKS
-- ============================================

CREATE TABLE IF NOT EXISTS gameweeks (
    snapshot_id INTEGER NOT NULL,
    gameweek_id INTEGER NOT NULL,

    name TEXT,
    deadline_time TEXT,
    deadline_time_epoch INTEGER,

    finished INTEGER,
    is_current INTEGER,
    is_next INTEGER,
    is_previous INTEGER,

    average_entry_score INTEGER,
    highest_score INTEGER,

    most_selected INTEGER,
    most_transferred_in INTEGER,
    most_captained INTEGER,
    most_vice_captained INTEGER,

    transfers_made INTEGER,
    ranked_count INTEGER,

    PRIMARY KEY (snapshot_id, gameweek_id),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
);


-- ============================================
-- FIXTURES
-- ============================================

CREATE TABLE IF NOT EXISTS fixtures (
    snapshot_id INTEGER NOT NULL,
    fixture_id INTEGER NOT NULL,
    fixture_code INTEGER,

    gameweek_id INTEGER,

    kickoff_time TEXT,

    team_home_id INTEGER NOT NULL,
    team_away_id INTEGER NOT NULL,

    team_home_score INTEGER,
    team_away_score INTEGER,

    team_home_difficulty INTEGER,
    team_away_difficulty INTEGER,

    finished INTEGER,
    finished_provisional INTEGER,
    started INTEGER,

    minutes INTEGER,
    provisional_start_time INTEGER,

    PRIMARY KEY (snapshot_id, fixture_id),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
);


-- ============================================
-- GAMEWEEK PLAYER STATS
--
-- This will eventually store the player's
-- actual performance in each GW.
-- ============================================

CREATE TABLE IF NOT EXISTS gw_player_stats (
    snapshot_id INTEGER NOT NULL,

    gameweek_id INTEGER NOT NULL,
    player_code INTEGER NOT NULL,

    player_id INTEGER,

    minutes INTEGER,
    starts INTEGER,

    goals_scored INTEGER,
    assists INTEGER,
    clean_sheets INTEGER,
    goals_conceded INTEGER,

    own_goals INTEGER,
    penalties_saved INTEGER,
    penalties_missed INTEGER,

    yellow_cards INTEGER,
    red_cards INTEGER,
    saves INTEGER,

    bonus INTEGER,
    bps INTEGER,

    tackles INTEGER,
    clearances_blocks_interceptions INTEGER,
    recoveries INTEGER,
    defensive_contribution INTEGER,

    expected_goals REAL,
    expected_assists REAL,
    expected_goal_involvements REAL,
    expected_goals_conceded REAL,

    total_points INTEGER,

    PRIMARY KEY (snapshot_id, gameweek_id, player_code),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
);


-- ============================================
-- PREDICTIONS
--
-- Created BEFORE the gameweek deadline.
-- Never overwrite historical predictions.
-- ============================================

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id INTEGER PRIMARY KEY AUTOINCREMENT,

    prediction_timestamp TEXT NOT NULL,

    gameweek_id INTEGER NOT NULL,
    player_code INTEGER NOT NULL,

    predicted_points_1gw REAL,
    predicted_points_5gw REAL,

    probability_60_plus REAL,

    model_version TEXT NOT NULL
);


-- ============================================
-- PREDICTION RESULTS
-- Populated after the gameweek finishes
-- ============================================

CREATE TABLE IF NOT EXISTS prediction_results (
    prediction_id INTEGER PRIMARY KEY,
    actual_points INTEGER,
    absolute_error REAL,

    FOREIGN KEY (prediction_id)
        REFERENCES predictions(prediction_id)
);


-- ============================================
-- INDEXES
-- ============================================

CREATE INDEX IF NOT EXISTS idx_players_code
ON players(player_code);

CREATE INDEX IF NOT EXISTS idx_players_team_code
ON players(team_code);

CREATE INDEX IF NOT EXISTS idx_fixtures_gameweek
ON fixtures(gameweek_id);

CREATE INDEX IF NOT EXISTS idx_predictions_gameweek
ON predictions(gameweek_id);

CREATE INDEX IF NOT EXISTS idx_predictions_player
ON predictions(player_code);

CREATE INDEX IF NOT EXISTS idx_gw_stats_player
ON gw_player_stats(player_code);

CREATE INDEX IF NOT EXISTS idx_gw_stats_gameweek
ON gw_player_stats(gameweek_id);