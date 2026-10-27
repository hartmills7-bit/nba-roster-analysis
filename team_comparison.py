from pathlib import Path
import sqlite3
import pandas as pd

project_folder = Path(__file__).resolve().parent
processed_folder = project_folder / "data" / "processed"
database_path = processed_folder / "nba_analysis.db"

team_stints = pd.read_csv(
    processed_folder / "player_team_stints_2017.csv"
)

with sqlite3.connect(database_path) as connection:
    team_stints.to_sql(
        "player_team_stints",
        connection,
        if_exists="replace",
        index=False
    )

    query = """
        SELECT
            Team,
            COUNT(DISTINCT "Player-additional") AS Players_Used,
            ROUND(SUM(WS), 1) AS Total_Win_Shares
        FROM player_team_stints
        GROUP BY Team
        ORDER BY Total_Win_Shares DESC;
    """

    team_summary = pd.read_sql_query(query, connection)

print("2016–17 TEAM PRODUCTION")
print(team_summary.to_string(index=False))
print(f"\nNumber of teams: {len(team_summary)}")

team_summary.to_csv(
    processed_folder / "team_production_2017.csv",
    index=False
)

comparison_teams = ["GSW", "SAS", "HOU", "CLE"]

comparison = team_summary.loc[
    team_summary["Team"].isin(comparison_teams)
].copy()

print("\nSELECTED COMPARISON TEAMS")
print(comparison.to_string(index=False))

comparison.to_csv(
    processed_folder / "selected_team_comparison_2017.csv",
    index=False
)

team_cap = pd.read_csv(
    project_folder / "data" / "team_cap_2017.csv"
)

team_value = comparison.merge(
    team_cap,
    on="Team",
    how="left",
    validate="one_to_one"
)

if team_value["Total_Cap_Allocations"].isna().any():
    raise ValueError("A comparison team is missing cap data.")

team_value["Cap_Millions"] = (
    team_value["Total_Cap_Allocations"] / 1_000_000
)

team_value["WS_Per_Cap_Million"] = (
    team_value["Total_Win_Shares"] / team_value["Cap_Millions"]
)

team_value = team_value.sort_values(
    "WS_Per_Cap_Million", ascending=False
)

print("\nTEAM CAP EFFICIENCY COMPARISON")
print(
    team_value[
        ["Team", "Total_Win_Shares", "Cap_Millions",
         "WS_Per_Cap_Million"]
    ].round(3).to_string(index=False)
)

team_value.to_csv(
    processed_folder / "team_cap_efficiency_2017.csv",
    index=False
)

import matplotlib.pyplot as plt

charts_folder = project_folder / "outputs" / "charts"
charts_folder.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(9, 6))

colors = [
    "#1D428A" if team == "GSW" else "#888888"
    for team in team_value["Team"]
]

bars = ax.bar(
    team_value["Team"],
    team_value["WS_Per_Cap_Million"],
    color=colors
)

ax.bar_label(bars, fmt="%.3f", padding=5)
ax.set_title("2016–17 Selected Teams: Regular-Season Cap Efficiency")
ax.set_ylabel("Win Shares per $1 million of cap allocations")
ax.set_ylim(0, 0.8)
ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig(
    charts_folder / "team_cap_efficiency_2017.png",
    dpi=200
)
plt.close(fig)

print("\nTeam comparison chart saved.")

team_results = pd.read_csv(
    project_folder / "data" / "team_results_2017.csv"
)

team_outcomes = team_value.merge(
    team_results,
    on=["Season", "Team"],
    how="left",
    validate="one_to_one"
)

if team_outcomes["Regular_Season_Wins"].isna().any():
    raise ValueError("A comparison team is missing results.")

team_outcomes["Wins_Per_Cap_Million"] = (
    team_outcomes["Regular_Season_Wins"]
    / team_outcomes["Cap_Millions"]
)

print("\nTEAM SPENDING AND OUTCOMES")
print(
    team_outcomes[
        [
            "Team",
            "Cap_Millions",
            "Regular_Season_Wins",
            "Total_Win_Shares",
            "Wins_Per_Cap_Million",
            "Playoff_Wins",
            "Playoff_Losses",
            "Playoff_Result"
        ]
    ].round(3).to_string(index=False)
)

team_outcomes.to_csv(
    processed_folder / "team_spending_outcomes_2017.csv",
    index=False
)