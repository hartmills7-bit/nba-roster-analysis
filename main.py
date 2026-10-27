from pathlib import Path
import re
import unicodedata

import pandas as pd


# 1. PROJECT SETTINGS
# Locate data relative to this script, wherever it is run from.
project_folder = Path(__file__).resolve().parent
data_folder = project_folder / "data"
output_folder = data_folder / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

name_aliases = {
    "Jimmy Butler": "Jimmy Butler III",
    "Marcus Morris": "Marcus Morris Sr.",
    "Nenê": "Nene Hilario",
    "Ömer Aşık": "Omer Asik",
    "Reggie Bullock": "Reggie Bullock Jr.",
    "Wade Baldwin": "Wade Baldwin IV",
    "Marcelo Huertas": "Marcelinho Huertas",
    "Johnny O'Bryant": "Johnny O'Bryant III",
}

core_names = [
    "Stephen Curry",
    "Kevin Durant",
    "Draymond Green",
    "Klay Thompson",
]


def name_key(name):
    """Create a matching key while preserving original display names."""
    text = unicodedata.normalize("NFKD", name)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", text.casefold())


# 2. PREPARE PLAYER STATISTICS
players = pd.read_csv(data_folder / "players_2017_advanced.csv")

# Remove the league summary before creating analysis tables.
players = players.loc[
    players["Team"].notna()
    & players["Player"].ne("League Average")
].copy()

combined = players["Team"].isin(["2TM", "3TM"])
traded_ids = players.loc[combined, "Player-additional"]

# Each actual team stint, excluding combined totals.
team_players = players.loc[~combined].copy()

# One full-season row per player.
season_players = players.loc[
    combined | ~players["Player-additional"].isin(traded_ids)
].copy()

if season_players["Player-additional"].duplicated().any():
    raise ValueError("Multiple full-season rows found for a player.")

season_players["name_key"] = (
    season_players["Player"].replace(name_aliases).map(name_key)
)


# 3. PREPARE SALARIES
salary_text = (data_folder / "salaries_2017_raw.txt").read_text(
    encoding="utf-8-sig"
)

pattern = re.compile(
    r"^(\d+)\s+(.+),\s*([A-Z-]+)\s+(.+?)\s+\$([\d,]+)\s*$"
)

records = []

for line in salary_text.splitlines():
    line = line.strip()

    # Skip headings and blank lines.
    if not re.match(r"^\d+\s+", line):
        continue

    match = pattern.fullmatch(line)

    if match is None:
        raise ValueError(f"Could not parse salary row: {line}")

    rank, player, position, team, salary = match.groups()

    records.append({
        "Rank": int(rank),
        "Player": player.strip(),
        "Position": position,
        "Salary_Team": team.strip(),
        "Salary": int(salary.replace(",", "")),
    })

salaries = pd.DataFrame(records)

# Check that all copied ESPN records are present exactly once.
if (
    len(salaries) != 577
    or set(salaries["Rank"]) != set(range(1, 578))
):
    raise ValueError("Expected salary ranks 1–577, each appearing once.")

salaries["name_key"] = salaries["Player"].map(name_key)


# 4. JOIN SALARIES TO FULL-SEASON STATISTICS
player_value = season_players.merge(
    salaries[["name_key", "Salary", "Salary_Team"]],
    on="name_key",
    how="left",
    validate="one_to_one",
)

# Missing salaries remain blank, rather than becoming zero.
missing_salaries = player_value.loc[
    player_value["Salary"].isna(),
    ["Player-additional", "Player", "Team"],
].copy()


# 5. WARRIORS ANALYSIS
# This subset excludes players who changed teams.
# It is not the complete Warriors roster or team payroll.
warriors_value = player_value.loc[
    player_value["Team"] == "GSW"
].copy()

warriors_value["Salary_Millions"] = (
    warriors_value["Salary"] / 1_000_000
)

warriors_value["WS_per_Million"] = (
    warriors_value["WS"]
    / warriors_value["Salary_Millions"].where(
        warriors_value["Salary_Millions"] > 0
    )
)

warriors_value["Group"] = warriors_value["Player"].isin(core_names).map({
    True: "Core four",
    False: "Other players",
})

core_summary = warriors_value.groupby("Group")[["Salary", "WS"]].sum()

core_summary["Salary_Millions"] = core_summary["Salary"] / 1_000_000
core_summary["Salary_Share_Pct"] = (
    core_summary["Salary"] / core_summary["Salary"].sum() * 100
)
core_summary["WS_Share_Pct"] = (
    core_summary["WS"] / core_summary["WS"].sum() * 100
)


