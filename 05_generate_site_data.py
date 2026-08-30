"""
Step 5: Assemble everything into games_data.json, the single file the interactive site reads.

This is where all four prior models actually connect:
  - Team win probability (03) sets each game's margin and win%
  - The score model (04) turns that margin into a specific, game-varying predicted score
  - The passing model (02) provides Curtis's season baseline, distributed per game using
    opponent strength, game pace (derived from the predicted score), and a playing-time
    assumption (Curtis plays full games even in blowouts, per project owner's direction)
  - Curtis's TD total is derived directly from Vanderbilt's own predicted score in that game,
    not from a separate rate-based formula -- this guarantees the score and the QB stat line
    are always internally consistent, which was NOT true in an earlier version of this model.
"""

import json
from importlib import import_module
import sys
import os

sys.path.append(os.path.dirname(__file__))
win_sim = import_module("03_team_win_simulator")
score_model = import_module("04_score_and_rushing_model")


def clip(x, lo, hi):
    return max(lo, min(hi, x))


def build_games_data():
    games = win_sim.compute_win_probabilities(
        win_sim.SCHEDULE, win_sim.SP_PLUS_2026, win_sim.SP_PLUS_2026["Vanderbilt"]
    )

    for g in games:
        v_score, o_score = score_model.predict_score(g["opponent"], g["home"], g["margin"])
        g["predicted_score_vandy"] = v_score
        g["predicted_score_opp"] = o_score

    # --- Passing distribution ---
    # Season baseline from 02_qb_passing_model.py (hardcoded here for a self-contained
    # assembly step; run 02 separately to regenerate from scratch if the comp set changes)
    MEAN_PCT, MEAN_YPA, MEAN_TD_RATE, MEAN_INT_RATE = 0.603762, 7.519048, 0.051769, 0.025059
    SEASON_ATTEMPTS = 0.60 * 304 + 0.30 * 352 + 0.10 * 400
    per_game_base = SEASON_ATTEMPTS / 12

    opp_ratings = {g["opponent"]: g["opponent_rating"] for g in games}
    mean_opp_sp = sum(opp_ratings.values()) / len(opp_ratings)
    totals = [g["predicted_score_vandy"] + g["predicted_score_opp"] for g in games]
    avg_total = sum(totals) / len(totals)

    rush_yds_pg, rush_td_pg = score_model.curtis_rushing_baseline()

    for g in games:
        diff = g["opponent_rating"] - mean_opp_sp
        win_prob = g["win_prob"]
        total_pts = g["predicted_score_vandy"] + g["predicted_score_opp"]
        pace_ratio = total_pts / avg_total

        att_mod = clip(1 + 0.008 * diff, 0.80, 1.15)
        clock_factor = 1.0
        if win_prob > 0.5:
            # Mild reduction only -- Curtis plays for development reps even in blowouts,
            # per an explicit project decision (not the data forcing this assumption)
            clock_factor = clip(1 - 0.13 * (win_prob - 0.5), 0.90, 1.0)
        att_mod *= clock_factor
        pace_att_factor = clip(1 + 0.35 * (pace_ratio - 1), 0.85, 1.20)
        att_mod *= pace_att_factor
        attempts = per_game_base * att_mod

        eff_mod = clip(1 - 0.005 * diff, 0.90, 1.08)
        int_mod = clip(1 + 0.008 * diff, 0.80, 1.25)
        pct = clip(MEAN_PCT * eff_mod, 0.45, 0.72)
        pace_ypa_factor = clip(1 + 0.18 * (pace_ratio - 1), 0.88, 1.15)
        ypa = MEAN_YPA * eff_mod * pace_ypa_factor
        int_rate = clip(MEAN_INT_RATE * int_mod, 0.008, 0.05)

        # TD count derived directly from the predicted score, not a separate rate formula --
        # 50% passing share based on Vanderbilt's actual 2024-2025 rush/pass TD split
        est_total_tds = g["predicted_score_vandy"] / 6.8
        passing_tds = est_total_tds * 0.50

        comp = round(attempts * pct)
        att = round(attempts)

        g["curtis_att"] = att
        g["curtis_comp"] = comp
        # Derived from the rounded comp/att so the displayed percentage always matches exactly
        g["curtis_pct"] = round((comp / att) * 100, 1) if att > 0 else 0.0
        g["curtis_yds"] = round(attempts * ypa)
        g["curtis_ypa"] = round(ypa, 1)
        g["curtis_td"] = round(passing_tds, 1)
        g["curtis_int"] = round(attempts * int_rate, 1)

        # --- Rushing distribution ---
        rush_mod = clip(1 + 0.01 * diff, 0.85, 1.15)
        rush_clock = clip(1 - 0.10 * (win_prob - 0.5), 0.90, 1.0) if win_prob > 0.5 else 1.0
        g["curtis_rush_yds"] = round(rush_yds_pg * rush_mod * rush_clock * clip(pace_ratio, 0.85, 1.15))
        g["curtis_rush_td"] = round(rush_td_pg * rush_mod * rush_clock, 2)

        g["margin"] = round(g["margin"], 1)
        g["win_prob"] = round(g["win_prob"], 3)
        g["opponent_rating"] = round(g["opponent_rating"], 1)

    return games


if __name__ == "__main__":
    games = build_games_data()
    with open("games_data.json", "w") as f:
        json.dump(games, f, indent=2)
    print(f"Wrote {len(games)} games to games_data.json")
    for g in games:
        print(g["week"], g["opponent"], f"{g['predicted_score_vandy']}-{g['predicted_score_opp']}",
              f"win% {g['win_prob']*100:.1f}", f"pass {g['curtis_comp']}/{g['curtis_att']} {g['curtis_yds']}yds",
              f"rush {g['curtis_rush_yds']}yds")
