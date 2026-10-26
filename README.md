# NBA Roster Building and Salary Cap Analysis

An analysis of how the 2016–17 Golden State Warriors distributed
salary cap spending and player production, with comparisons to
other NBA teams planned.

## Main question

How did Golden State combine star players and lower-cost supporting
players to build its roster?

## Tools used so far

- Python
- pandas for cleaning, joining, and analyzing data
- Matplotlib for charts
- Visual Studio Code

## Data sources

- Basketball Reference: 2016–17 regular-season advanced player statistics
- Spotrac: 2016–17 Warriors salary cap charges and base salaries
- ESPN: initial league-wide salary dataset used for exploration

The ESPN data contained inconsistent historical team labels and
differences between salary figures and cap charges. Warriors cap
analysis therefore uses the separately verified Spotrac records.

## Work completed

- Cleaned player statistics and removed a league-average summary row.
- Separated full-season player totals from individual team stints.
- Standardized names and documented salary matching gaps.
- Matched all 17 Warriors players to cap records.
- Reconciled cap charges to the source total of $100,241,842.
- Created charts comparing spending and regular-season production.

## Initial findings

- Curry, Durant, Green, and Thompson accounted for 70.48% of total
  cap charges and 58.76% of the roster's Win Shares.
- Other players accounted for 27.90% of cap charges and 41.24%
  of Win Shares.
- Curry recorded 12.6 Win Shares with a $12.11 million cap charge.
- Cap charges without matching Warriors playing statistics
  accounted for the remaining 1.62% of spending.

## Limitations

Win Shares is one estimate of player contribution, not a complete
measure of value. This analysis currently covers the regular season.
It does not establish what caused the team's success.

Cap charges differ from base salaries. Short team stints and
prorated contracts also affect comparisons of production per dollar.

## Next steps

- Add comparison teams using consistent cap data.
- Analyze team results alongside player production.
- Extend the project with SQL and a Power BI dashboard.