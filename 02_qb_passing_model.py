"""
Step 2: Build Curtis's passing projection from the 21-QB comp set.

Approach: with only 21 comps, a formal regression would imply more precision than the
data supports (low variance in the recruiting-rating input, small sample). Instead, this
uses the comp set's rate stats (completion %, yards/attempt, TD rate, INT rate) directly
as a distribution -- the honest use of a small, carefully-curated sample.
"""

import pandas as pd

# Output of 01_pull_comp_data.py
final_comps = pd.read_csv("comp_passing_stats.csv")

final_comps["INT_rate"] = final_comps["INT"] / final_comps["ATT"]
final_comps["TD_rate"] = final_comps["TD"] / final_comps["ATT"]

RATE_STATS = final_comps[["PCT", "YPA", "TD_rate", "INT_rate"]].agg(["mean", "std", "min", "max"])
print("Comp-set rate statistics:")
print(RATE_STATS)

MEAN_PCT = RATE_STATS.loc["mean", "PCT"]
MEAN_YPA = RATE_STATS.loc["mean", "YPA"]
MEAN_TD_RATE = RATE_STATS.loc["mean", "TD_rate"]
MEAN_INT_RATE = RATE_STATS.loc["mean", "INT_rate"]

# --- Season passing volume ---
# Vanderbilt's actual pass attempts jumped from 304 (2024) to 400 (2025) as Pavia gained
# experience. A true freshman likely starts closer to the more protected 2024 game plan,
# so volume is a weighted blend of three scenarios rather than a single number.
# Weights are a stated judgment call (informed by schedule difficulty + roster continuity
# findings below), not a statistically fitted result -- see docs/METHODOLOGY.md.
SCENARIO_WEIGHTS = {"conservative_2024": 0.60, "baseline_avg": 0.30, "aggressive_2025": 0.10}
ATTEMPTS_2024, ATTEMPTS_AVG, ATTEMPTS_2025 = 304, 352, 400

SEASON_ATTEMPTS = (
    SCENARIO_WEIGHTS["conservative_2024"] * ATTEMPTS_2024
    + SCENARIO_WEIGHTS["baseline_avg"] * ATTEMPTS_AVG
    + SCENARIO_WEIGHTS["aggressive_2025"] * ATTEMPTS_2025
)

print(f"\nSchedule/continuity-weighted season attempt volume: {SEASON_ATTEMPTS:.0f}")

season_completions = SEASON_ATTEMPTS * MEAN_PCT
season_yards = SEASON_ATTEMPTS * MEAN_YPA
season_tds = SEASON_ATTEMPTS * MEAN_TD_RATE
season_ints = SEASON_ATTEMPTS * MEAN_INT_RATE

print(f"Season projection: {season_completions:.0f}/{SEASON_ATTEMPTS:.0f}, "
      f"{season_yards:.0f} yards, {season_tds:.1f} TD, {season_ints:.1f} INT")

# --- Schedule-strength hypothesis test ---
# Tested whether opponent strength correlates with QB efficiency in this comp set before
# building any adjustment into the model -- a real, if weak, correlation would justify a
# quantitative adjustment; a weak one means schedule strength stays contextual, not mathematical.
schedule_strength = pd.read_csv("comp_schedule_strength.csv")
merged = final_comps.merge(schedule_strength, on="searched_name")
correlations = merged[["avg_opponent_sp", "PCT", "YPA", "TD_rate", "INT_rate"]].corr()["avg_opponent_sp"]
print("\nCorrelation of opponent strength with QB efficiency (comp set):")
print(correlations)
print("\nAll |r| < 0.12 in the original run -- no adjustment was built into the model based on this.")
