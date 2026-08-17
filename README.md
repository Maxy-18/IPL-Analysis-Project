# IPL Analysis - End-to-End Python + MySQL Project

## Project flow

CSV file -> Python/Pandas -> Data Cleaning -> MySQL -> SQL Analysis -> Python/Pandas -> Charts

## Files

1. `ipl_data.csv` - demo IPL player/match data.
2. `database.sql` - creates the MySQL database/table and contains analysis queries.
3. `ipl_analysis.py` - reads CSV, cleans it, connects to MySQL, inserts data, runs analysis and creates charts.
4. `requirements.txt` - Python packages.

## Step 1: Install software

Install:
- Python
- MySQL Server
- MySQL Workbench
- VS Code or PyCharm

## Step 2: Create the MySQL database

Open MySQL Workbench.

Open `database.sql`.

Run the first part:

```sql
CREATE DATABASE IF NOT EXISTS ipl_analysis;
USE ipl_analysis;
...
```

The table `ipl_player_match` will be created.

## Step 3: Create Python environment

Open terminal inside this project folder:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## Step 4: Add MySQL password

Open `ipl_analysis.py`.

Find:

```python
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD"
```

Replace it with your MySQL root password.

Example:

```python
MYSQL_PASSWORD = "MyPassword123"
```

Do not upload your real password to GitHub.

## Step 5: Run the project

```bash
python ipl_analysis.py
```

The program will:

1. Read `ipl_data.csv`
2. Display raw data
3. Clean missing/duplicate/inconsistent values
4. Connect to MySQL
5. Clear old demo rows
6. Insert cleaned data into MySQL
7. Run SQL analysis
8. Print top run scorers, wicket takers and team wins
9. Create `top_run_scorers.png`
10. Create `team_wins.png`
11. Close the MySQL connection

## Step 6: Verify data in MySQL

Run:

```sql
USE ipl_analysis;

SELECT COUNT(*) FROM ipl_player_match;

SELECT * FROM ipl_player_match LIMIT 10;
```

Then run the analysis queries from `database.sql`.

## Important

The included CSV is a small DEMO dataset created only so the project can run from scratch.

For a real resume project, replace it with a proper IPL dataset containing real historical match/player data, then adjust the table columns and cleaning logic if the dataset has different column names.
