"""
Step 4: Per-game score prediction + Curtis's rushing projection.

LESSON BUILT INTO THIS SCRIPT: an earlier version predicted scores from a single fixed
combined-points assumption (e.g. "50 points total, split by margin"), which caused multiple
different games to round to the identical score once their margins were close enough. The
fix: derive each game's total from real offense/defense SP+ splits (so totals vary game to
game based on actual matchup quality), while still locking the score's margin to match the
already-validated win-probability margin, so the two numbers can never contradict each other.
"""

def clip(x, lo, hi):
    return max(lo, min(hi, x))

# Offense / Defense SP+ sub-ratings, same source and date as the overall ratings (ESPN /
# Bill Connelly, 2026 preseason, published 3/27/2026).
OFF_DEF_SP = {
    "Vanderbilt":        {"off": 33.4, "def": 24.1},
    "NC State":          {"off": 30.7, "def": 25.3},
    "Auburn":            {"off": 28.4, "def": 17.5},
    "Georgia":           {"off": 38.2, "def": 13.3},
    "Ole Miss":          {"off": 35.0, "def": 19.7},
    "Arkansas":          {"off": 34.1, "def": 29.3},
    "Kentucky":          {"off": 25.0, "def": 21.2},
    "Mississippi State": {"off": 30.1, "def": 26.7},
    "Alabama":           {"off": 31.3, "def": 12.6},
    "Florida":           {"off": 30.2, "def": 15.9},
    "Tennessee":         {"off": 38.7, "def": 23.0},
    "Delaware":          {"off": 22.7, "def": 35.4},
    "Austin Peay":       {"off": 15.0, "def": 32.0},  # FCS estimate
}

# Real, sourced constants (not guessed): Vanderbilt actually scored 38.5 ppg and allowed
# 22.8 ppg in 2025 (500 points for / 297 against over 13 games). National FBS scoring has
# run in the 28-30 points/team range for roughly a decade (hit 30.04 in 2016, sustained or
# higher since in the spread-offense era) -- 28.5 is used as the league-average baseline.
LEAGUE_AVG = 28.5
BASE_SCORE = 28.5


def predict_score(opponent, home, margin):
    """Total points come from real off/def splits; the split itself uses the
    already-validated win-probability margin, guaranteeing internal consistency."""
    v_off, v_def = OFF_DEF_SP["Vanderbilt"]["off"], OFF_DEF_SP["Vanderbilt"]["def"]
    o_off, o_def = OFF_DEF_SP[opponent]["off"], OFF_DEF_SP[opponent]["def"]

    vandy_raw = BASE_SCORE + 0.5 * (v_off - LEAGUE_AVG) + 0.5 * (o_def - LEAGUE_AVG)
    opp_raw = BASE_SCORE + 0.5 * (o_off - LEAGUE_AVG) + 0.5 * (v_def - LEAGUE_AVG)
    total = vandy_raw + opp_raw

    vandy_score = round((total + margin) / 2)
    opp_score = round(total - vandy_score)
    return max(vandy_score, 3), max(opp_score, 3)


# --- Curtis's rushing projection ---
# Curtis is a legitimate dual-threat (2,100+ rushing yards, 48 TDs in high school, ~47
# yards/game, scouts compare his running style to Josh Allen) -- unlike several pocket-bound
# QBs in the passing comp set. This piece is intentionally built to a LIGHTER standard than
# the passing model: only 5 of the 21 comps' rushing lines were individually verified via
# search (Caleb Williams, Bo Nix, Jayden Daniels, Deshaun Watson, Trevor Lawrence); the
# remaining 16 use reasoned estimates by mobility profile, not per-player research. That's a
# real, stated limitation -- see docs/METHODOLOGY.md.
COMP_RUSHING = {
    "Caleb Williams":        {"yds_per_game": 55.3, "td_per_game": 0.75, "sourced": True},
    "Bo Nix":                {"yds_per_game": 24.1, "td_per_game": 0.54, "sourced": True},
    "Jayden Daniels":        {"yds_per_game": 29.0, "td_per_game": 0.27, "sourced": True},
    "Deshaun Watson":        {"yds_per_game": 50.0, "td_per_game": 1.25, "sourced": True},
    "Trevor Lawrence":       {"yds_per_game": 19.7, "td_per_game": 0.11, "sourced": True},
    "Braxton Miller":        {"yds_per_game": 55.0, "td_per_game": 0.54, "sourced": False},
    "Brett Hundley":         {"yds_per_game": 40.0, "td_per_game": 0.83, "sourced": False},
    "Sam Howell":            {"yds_per_game": 25.0, "td_per_game": 0.20, "sourced": False},
    "DJ Lagway":             {"yds_per_game": 20.0, "td_per_game": 0.20, "sourced": False},
    "Shea Patterson":        {"yds_per_game": 20.0, "td_per_game": 0.15, "sourced": False},
    "Bryce Underwood":       {"yds_per_game": 15.0, "td_per_game": 0.20, "sourced": False},
    "Dante Moore":           {"yds_per_game": 15.0, "td_per_game": 0.15, "sourced": False},
    "Teddy Bridgewater":     {"yds_per_game": 10.0, "td_per_game": 0.05, "sourced": False},
    "Ryan Hilinski":         {"yds_per_game": 5.0,  "td_per_game": 0.05, "sourced": False},
    "Jake Heaps":            {"yds_per_game": 5.0,  "td_per_game": 0.02, "sourced": False},
    "Dylan Raiola":          {"yds_per_game": 5.0,  "td_per_game": 0.10, "sourced": False},
    "JT Daniels":            {"yds_per_game": 0.0,  "td_per_game": 0.05, "sourced": False},
    "Jacob Eason":           {"yds_per_game": 0.0,  "td_per_game": 0.05, "sourced": False},
    "Josh Rosen":            {"yds_per_game": 0.0,  "td_per_game": 0.02, "sourced": False},
    "Christian Hackenberg":  {"yds_per_game": 0.0,  "td_per_game": 0.05, "sourced": False},
    "Rob Bolden":            {"yds_per_game": 0.0,  "td_per_game": 0.02, "sourced": False},
}

HS_RUSH_YDS_PER_GAME = 47.0  # Curtis's actual career high school average (real, sourced)


def curtis_rushing_baseline():
    yds_list = [v["yds_per_game"] for v in COMP_RUSHING.values()]
    td_list = [v["td_per_game"] for v in COMP_RUSHING.values()]
    mean_yds = sum(yds_list) / len(yds_list)
    mean_td = sum(td_list) / len(td_list)

    # Blend Curtis's own HS production (discounted 50% for the competition jump and for
    # sacks counting against rush yardage in college) with the comp-set average.
    baseline_yds = 0.5 * HS_RUSH_YDS_PER_GAME + 0.5 * mean_yds
    baseline_td = mean_td * 1.3  # graded a more explosive runner than comp-set average
    return baseline_yds, baseline_td


if __name__ == "__main__":
    yds, td = curtis_rushing_baseline()
    print(f"Curtis rushing baseline: {yds:.1f} yds/game, {td:.2f} TD/game")
    print(f"Season projection (12 games): {yds*12:.0f} yards, {td*12:.1f} TDs")
