# NBA Roster Building and Salary Cap Analysis

A sports analytics portfolio project examining the 2016–17 Golden State Warriors’ roster, player production, and salary cap allocation, with comparisons to Houston, San Antonio, and Cleveland.

## Project question

How did Golden State distribute cap spending between its stars and supporting players, and how did its production and results compare with other selected contenders?

## View the report

- [View the three-page report (PDF)](reports/NBA_Roster_Analysis.pdf)
- [Download the interactive Power BI report](reports/NBA_Roster_Analysis.pbix)

The Power BI report includes player production, team comparisons, and Warriors spending shares. Opening the `.pbix` file requires Power BI Desktop.

## Tools used

- **Python and pandas:** data cleaning, name standardization, joins, validation, and analysis
- **Matplotlib:** charts comparing cap allocation and production
- **SQLite and SQL:** querying player value and aggregating team production
- **Power BI, Power Query, and DAX:** interactive reporting and efficiency measures
- **Git and GitHub:** version control and project sharing
- **Visual Studio Code:** development environment

## Data sources

- **Basketball Reference:** 2016–17 regular-season advanced player statistics
- **Spotrac:** historical cap allocations for Golden State, Houston, San Antonio, and Cleveland, plus Warriors player cap records
- **ESPN:** an initial league-wide salary dataset used for exploration

The ESPN dataset contained inconsistent historical team labels and differences between salary figures and cap charges. The Warriors cap analysis and four-team cap comparisons therefore use separately verified Spotrac records.

## Analysis process

1. Cleaned player statistics and removed the league-average summary row.
2. Separated full-season player totals from individual team stints to avoid double counting traded players.
3. Standardized player names and documented unmatched salary records.
4. Matched all 17 Warriors players with playing statistics to cap records.
5. Reconciled Warriors cap records to the full source total of **$100,241,842**, including charges without Warriors playing statistics.
6. Compared player production, cap spending shares, and team efficiency.
7. Added regular-season and playoff outcomes for four selected teams.
8. Built a three-page Power BI report and exported a PDF preview.

## Key findings

### Warriors roster spending

Stephen Curry, Kevin Durant, Draymond Green, and Klay Thompson accounted for **70.48% of total cap allocations** and **58.76% of the roster’s regular-season Win Shares**.

Other players accounted for **27.90% of cap allocations** and **41.24% of Win Shares**. Charges without matching Warriors playing statistics made up the remaining **1.62% of cap allocations**.

Curry recorded **12.6 Win Shares** with a **$12.11 million cap charge**. Lower-cost contributors such as David West and JaVale McGee also provided production relative to their cap charges.

### Four-team comparison

| Team | Cap allocations ($M) | Regular-season wins | Wins per $1M of cap allocations | Playoff record | Playoff result |
|---|---:|---:|---:|---:|---|
| Golden State | 100.24 | 67 | 0.668 | 16–1 | Won NBA Finals |
| Houston | 90.97 | 55 | 0.605 | 6–5 | Lost Western Conference Semifinals |
| San Antonio | 108.37 | 61 | 0.563 | 8–8 | Lost Western Conference Finals |
| Cleveland | 127.57 | 51 | 0.400 | 13–5 | Lost NBA Finals |

Golden State led these four teams in both regular-season Win Shares and actual wins per $1 million of cap allocations.

Houston had the lowest cap allocation total and ranked second on both regular-season efficiency measures.

Cleveland had the highest cap allocation total and the lowest regular-season efficiency ratios in this group, but still reached the NBA Finals. Regular-season efficiency alone does not capture postseason success.

## Metric definitions

- **Win Shares:** an estimate of a player’s contribution to regular-season team wins.
- **Win Shares per cap million:** regular-season Win Shares divided by cap charges expressed in millions of dollars.
- **Wins per cap million:** actual regular-season team wins divided by total cap allocations expressed in millions of dollars.
- **Cap share:** a player or group’s cap charges divided by the team’s full cap allocation total.

Win Shares and actual team wins are different measures and are reported separately.

## Project files

- `main.py`: player data cleaning, salary matching, Warriors cap analysis, and charts
- `sql_analysis.py`: SQLite player-value queries and exported results
- `team_comparison.py`: team production, cap efficiency, outcomes, and comparison chart
- `data/`: source data
- `data/processed/`: cleaned tables and analysis outputs
- `outputs/charts/`: charts generated with Python
- `reports/`: Power BI report and PDF preview

## Limitations

- Player production metrics cover the regular season; postseason analysis uses team results.
- Win Shares is one estimate of contribution and does not fully capture player value, lineup fit, or postseason performance.
- Cap charges differ from base salaries, cash spending, and luxury tax payments.
- Short team stints, prorated contracts, and minimum contracts can affect production-per-dollar comparisons.
- The four-team comparison covers selected contenders in one season. It is not a league-wide efficiency ranking.
- These descriptive comparisons do not establish that spending decisions caused team success.
- The exploratory league-wide salary merge retains 17 players without matched salary records. Those gaps do not affect the separately reconciled Warriors cap analysis.

## Possible extensions

- Expand the comparison to all 30 teams using consistent historical cap records.
- Compare multiple seasons to examine changes in contracts and roster construction.
- Add postseason player statistics and additional measures of production.

## Running the project

Developed with Python 3.15.1 on Windows.

From the project folder, run these commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe sql_analysis.py
.\.venv\Scripts\python.exe team_comparison.py
```

Run `main.py` first because it creates processed tables used by the other scripts.

The Power BI report uses local CSV file paths. To refresh it on another computer, update the source paths through **Transform data → Data source settings → Change Source** in Power BI Desktop.