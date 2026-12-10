"""
Step 6: Post-season review -- model predictions vs. what actually happened in 2026.

Reads the predictions exactly as published in the site (the `const games = [...]` block in
vandy_2026_predictor.html), attaches Jared Curtis's actual game log and Vanderbilt's actual
scores, and writes results_comparison.json (per-game + season summary) for the results page.

Actuals sources: Sports-Reference (season totals + game log), ESPN game log, Vanderbilt
athletics, AP/Tennessean reporting on the Georgia scratch. Season totals were cross-checked:
the per-game lines below sum exactly to Sports-Reference's season line (199/325, 2,251 yds,
10 TD, 8 INT; 104 carries, 120 yds, 2 TD).
"""
import json, re, sys

HTML = sys.argv[1] if len(sys.argv) > 1 else "vandy_2026_predictor.html"
games = json.loads(re.search(r"const games = (\[.*?\]);", open(HTML).read(), re.S).group(1))

# score = (Vanderbilt, opponent). comp/att/yds/td/int = passing; rush = yards/TD.
ACTUAL = {
    "Austin Peay":       dict(score=(28, 9),  comp=7,  att=9,  yds=60,  td=0, int=0, rush_yds=22,  rush_td=0, note="Berlowitz started; Curtis entered in relief"),
    "Delaware":          dict(score=(35, 26), comp=14, att=22, yds=210, td=1, int=0, rush_yds=1,   rush_td=2, note="Berlowitz started; Curtis entered in relief"),
    "NC State":          dict(score=(35, 31), comp=20, att=34, yds=277, td=3, int=2, rush_yds=64,  rush_td=0, note="Curtis's first career start"),
    "Auburn":            dict(score=(15, 21), comp=22, att=33, yds=199, td=0, int=1, rush_yds=46,  rush_td=0, note="Curtis injured in this game"),
    "Georgia":           dict(score=(14, 38), played=False, note="Curtis ruled out with an injury; Berlowitz started"),
    "Ole Miss":          dict(score=(17, 52), comp=19, att=32, yds=222, td=1, int=2, rush_yds=-2,  rush_td=0),
    "Arkansas":          dict(score=(21, 31), comp=19, att=31, yds=274, td=1, int=2, rush_yds=13,  rush_td=0),
    "Kentucky":          dict(score=(17, 34), comp=27, att=36, yds=247, td=2, int=1, rush_yds=6,   rush_td=0),
    "Mississippi State": dict(score=(25, 23), comp=17, att=27, yds=168, td=0, int=0, rush_yds=22,  rush_td=0),
    "Alabama":           dict(score=(6, 21),  comp=25, att=40, yds=223, td=0, int=0, rush_yds=-18, rush_td=0),
    "Florida":           dict(score=(27, 34), comp=12, att=25, yds=200, td=2, int=0, rush_yds=5,   rush_td=0),
    "Tennessee":         dict(score=(12, 26), comp=17, att=36, yds=171, td=0, int=0, rush_yds=-39, rush_td=0),
}

for g in games:
    a = ACTUAL[g["opponent"]]
    a["vandy"], a["opp"] = a.pop("score")
    a["win"] = a["vandy"] > a["opp"]
    a.setdefault("played", True)
    g["actual"] = a

played = [g for g in games if g["actual"]["played"]]

def tot(rows, f):
    return sum(f(g) for g in rows)

summary = {
    "games_played": len(played),
    "actual_wins": sum(g["actual"]["win"] for g in games),
    "model_expected_wins": round(sum(g["win_prob"] for g in games), 2),
    "fpi_expected_wins": round(sum(g["espn_fpi"] for g in games) / 100, 2),
    # Brier score: mean squared error of win probabilities (lower = better; 0.25 = coin flip)
    "brier_model": round(sum((g["win_prob"] - g["actual"]["win"]) ** 2 for g in games) / len(games), 3),
    "brier_fpi": round(sum((g["espn_fpi"] / 100 - g["actual"]["win"]) ** 2 for g in games) / len(games), 3),
    "avg_points_for": {"model": round(tot(games, lambda g: g["predicted_score_vandy"]) / 12, 1),
                       "actual": round(tot(games, lambda g: g["actual"]["vandy"]) / 12, 1)},
    "avg_points_against": {"model": round(tot(games, lambda g: g["predicted_score_opp"]) / 12, 1),
                           "actual": round(tot(games, lambda g: g["actual"]["opp"]) / 12, 1)},
    # Curtis: model summed over only the 11 games he actually played, for an apples-to-apples total
    "curtis": {
        "comp":     {"model": tot(played, lambda g: g["curtis_comp"]), "actual": tot(played, lambda g: g["actual"]["comp"])},
        "att":      {"model": tot(played, lambda g: g["curtis_att"]),  "actual": tot(played, lambda g: g["actual"]["att"])},
        "pass_yds": {"model": tot(played, lambda g: g["curtis_yds"]),  "actual": tot(played, lambda g: g["actual"]["yds"])},
        "pass_td":  {"model": round(tot(played, lambda g: g["curtis_td"]), 1), "actual": tot(played, lambda g: g["actual"]["td"])},
        "int":      {"model": round(tot(played, lambda g: g["curtis_int"]), 1), "actual": tot(played, lambda g: g["actual"]["int"])},
        "rush_yds": {"model": tot(played, lambda g: g["curtis_rush_yds"]), "actual": tot(played, lambda g: g["actual"]["rush_yds"])},
        "rush_td":  {"model": round(tot(played, lambda g: g["curtis_rush_td"]), 1), "actual": tot(played, lambda g: g["actual"]["rush_td"])},
    },
    "pass_yds_mean_abs_error_per_game": round(
        sum(abs(g["curtis_yds"] - g["actual"]["yds"]) for g in played) / len(played), 1),
}

json.dump({"summary": summary, "games": games}, open("results_comparison.json", "w"), indent=2)
print(json.dumps(summary, indent=2))