# 6. LEAGUE PLAYER COMPARISON
league_value = player_value.loc[player_value["Salary"] > 0].copy()

league_value["Salary_Millions"] = league_value["Salary"] / 1_000_000
league_value["WS_per_Million"] = (
    league_value["WS"] / league_value["Salary_Millions"]
)

# Exploratory cutoff, not an official definition of a star.
high_production = league_value.loc[
    league_value["WS"] >= 10
].sort_values("WS_per_Million", ascending=False)


# 7. SAVE RESULTS
tables = {
    "player_seasons_2017.csv": season_players,
    "player_team_stints_2017.csv": team_players,
    "salaries_2017_clean.csv": salaries,
    "player_value_2017.csv": player_value,
    "missing_salaries_2017.csv": missing_salaries,
    "warriors_player_value_2017.csv": warriors_value,
    "high_production_value_2017.csv": high_production,
}

for filename, table in tables.items():
    table.to_csv(output_folder / filename, index=False)

core_summary.to_csv(output_folder / "warriors_core_summary_2017.csv")


# 8. DISPLAY A SHORT SUMMARY
print("PROJECT SUMMARY")
print("Players:", len(player_value))
print("Actual teams:", team_players["Team"].nunique())
print("Salary records:", len(salaries))
print("Matched salaries:", player_value["Salary"].notna().sum())
print("Missing salaries:", len(missing_salaries))

print("\nWARRIORS CORE SUMMARY — SINGLE-TEAM PLAYERS ONLY")
print(
    core_summary[
        ["Salary_Millions", "WS", "Salary_Share_Pct", "WS_Share_Pct"]
    ].round(2).to_string()
)

print("\nResults saved to data/processed.")

# Inspect salary records without matching season statistics
salary_only = salaries.loc[
    ~salaries["name_key"].isin(season_players["name_key"])
].copy()

salary_only.to_csv(
    output_folder / "salary_only_2017.csv",
    index=False
)

print("\nSALARY-ONLY CHECK")
print("Salary records without matching statistics:", len(salary_only))
print(
    salary_only[["Player", "Salary_Team", "Salary"]]
    .sort_values("Salary", ascending=False)
    .head(15)
    .to_string(index=False)
)

warriors_cap = pd.read_csv(data_folder / "warriors_cap_2017.csv")

print("\nWARRIORS CAP CHECK")
print("Rows:", len(warriors_cap))

cap_totals = warriors_cap.groupby("Category")["Cap_Hit"].sum()

print(cap_totals.to_string())
print(f"Total cap allocation: ${warriors_cap['Cap_Hit'].sum():,.0f}")

warriors_stints = team_players.loc[
    team_players["Team"] == "GSW"
].copy()

warriors_stints["cap_name"] = warriors_stints["Player"].map(name_key)
warriors_cap["cap_name"] = warriors_cap["Player"].map(name_key)

missing_cap = warriors_stints.loc[
    ~warriors_stints["cap_name"].isin(warriors_cap["cap_name"]),
    ["Player", "G", "WS"]
]

print("\nWARRIORS CAP NAME CHECK")
print("Players with Warriors statistics:", len(warriors_stints))
print("Players without a cap match:", len(missing_cap))
print(missing_cap.to_string(index=False))

cap_by_player = warriors_cap.groupby(
    "cap_name", as_index=False
)["Cap_Hit"].sum()

warriors_cap_value = warriors_stints.merge(
    cap_by_player,
    on="cap_name",
    how="left",
    validate="one_to_one"
)

warriors_cap_value["Cap_Millions"] = (
    warriors_cap_value["Cap_Hit"] / 1_000_000
)

warriors_cap_value["WS_per_Cap_Million"] = (
    warriors_cap_value["WS"] / warriors_cap_value["Cap_Millions"]
)

print("\nWARRIORS PRODUCTION AND CAP COST")
print(
    warriors_cap_value[
        ["Player", "G", "WS", "Cap_Millions", "WS_per_Cap_Million"]
    ]
    .sort_values("Cap_Millions", ascending=False)
    .round(2)
    .to_string(index=False)
)

warriors_cap_value.to_csv(
    output_folder / "warriors_cap_value_2017.csv",
    index=False
)

cap_without_stats = warriors_cap.loc[
    ~warriors_cap["cap_name"].isin(warriors_stints["cap_name"])
].copy()

print("\nCAP CHARGES WITHOUT WARRIORS STATISTICS")
print(
    cap_without_stats[["Player", "Category", "Cap_Hit"]]
    .to_string(index=False)
)

matched_cap = warriors_cap_value["Cap_Hit"].sum()
other_cap = cap_without_stats["Cap_Hit"].sum()
total_cap = warriors_cap["Cap_Hit"].sum()

