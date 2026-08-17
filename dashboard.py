import streamlit as st
import pandas as pd
import mysql.connector


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="IPL Analysis Dashboard",
    page_icon="🏏",
    layout="wide"
)


# ==========================================================
# TITLE
# ==========================================================

st.title("🏏 IPL Analysis Dashboard")
st.write("Basic IPL player and team performance analysis")


# ==========================================================
# MYSQL CONNECTION
# ==========================================================

conn = mysql.connector.connect(
    host="localhost",
    port=3306,
    user="root",
    password="root",
    database="ipl_analysis"
)


# ==========================================================
# FUNCTION TO RUN SQL QUERY
# ==========================================================

def run_query(query, params=None):

    cursor = conn.cursor()

    cursor.execute(query, params or ())

    data = cursor.fetchall()

    columns = [column[0] for column in cursor.description]

    cursor.close()

    return pd.DataFrame(data, columns=columns)


# ==========================================================
# GET SEASONS
# ==========================================================

season_query = """
SELECT DISTINCT season
FROM ipl_matches_playing
ORDER BY season;
"""

seasons_df = run_query(season_query)


# ==========================================================
# SIDEBAR
# ==========================================================

st.sidebar.header("Filters")

season_options = ["All"] + seasons_df["season"].astype(str).tolist()

selected_season = st.sidebar.selectbox(
    "Select Season",
    season_options
)


# ==========================================================
# WHERE CONDITION
# ==========================================================

if selected_season == "All":

    where_condition = ""
    params = ()

else:

    where_condition = "WHERE season = %s"
    params = (int(selected_season),)


# ==========================================================
# KPI - TOTAL MATCHES
# ==========================================================

match_query = f"""
SELECT COUNT(DISTINCT match_id) AS total_matches
FROM ipl_matches_playing
{where_condition};
"""

matches_df = run_query(match_query, params)

total_matches = int(matches_df.iloc[0]["total_matches"])


# ==========================================================
# KPI - TOTAL RUNS
# ==========================================================

runs_query = f"""
SELECT SUM(runs) AS total_runs
FROM ipl_matches_playing
{where_condition};
"""

runs_df = run_query(runs_query, params)

total_runs = int(runs_df.iloc[0]["total_runs"] or 0)


# ==========================================================
# KPI - TOTAL WICKETS
# ==========================================================

wickets_query = f"""
SELECT SUM(wickets) AS total_wickets
FROM ipl_matches_playing
{where_condition};
"""

wickets_df = run_query(wickets_query, params)

total_wickets = int(wickets_df.iloc[0]["total_wickets"] or 0)


# ==========================================================
# KPI - TOTAL SIXES
# ==========================================================

sixes_query = f"""
SELECT SUM(sixes) AS total_sixes
FROM ipl_matches_playing
{where_condition};
"""

sixes_df = run_query(sixes_query, params)

total_sixes = int(sixes_df.iloc[0]["total_sixes"] or 0)


# ==========================================================
# DISPLAY KPIs
# ==========================================================

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "🏏 Total Matches",
    total_matches
)

col2.metric(
    "🏃 Total Runs",
    total_runs
)

col3.metric(
    "🎯 Total Wickets",
    total_wickets
)

col4.metric(
    "💥 Total Sixes",
    total_sixes
)


st.divider()


# ==========================================================
# TOP RUN SCORERS
# ==========================================================

runs_query = f"""
SELECT
    players_name,
    SUM(runs) AS total_runs
FROM ipl_matches_playing
{where_condition}
GROUP BY players_name
ORDER BY total_runs DESC
LIMIT 10;
"""

top_runs = run_query(runs_query, params)


# ==========================================================
# TOP WICKET TAKERS
# ==========================================================

wickets_query = f"""
SELECT
    players_name,
    SUM(wickets) AS total_wickets
FROM ipl_matches_playing
{where_condition}
GROUP BY players_name
ORDER BY total_wickets DESC
LIMIT 10;
"""

top_wickets = run_query(wickets_query, params)


# ==========================================================
# TEAM WINS
# ==========================================================

wins_query = f"""
SELECT
    winner,
    COUNT(DISTINCT match_id) AS wins
FROM ipl_matches_playing
{where_condition}
GROUP BY winner
ORDER BY wins DESC;
"""

team_wins = run_query(wins_query, params)


# ==========================================================
# TOP SIX HITTERS
# ==========================================================

sixes_query = f"""
SELECT
    players_name,
    SUM(sixes) AS total_sixes
FROM ipl_matches_playing
{where_condition}
GROUP BY players_name
ORDER BY total_sixes DESC
LIMIT 10;
"""

top_sixes = run_query(sixes_query, params)


# ==========================================================
# DISPLAY TABLES
# ==========================================================

st.subheader("📊 Top Players")

col1, col2 = st.columns(2)

with col1:

    st.write("### Top Run Scorers")

    st.dataframe(
        top_runs,
        use_container_width=True
    )


with col2:

    st.write("### Top Wicket Takers")

    st.dataframe(
        top_wickets,
        use_container_width=True
    )


# ==========================================================
# CHARTS
# ==========================================================

st.subheader("📈 Performance Charts")

col1, col2 = st.columns(2)


with col1:

    st.write("### Top Run Scorers")

    run_chart = top_runs.set_index("players_name")

    st.bar_chart(
        run_chart["total_runs"]
    )


with col2:

    st.write("### Team Wins")

    wins_chart = team_wins.set_index("winner")

    st.bar_chart(
        wins_chart["wins"]
    )


# ==========================================================
# SIXES
# ==========================================================

st.write("### 💥 Top Six Hitters")

six_chart = top_sixes.set_index("players_name")

st.bar_chart(
    six_chart["total_sixes"]
)


# ==========================================================
# FOOTER
# ==========================================================

st.divider()

st.write(
    "IPL Analysis Project | Python | Pandas | MySQL | Streamlit"
)


# ==========================================================
# CLOSE CONNECTION
# ==========================================================

conn.close()