"""
Step 3: Team-level win probability model and season simulation.

IMPORTANT LESSON BUILT INTO THIS SCRIPT (see docs/METHODOLOGY.md for the full story):
An earlier version of this model anchored Vanderbilt's strength to their 2025 FINAL rating
and only hand-adjusted for the QB change, while comparing against opponents' 2025 ratings too
-- but that still mixes "Vanderbilt after a hand-built discount" against "opponents at their
actual final 2025 form," which isn't a fair comparison for a *2026* projection. The fix:
every team's rating below comes from the SAME source and SAME publish date -- Bill Connelly's
2026 preseason SP+, published on ESPN March 27, 2026. No hand-built discounts, no mixed years.
"""

import numpy as np
from scipy.stats import norm

# Single source, single vintage: ESPN / Bill Connelly, 2026 preseason SP+, published 3/27/2026.
# Austin Peay (FCS) is a reasoned estimate -- not in the FBS SP+ table.
SP_PLUS_2026 = {
    "Vanderbilt": 10.0,
    "NC State": 4.9,
    "Auburn": 11.2,
    "Georgia": 25.5,
    "Ole Miss": 15.9,
    "Arkansas": 5.0,
    "Kentucky": 3.8,
    "Mississippi State": 3.9,
    "Alabama": 18.2,
    "Florida": 14.9,
    "Tennessee": 16.0,
    "Delaware": -13.0,
    "Austin Peay": -22.0,
}

SCHEDULE = [
    {"week": 1, "opponent": "Austin Peay", "home": True},
    {"week": 2, "opponent": "Delaware", "home": True},
    {"week": 3, "opponent": "NC State", "home": True},
    {"week": 4, "opponent": "Auburn", "home": False},
    {"week": 5, "opponent": "Georgia", "home": False},
    {"week": 6, "opponent": "Ole Miss", "home": True},
    {"week": 7, "opponent": "Arkansas", "home": True},
    {"week": 8, "opponent": "Kentucky", "home": False},
    {"week": 10, "opponent": "Mississippi State", "home": False},
    {"week": 11, "opponent": "Alabama", "home": True},
    {"week": 12, "opponent": "Florida", "home": False},
    {"week": 13, "opponent": "Tennessee", "home": True},
]

HOME_FIELD_PTS = 2.5
# Standard deviation for the normal-distribution margin model. Validated against a real,
# published SP+ example: a 17.3-point projected margin corresponded to an actual 86% win
# probability in a real SP+-based prediction -- solving norm.cdf(17.3/x) = 0.86 gives x ~= 16.0.
SIGMA = 16.0


def compute_win_probabilities(schedule, ratings, vandy_rating, sigma=SIGMA, hfa=HOME_FIELD_PTS):
    games = []
    for g in schedule:
        opp_rating = ratings[g["opponent"]]
        margin = vandy_rating - opp_rating + (hfa if g["home"] else -hfa)
        win_prob = norm.cdf(margin / sigma)
        games.append({**g, "opponent_rating": opp_rating, "margin": margin, "win_prob": win_prob})
    return games


def simulate_season(games, n_sims=10000, seed=42):
    rng = np.random.default_rng(seed)
    win_totals = []
    for _ in range(n_sims):
        wins = sum(rng.random() < g["win_prob"] for g in games)
        win_totals.append(wins)
    return np.array(win_totals)


if __name__ == "__main__":
    games = compute_win_probabilities(SCHEDULE, SP_PLUS_2026, SP_PLUS_2026["Vanderbilt"])
    for g in games:
        print(f"Week {g['week']:>2} vs {g['opponent']:<20} margin {g['margin']:+.1f}  win% {g['win_prob']*100:.1f}")

    wins = simulate_season(games)
    print(f"\nAverage projected wins: {wins.mean():.2f}")
    print(f"Median: {np.median(wins):.0f}")

    # --- External validation ---
    # Checked against ESPN FPI's own published per-game win probabilities for this schedule.
    ESPN_FPI = {
        "Austin Peay": 96.6, "Delaware": 90.0, "NC State": 71.4, "Auburn": 34.8,
        "Georgia": 9.8, "Ole Miss": 31.8, "Arkansas": 70.0, "Kentucky": 55.0,
        "Mississippi State": 62.2, "Alabama": 24.4, "Florida": 29.8, "Tennessee": 37.6,
    }
    diffs = [g["win_prob"] * 100 - ESPN_FPI[g["opponent"]] for g in games]
    print(f"\nMean absolute difference vs. ESPN FPI: {np.mean(np.abs(diffs)):.1f} percentage points")
    print(f"ESPN FPI implied win total: {sum(ESPN_FPI.values())/100:.2f}")
    print("BCF Toys (PFEI) independent model: 6.9 mean wins (see https://bcftoys.com/2026-wtp)")
    print("Sportsbook consensus win total: 5.5 (Over favored)")
