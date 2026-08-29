-- ============================================
-- FPL ANALYSIS — PHASE 2
-- BASIC SQL EXPLORATION
-- ============================================


-- ============================================
-- 1. PLAYERS BY POSITION
-- ============================================

SELECT
    CASE element_type
        WHEN 1 THEN 'Goalkeeper'
        WHEN 2 THEN 'Defender'
        WHEN 3 THEN 'Midfielder'
        WHEN 4 THEN 'Forward'
        ELSE 'Unknown'
    END AS position,
    COUNT(*) AS player_count
FROM players
WHERE snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
)
GROUP BY element_type
ORDER BY element_type;


-- ============================================
-- 2. MINUTES DISTRIBUTION
-- ============================================

SELECT
    CASE
        WHEN minutes = 0 THEN '0'
        WHEN minutes < 60 THEN '1-59'
        WHEN minutes < 180 THEN '60-179'
        WHEN minutes < 360 THEN '180-359'
        WHEN minutes < 540 THEN '360-539'
        ELSE '540+'
    END AS minutes_band,
    COUNT(*) AS player_count
FROM players
WHERE snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
)
GROUP BY
    CASE
        WHEN minutes = 0 THEN '0'
        WHEN minutes < 60 THEN '1-59'
        WHEN minutes < 180 THEN '60-179'
        WHEN minutes < 360 THEN '180-359'
        WHEN minutes < 540 THEN '360-539'
        ELSE '540+'
    END
ORDER BY
    MIN(minutes);


-- ============================================
-- 3. TOP 20 PLAYERS BY POINTS PER £M
-- ============================================

SELECT
    web_name,
    CASE element_type
        WHEN 1 THEN 'Goalkeeper'
        WHEN 2 THEN 'Defender'
        WHEN 3 THEN 'Midfielder'
        WHEN 4 THEN 'Forward'
    END AS position,
    now_cost / 10.0 AS price_m,
    total_points,
    ROUND(
        total_points / NULLIF(now_cost / 10.0, 0),
        2
    ) AS points_per_million
FROM players
WHERE snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
)
AND now_cost > 0
ORDER BY points_per_million DESC
LIMIT 20;


-- ============================================
-- 4. POINTS BY POSITION
-- ============================================

SELECT
    CASE element_type
        WHEN 1 THEN 'Goalkeeper'
        WHEN 2 THEN 'Defender'
        WHEN 3 THEN 'Midfielder'
        WHEN 4 THEN 'Forward'
    END AS position,

    COUNT(*) AS players,

    ROUND(
        AVG(total_points),
        2
    ) AS avg_points,

    MAX(total_points) AS highest_points,

    ROUND(
        AVG(minutes),
        1
    ) AS avg_minutes

FROM players

WHERE snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
)

GROUP BY element_type
ORDER BY element_type;


-- ============================================
-- 5. MOST-USED PLAYERS
-- ============================================

SELECT
    web_name,
    CASE element_type
        WHEN 1 THEN 'Goalkeeper'
        WHEN 2 THEN 'Defender'
        WHEN 3 THEN 'Midfielder'
        WHEN 4 THEN 'Forward'
    END AS position,

    now_cost / 10.0 AS price_m,

    minutes,
    starts,
    total_points

FROM players

WHERE snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
)

ORDER BY minutes DESC
LIMIT 25;

-- ============================================
-- PLAYER EXPLORER VIEW
-- Latest snapshot only
-- ============================================

DROP VIEW IF EXISTS vw_player_explorer;


CREATE VIEW vw_player_explorer AS

SELECT
    p.player_code,
    p.player_id,

    p.web_name,
    p.first_name,
    p.second_name,

    t.team_code,
    t.short_name AS team,

    CASE p.element_type
        WHEN 1 THEN 'Goalkeeper'
        WHEN 2 THEN 'Defender'
        WHEN 3 THEN 'Midfielder'
        WHEN 4 THEN 'Forward'
        ELSE 'Unknown'
    END AS position,

    p.now_cost / 10.0 AS price_m,

    p.total_points,
    p.event_points,

    p.minutes,
    p.starts,

    p.points_per_game,

    p.selected_by_percent AS ownership_percent,

    ROUND(
        p.total_points /
        NULLIF(p.now_cost / 10.0, 0),
        2
    ) AS points_per_million,

    p.form,

    p.expected_goals,
    p.expected_assists,
    p.expected_goal_involvements,
    p.expected_goals_conceded,

    p.expected_goals_per_90,
    p.expected_assists_per_90,
    p.expected_goal_involvements_per_90,

    p.tackles,
    p.clearances_blocks_interceptions,
    p.recoveries,
    p.defensive_contribution,
    p.defensive_contribution_per_90,

    p.chance_of_playing_next_round,

    p.ep_next,

    p.news,

    p.snapshot_id

FROM players p

LEFT JOIN teams t
    ON p.team_code = t.team_code
    AND p.snapshot_id = t.snapshot_id

WHERE p.snapshot_id = (
    SELECT MAX(snapshot_id)
    FROM snapshots
);

SELECT
    web_name,
    position,
    team,
    price_m,
    total_points,
    minutes,
    ownership_percent,
    points_per_million,
    expected_goal_involvements
FROM vw_player_explorer
ORDER BY total_points DESC
LIMIT 20;