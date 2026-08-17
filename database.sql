-- IPL ANALYSIS PROJECT
-- Run this file in MySQL Workbench first.

CREATE DATABASE IF NOT EXISTS ipl_analysis;
USE ipl_analysis;

DROP TABLE IF EXISTS ipl_player_match;

CREATE TABLE ipl_player_match (
    id INT AUTO_INCREMENT PRIMARY KEY,
    match_id INT NOT NULL,
    season INT NOT NULL,
    match_date DATE,
    venue VARCHAR(100),
    team1 VARCHAR(50),
    team2 VARCHAR(50),
    winner VARCHAR(50),
    batting_team VARCHAR(50),
    player_name VARCHAR(100),
    runs INT DEFAULT 0,
    balls INT DEFAULT 0,
    fours INT DEFAULT 0,
    sixes INT DEFAULT 0,
    wickets INT DEFAULT 0,
    overs_bowled DECIMAL(4,1) DEFAULT 0,
    runs_conceded INT DEFAULT 0
);

-- After running the Python program, use these analysis queries.

-- 1. Check total records
SELECT COUNT(*) AS total_records
FROM ipl_player_match;

-- 2. Top 10 run scorers
SELECT player_name, SUM(runs) AS total_runs
FROM ipl_player_match
GROUP BY player_name
ORDER BY total_runs DESC
LIMIT 10;

-- 3. Top wicket takers
SELECT player_name, SUM(wickets) AS total_wickets
FROM ipl_player_match
GROUP BY player_name
ORDER BY total_wickets DESC
LIMIT 10;

-- 4. Team wins
SELECT winner, COUNT(DISTINCT match_id) AS wins
FROM ipl_player_match
GROUP BY winner
ORDER BY wins DESC;

-- 5. Season-wise matches
SELECT season, COUNT(DISTINCT match_id) AS matches
FROM ipl_player_match
GROUP BY season
ORDER BY season;

-- 6. Venue-wise matches
SELECT venue, COUNT(DISTINCT match_id) AS matches
FROM ipl_player_match
GROUP BY venue
ORDER BY matches DESC;

-- 7. Player strike rate
SELECT
    player_name,
    SUM(runs) AS total_runs,
    SUM(balls) AS total_balls,
    ROUND(SUM(runs) * 100.0 / NULLIF(SUM(balls), 0), 2) AS strike_rate
FROM ipl_player_match
GROUP BY player_name
ORDER BY strike_rate DESC;

-- 8. Team batting performance
SELECT
    batting_team,
    SUM(runs) AS total_runs,
    SUM(sixes) AS total_sixes,
    SUM(fours) AS total_fours
FROM ipl_player_match
GROUP BY batting_team
ORDER BY total_runs DESC;
