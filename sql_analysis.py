from pathlib import Path
import sqlite3
import pandas as pd

project_folder = Path(__file__).resolve().parent
processed_folder = project_folder / "data" / "processed"
database_path = processed_folder / "nba_analysis.db"

# Load the cleaned Warriors data.
warriors = pd.read_csv(
    processed_folder / "warriors_cap_value_2017.csv"
)

with sqlite3.connect(database_path) as connection:
    # Store the data as a database table.
    warriors.to_sql(
        "warriors_players",
        connection,
        if_exists="replace",
        index=False
    )

    # Use SQL to select and sort player production.
    query = """
        SELECT
            Player,
            G AS Games,
            WS AS Win_Shares,
            ROUND(Cap_Hit / 1000000.0, 2) AS Cap_Millions,
            ROUND(
                WS / (Cap_Hit / 1000000.0), 2
            ) AS WS_Per_Cap_Million
        FROM warriors_players
        WHERE WS >= 2 AND Cap_Hit > 0
        ORDER BY WS_Per_Cap_Million DESC;
    """

    results = pd.read_sql_query(query, connection)

print("WARRIORS SQL RESULTS")
print(results.to_string(index=False))
print(f"\nDatabase saved to: {database_path}")

results_path = processed_folder / "warriors_sql_value_2017.csv"
results.to_csv(results_path, index=False)

print(f"SQL results saved to: {results_path}")