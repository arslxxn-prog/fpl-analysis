-- ============================================
-- GAMEWEEK HISTORY VALIDATION
-- ============================================

-- 1. Total history rows
SELECT
    COUNT(*) AS total_history_rows
FROM gw_player_stats;


-- 2. History rows by gameweek
SELECT
    gameweek_id,
    COUNT(*) AS player_rows
FROM gw_player_stats
GROUP BY gameweek_id
ORDER BY gameweek_id;


-- 3. Sample player history
SELECT
    p.web_name,
    s.gameweek_id,
    s.minutes,
    s.goals_scored,
    s.assists,
    s.clean_sheets,
    s.bps,
    s.defensive_contribution,
    s.total_points
FROM gw_player_stats s
JOIN players p
    ON s.player_code = p.player_code
    AND s.snapshot_id = p.snapshot_id
WHERE p.web_name = 'Raya'
ORDER BY s.gameweek_id;


-- 4. Check for missing player mappings
SELECT
    COUNT(*) AS unmatched_rows
FROM gw_player_stats s
LEFT JOIN players p
    ON s.player_code = p.player_code
    AND s.snapshot_id = p.snapshot_id
WHERE p.player_code IS NULL;


-- 5. Highest scoring performances so far
SELECT
    p.web_name,
    s.gameweek_id,
    s.total_points,
    s.minutes,
    s.goals_scored,
    s.assists
FROM gw_player_stats s
JOIN players p
    ON s.player_code = p.player_code
    AND s.snapshot_id = p.snapshot_id
ORDER BY s.total_points DESC
LIMIT 20;