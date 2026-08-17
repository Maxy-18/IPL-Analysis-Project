import pandas as pd
import mysql.connector
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================================
# STEP 1: Read the CSV file
# ==========================================================
CSV_FILE = "ipl_data.csv"

df = pd.read_csv(CSV_FILE)

print("\n--- RAW DATA ---")
print(df.head())
print("\nRows:", len(df))
print("Columns:", list(df.columns))

# ==========================================================
# STEP 2: Clean the data
# ==========================================================
df["match_date"] = pd.to_datetime(df["match_date"], errors="coerce")

numeric_cols = [
    "season", "runs", "balls", "fours", "sixes",
    "wickets", "overs_bowled", "runs_conceded"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

text_cols = [
    "venue", "team1", "team2", "winner",
    "batting_team", "player_name"
]

for col in text_cols:
    df[col] = df[col].fillna("Unknown").astype(str).str.strip()

df = df.drop_duplicates()

# Avoid invalid negative values in the demo pipeline.
for col in ["runs", "balls", "fours", "sixes", "wickets", "runs_conceded"]:
    df[col] = df[col].clip(lower=0)

print("\n--- CLEAN DATA ---")
print(df.head())
print("Rows after cleaning:", len(df))

# ==========================================================
# STEP 3: Connect Python to MySQL
# ==========================================================
# IMPORTANT:
# Change MYSQL_PASSWORD to your own MySQL password.
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "root"  # Replace with your MySQL password
DATABASE = "ipl_analysis"

conn = mysql.connector.connect(
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    database=DATABASE
)

cursor = conn.cursor()

print("\nMySQL connection successful!")

# ==========================================================
# STEP 4: Empty old data so the script can be safely rerun
# ==========================================================
# cursor.execute("TRUNCATE TABLE ipl_matches_playing")

# ==========================================================
# STEP 5: Insert cleaned CSV data into MySQL
# ==========================================================
insert_sql = """
INSERT INTO ipl_matches_playing
(
    match_id, season, match_date, venue, team_1, team_2,
    winner, Batting_team, players_name, runs, balls,
    fours, sixes, wickets, overs_bowled, runs_conceded
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

data_to_insert = []
for row in df.itertuples(index=False, name=None):
    row = list(row)
    row[2] = row[2].date() if pd.notna(row[2]) else None
    data_to_insert.append(tuple(row))

cursor.executemany(insert_sql, data_to_insert)
conn.commit()

print(f"{cursor.rowcount} rows inserted into MySQL.")

# ==========================================================
# STEP 6: Run SQL analysis from Python
# ==========================================================

# Top run scorers
query_runs = """
SELECT players_name, SUM(runs) AS total_runs
FROM ipl_matches_playing
GROUP BY players_name
ORDER BY total_runs DESC
LIMIT 10;
"""
top_runs = pd.read_sql(query_runs, conn)

print("\n--- TOP RUN SCORERS ---")
print(top_runs)

# Top wicket takers
query_wickets = """
SELECT players_name, SUM(wickets) AS total_wickets
FROM ipl_matches_playing
GROUP BY players_name
ORDER BY total_wickets DESC
LIMIT 10;
"""
top_wickets = pd.read_sql(query_wickets, conn)

print("\n--- TOP WICKET TAKERS ---")
print(top_wickets)

# Team wins
query_wins = """
SELECT winner, COUNT(DISTINCT match_id) AS wins
FROM ipl_matches_playing
GROUP BY winner
ORDER BY wins DESC;
"""
team_wins = pd.read_sql(query_wins, conn)

print("\n--- TEAM WINS ---")
print(team_wins)

# Top six hitters

query_sixes = """
SELECT
    players_name,
    SUM(sixes) AS total_sixes
FROM ipl_matches_playing
GROUP BY players_name
ORDER BY total_sixes DESC
LIMIT 10;
"""

top_sixes = pd.read_sql(query_sixes, conn)

print("\n--- TOP SIX HITTERS ---")
print(top_sixes)


# ==========================================================
# STEP 6.5: Simple Match Winner Prediction
# ==========================================================

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score


# Get one record for each match
match_data = df[
    ["match_id", "team1", "team2", "winner"]
].drop_duplicates()


# Remove rows where winner is unknown
match_data = match_data[
    match_data["winner"] != "Unknown"
]


# Encode team names
team_encoder = LabelEncoder()

all_teams = pd.concat(
    [match_data["team1"], match_data["team2"], match_data["winner"]]
).unique()

team_encoder.fit(all_teams)


match_data["team1_encoded"] = team_encoder.transform(
    match_data["team1"]
)

match_data["team2_encoded"] = team_encoder.transform(
    match_data["team2"]
)

match_data["winner_encoded"] = team_encoder.transform(
    match_data["winner"]
)


# Features
X = match_data[
    ["team1_encoded", "team2_encoded"]
]

# Target
y = match_data["winner_encoded"]


# Make sure enough data exists
if len(match_data) >= 10:

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )


    # Create model
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )


    # Train model
    model.fit(X_train, y_train)


    # Predict test data
    y_pred = model.predict(X_test)


    # Calculate accuracy
    accuracy = accuracy_score(
        y_test,
        y_pred
    )


    print("\n--- MATCH WINNER PREDICTION ---")

    print(
        f"Prediction model accuracy: {accuracy * 100:.2f}%"
    )

else:

    print(
        "\nNot enough match data for prediction model."
    )


# ==========================================================
# STEP 7: Create visualizations
# ==========================================================

# Create ONE figure containing all three graphs

fig, axes = plt.subplots(2, 2, figsize=(16, 10))

# ==========================================================
# GRAPH 1: TOP RUN SCORERS
# ==========================================================

sns.barplot(
    data=top_runs,
    x="total_runs",
    y="players_name",
    ax=axes[0, 0]
)

axes[0, 0].set_title("Top IPL Run Scorers")
axes[0, 0].set_xlabel("Total Runs")
axes[0, 0].set_ylabel("Player")


# ==========================================================
# GRAPH 2: TEAM WINS
# ==========================================================

sns.barplot(
    data=team_wins,
    x="winner",
    y="wins",
    ax=axes[0, 1]
)

axes[0, 1].set_title("Team Wins")
axes[0, 1].set_xlabel("Team")
axes[0, 1].set_ylabel("Wins")


# ==========================================================
# GRAPH 3: TOP SIX HITTERS
# ==========================================================

sns.barplot(
    data=top_sixes,
    x="total_sixes",
    y="players_name",
    ax=axes[1, 0]
)

axes[1, 0].set_title("Top IPL Six Hitters")
axes[1, 0].set_xlabel("Total Sixes")
axes[1, 0].set_ylabel("Player")


# ==========================================================
# EMPTY FOURTH SPACE
# ==========================================================

axes[1, 1].axis("off")


# ==========================================================
# MAIN TITLE
# ==========================================================

fig.suptitle(
    "IPL Analysis Dashboard",
    fontsize=18
)

plt.tight_layout()

# Save all graphs as ONE image

plt.savefig("ipl_analysis_dashboard.png")

# Display all graphs in ONE window

plt.show()

# ==========================================================
# STEP 8: Close MySQL connection
# ==========================================================
cursor.close()
conn.close()

print("\nMySQL connection closed.")
print("Project execution completed successfully.")
