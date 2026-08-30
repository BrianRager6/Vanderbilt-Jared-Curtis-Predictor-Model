# The Curtis Project: Vanderbilt Football 2026 Predictive Model

An end-to-end predictive modeling project projecting true freshman quarterback Jared Curtis's
2026 season at Vanderbilt, and simulating Vanderbilt's full season outcome — built from public
college football data, validated against real external models (ESPN FPI, BCF Toys, sportsbook
lines), and delivered as an interactive week-by-week web app.

**[Live demo](#)** *(host `site/vandy_2026_predictor.html` via GitHub Pages and link it here)*

## What this project does

1. **QB projection model** — builds a 21-player comp set of blue-chip true-freshman-starter
   quarterbacks (2010–2025) and uses their historical efficiency to project Curtis's 2026
   passing and rushing stat lines, weighted for Vanderbilt's specific schedule and roster context.
2. **Season win simulator** — a Monte Carlo simulation (10,000 runs) projecting Vanderbilt's
   2026 win total, using real preseason SP+ ratings and a calibrated win-probability model,
   validated against ESPN FPI, a sportsbook line, and an independent public model (BCF Toys PFEI).
3. **Interactive site** — a week-by-week web app showing the win probability, predicted score,
   and Curtis's full projected stat line (passing + rushing) for every 2026 game.

## Key results

| Metric | This model | ESPN FPI (implied) | BCF Toys (PFEI) | Sportsbook |
|---|---|---|---|---|
| Vanderbilt 2026 win total | 6.5 | 6.1 | 6.9 | 5.5 |

| Curtis 2026 season projection | Value |
|---|---|
| Passing yards | 2,407 |
| Passing TDs | 25.8 |
| Rushing yards | 394 |
| Rushing TDs | 4.2 |

## Data sources

- [CollegeFootballData.com](https://collegefootballdata.com) — recruiting rankings, player/team
  season stats, historical schedules (free API, requires a key)
- [ESPN / Bill Connelly's SP+](https://www.espn.com) — 2026 preseason team ratings (single-source,
  single publish date used for every team to avoid mixing rating vintages — see `docs/METHODOLOGY.md`
  for why that matters)
- [ESPN FPI](https://www.espn.com) — used only as an external validation benchmark, not as a model input
- [BCF Toys](https://bcftoys.com) — independent public PFEI ratings, used as a second validation benchmark
- Sportsbook consensus win total — used as a third validation benchmark

## Repo structure

```
├── data_collection/
│   └── 01_pull_comp_data.py       # Pulls recruiting data + historical QB comp stats from CFBD
├── analysis/
│   ├── 02_qb_passing_model.py     # Builds the passing projection from the 21-QB comp set
│   ├── 03_team_win_simulator.py   # SP+ win probability model + Monte Carlo season simulation
│   ├── 04_score_and_rushing_model.py  # Per-game score prediction + rushing projection
│   └── 05_generate_site_data.py   # Assembles everything into games_data.json for the site
├── site/
│   └── vandy_2026_predictor.html  # The interactive web app (open directly in a browser)
├── docs/
│   └── METHODOLOGY.md             # Full write-up: every modeling decision and why it was made
└── requirements.txt
```

## How to reproduce

1. Get a free API key at [collegefootballdata.com](https://collegefootballdata.com)
2. `pip install -r requirements.txt`
3. Set your key: `export CFBD_API_KEY=your_key_here` (or use a `.env` file — see script comments)
4. Run the scripts in order, 01 → 05
5. Open `site/vandy_2026_predictor.html` in a browser, or push the whole repo and enable
   GitHub Pages to get a live link

## Why this project is structured the way it is

This isn't a polished model that was right on the first try — it's a documented process,
including real mistakes that were caught and fixed along the way:

- An early version of the team-strength model mixed 2025 final ratings for Vanderbilt with a
  hand-built QB discount, while using stale 2025 ratings for opponents — a rating-vintage
  mismatch that inflated the projected win total. Fixed by moving to a single-source,
  single-date rating table for every team.
- Per-game score predictions initially repeated identical scores for different games because a
  fixed combined-point assumption clipped at the same value for multiple games — fixed by
  deriving game-specific totals from real offense/defense splits.
- Curtis's passing yards and TDs were originally computed independently of the predicted score,
  producing results that didn't agree with each other — fixed by deriving his TD total directly
  from Vanderbilt's own predicted score in that game.

Full details on every decision, including the ones that turned out to be judgment calls rather
than statistically-derived facts, are in `docs/METHODOLOGY.md`.

## Disclaimer

This is a portfolio/educational project demonstrating sports analytics and predictive modeling
skills. It is not betting advice.