print(f"\nCap attached to players with Warriors stats: ${matched_cap:,.0f}")
print(f"Other cap charges: ${other_cap:,.0f}")
print(f"Reconciles to full cap total: {matched_cap + other_cap == total_cap}")

warriors_cap_value["Group"] = warriors_cap_value["Player"].apply(
    lambda player: "Core four" if player in core_names else "Other players"
)

cap_summary = warriors_cap_value.groupby("Group").agg(
    Cap_Hit=("Cap_Hit", "sum"),
    WS=("WS", "sum")
)

cap_summary.loc["No Warriors statistics", ["Cap_Hit", "WS"]] = [
    other_cap, 0
]

cap_summary["Cap_Share_Pct"] = (
    cap_summary["Cap_Hit"] / total_cap * 100
)

cap_summary["WS_Share_Pct"] = (
    cap_summary["WS"] / cap_summary["WS"].sum() * 100
)

cap_summary["Cap_Millions"] = cap_summary["Cap_Hit"] / 1_000_000

print("\nWARRIORS CAP AND PRODUCTION SHARES")
print(
    cap_summary[
        ["Cap_Millions", "WS", "Cap_Share_Pct", "WS_Share_Pct"]
    ].round(2).to_string()
)

cap_summary.to_csv(
    output_folder / "warriors_cap_summary_2017.csv"
)

import matplotlib.pyplot as plt

charts_folder = project_folder / "outputs" / "charts"
charts_folder.mkdir(parents=True, exist_ok=True)

chart_data = cap_summary[
    ["Cap_Share_Pct", "WS_Share_Pct"]
].rename(columns={
    "Cap_Share_Pct": "Share of cap spending",
    "WS_Share_Pct": "Share of Win Shares"
})

ax = chart_data.plot(
    kind="bar",
    figsize=(10, 6),
    color=["#1D428A", "#FFC72C"],
    rot=0
)

ax.set_title("2016–17 Warriors: Cap Spending and Regular-Season Production")
ax.set_xlabel("")
ax.set_ylabel("Share of team total (%)")
ax.set_ylim(0, 85)

for container in ax.containers:
    ax.bar_label(container, fmt="%.1f%%", padding=3)

ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)

plt.tight_layout()

chart_path = charts_folder / "warriors_cap_and_production.png"
plt.savefig(chart_path, dpi=200)
plt.close()

print(f"\nChart saved to: {chart_path}")

fig, ax = plt.subplots(figsize=(11, 7))

for group, color in [
    ("Core four", "#1D428A"),
    ("Other players", "#FFC72C")
]:
    players = warriors_cap_value.loc[
        warriors_cap_value["Group"] == group
    ]

    ax.scatter(
        players["Cap_Millions"],
        players["WS"],
        color=color,
        edgecolors="#333333",
        s=90,
        label=group
    )

# Label selected players to keep the chart readable.
label_names = core_names + [
    "Andre Iguodala",
    "Zaza Pachulia",
    "JaVale McGee",
    "David West",
    "Matt Barnes"
]

for _, player in warriors_cap_value.iterrows():
    if player["Player"] in label_names:
        ax.annotate(
            player["Player"],
            (player["Cap_Millions"], player["WS"]),
            xytext=(35, -12) if player["Player"] == "Matt Barnes" else (6, 7),
            textcoords="offset points",
            fontsize=9
        )

ax.set_title("2016–17 Warriors: Player Cap Cost and Regular-Season Production")
ax.set_xlabel("Cap charge ($ millions)")
ax.set_ylabel("Win Shares")
ax.set_xlim(0, 31)
ax.set_ylim(-0.5, 14)
ax.legend(frameon=False)
ax.grid(alpha=0.2)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)

fig.tight_layout()

scatter_path = charts_folder / "warriors_player_cap_vs_production.png"
fig.savefig(scatter_path, dpi=200)
plt.close(fig)

print(f"\nPlayer chart saved to: {scatter_path}")

powerbi_players = warriors_cap_value[
    ["Player", "Group", "G", "MP", "WS", "BPM", "Cap_Hit"]
].copy()

powerbi_players = powerbi_players.rename(columns={
    "G": "Games",
    "MP": "Minutes",
    "WS": "Win_Shares",
    "BPM": "Box_Plus_Minus"
})

powerbi_players["Season"] = "2016-17"
powerbi_players["Team"] = "GSW"

powerbi_players.to_csv(
    output_folder / "powerbi_warriors_players_2017.csv",
    index=False
)

print("\nPower BI player table saved.")
print("Player rows:", len(powerbi_players))