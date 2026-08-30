"""
Step 1: Data collection.

Pulls:
  - Blue-chip QB recruiting classes, 2010-2025 (to identify the comp set)
  - Season passing stats for the 21 confirmed "true freshman starter" comps
  - Their freshman-year schedules + opponent SP+ ratings (for a schedule-strength check)

Requires a free API key from https://collegefootballdata.com
Set it as an environment variable: CFBD_API_KEY
"""

import os
import requests
import pandas as pd

API_KEY = os.environ.get("CFBD_API_KEY", "PASTE_YOUR_KEY_HERE")
headers = {"Authorization": f"Bearer {API_KEY}"}
BASE = "https://api.collegefootballdata.com"


def pull_recruiting_classes(start_year=2010, end_year=2025):
    """Pull every recruit for each year, no position filter -- older CFBD data
    splits QBs into 'PRO' and 'DUAL' labels instead of a unified 'QB' label,
    so filtering must happen after the pull, not in the request itself."""
    all_recruits = []
    for year in range(start_year, end_year + 1):
        resp = requests.get(f"{BASE}/recruiting/players", headers=headers, params={"year": year})
        df = pd.DataFrame(resp.json())
        if not df.empty:
            all_recruits.append(df)
    all_df = pd.concat(all_recruits, ignore_index=True)
    qb_df = all_df[all_df["position"].str.contains("QB|PRO|DUAL", na=False)]
    return qb_df


# The final, hand-verified comp set: blue-chip recruits (0.95+ composite rating) who started
# as true freshmen (not redshirt freshmen, not backups who waited a year or more).
# See docs/METHODOLOGY.md for the full reasoning behind Tier 1 vs. Tier 2 vs. excluded players.
COMP_SET = [
    {"name": "Bryce Underwood", "team": "Michigan", "year": 2025},
    {"name": "Dylan Raiola", "team": "Nebraska", "year": 2024},
    {"name": "DJ Lagway", "team": "Florida", "year": 2024},
    {"name": "Dante Moore", "team": "UCLA", "year": 2023},
    {"name": "Caleb Williams", "team": "Oklahoma", "year": 2021},
    {"name": "Bo Nix", "team": "Auburn", "year": 2019},
    {"name": "Jayden Daniels", "team": "Arizona State", "year": 2019},
    {"name": "Sam Howell", "team": "North Carolina", "year": 2019},
    {"name": "Ryan Hilinski", "team": "South Carolina", "year": 2019},
    {"name": "Trevor Lawrence", "team": "Clemson", "year": 2018},
    {"name": "JT Daniels", "team": "USC", "year": 2018},
    {"name": "Jacob Eason", "team": "Georgia", "year": 2016},
    {"name": "Shea Patterson", "team": "Ole Miss", "year": 2016},
    {"name": "Josh Rosen", "team": "UCLA", "year": 2015},
    {"name": "Deshaun Watson", "team": "Clemson", "year": 2014},
    {"name": "Christian Hackenberg", "team": "Penn State", "year": 2013},
    {"name": "Braxton Miller", "team": "Ohio State", "year": 2011},
    {"name": "Teddy Bridgewater", "team": "Louisville", "year": 2011},
    {"name": "Brett Hundley", "team": "UCLA", "year": 2012},  # redshirted 2011, started 2012
    {"name": "Jake Heaps", "team": "BYU", "year": 2010},
    {"name": "Rob Bolden", "team": "Penn State", "year": 2010},
]


def pull_comp_passing_stats(comp_set):
    """Pull season passing stats for each comp. The endpoint returns every passer on the
    team, not just the target player -- filter to the actual starter by attempts, since
    ATT comes back as text in the API response and sorts incorrectly if not cast to numeric."""
    comp_stats = []
    for comp in comp_set:
        resp = requests.get(
            f"{BASE}/stats/player/season",
            headers=headers,
            params={"year": comp["year"], "team": comp["team"], "category": "passing"},
        )
        df = pd.DataFrame(resp.json())
        if not df.empty:
            df["searched_name"] = comp["name"]
            comp_stats.append(df)

    comp_stats_df = pd.concat(comp_stats, ignore_index=True)

    wide = comp_stats_df.pivot_table(
        index=["searched_name", "player", "team", "season"],
        columns="statType", values="stat", aggfunc="first",
    ).reset_index()

    for col in ["ATT", "COMPLETIONS", "INT", "PCT", "TD", "YDS", "YPA"]:
        wide[col] = pd.to_numeric(wide[col], errors="coerce")

    final = (
        wide.sort_values("ATT", ascending=False)
        .groupby(["searched_name", "team", "season"])
        .first()
        .reset_index()
    )
    return final


def pull_comp_schedule_strength(comp_set):
    """Pull each comp's actual freshman-year opponents and those opponents' SP+ ratings,
    to check whether schedule difficulty correlates with QB efficiency in this comp set."""
    schedules = []
    for comp in comp_set:
        resp = requests.get(f"{BASE}/games", headers=headers, params={"year": comp["year"], "team": comp["team"]})
        df = pd.DataFrame(resp.json())
        if not df.empty:
            df["searched_name"] = comp["name"]
            schedules.append(df)
    schedules_df = pd.concat(schedules, ignore_index=True)

    def get_opponent(row, team_name):
        return row["awayTeam"] if row["homeTeam"] == team_name else row["homeTeam"]

    schedules_df["opponent"] = schedules_df.apply(
        lambda row: get_opponent(row, next(c["team"] for c in comp_set if c["name"] == row["searched_name"])),
        axis=1,
    )

    sp_all_years = []
    for yr in range(2010, 2026):
        resp = requests.get(f"{BASE}/ratings/sp", headers=headers, params={"year": yr})
        df = pd.DataFrame(resp.json())
        if not df.empty:
            df["season"] = yr
            sp_all_years.append(df)
    sp_all_years_df = pd.concat(sp_all_years, ignore_index=True)

    merged = schedules_df.merge(
        sp_all_years_df[["team", "season", "rating"]],
        left_on=["opponent", "season"], right_on=["team", "season"], how="left",
    )
    return merged.groupby("searched_name")["rating"].mean().reset_index(name="avg_opponent_sp")


if __name__ == "__main__":
    print("Pulling comp passing stats...")
    passing_stats = pull_comp_passing_stats(COMP_SET)
    passing_stats.to_csv("comp_passing_stats.csv", index=False)
    print(passing_stats)

    print("\nPulling schedule strength...")
    schedule_strength = pull_comp_schedule_strength(COMP_SET)
    schedule_strength.to_csv("comp_schedule_strength.csv", index=False)
    print(schedule_strength)
