# The Curtis Project: Vanderbilt Football 2026 Predictive Model

A predictive model for true freshman quarterback Jared Curtis's 2026 season at Vanderbilt and
Vanderbilt's win total, built from scratch with public data before the season, then checked
against what actually happened.

**Curtis finished the year as the 2026 SEC Freshman of the Year**, voted by the league's head
coaches. His 2,251 passing yards led all FBS true freshmen. The model projected 2,195 over the
11 games he played.

**[Live demo](#)** *(host `site/vandy_2026_model_vs_actual.html` with GitHub Pages and link it here)*

## What this project does

1. **QB projection model.** Builds a 21-player comp set of blue-chip true-freshman-starter
   quarterbacks (2010-2025) and uses their historical efficiency to project Curtis's passing and
   rushing stat lines.
2. **Season win simulator.** A Monte Carlo simulation (10,000 runs) of Vanderbilt's win total, using
   preseason SP+ ratings, validated against ESPN FPI, a sportsbook line, and an independent
   public model (BCF Toys PFEI).
3. **Interactive site.** A week-by-week web app. Each game shows the model's score and
   win probability next to the actual result, and Curtis's projected stat line next to his
   real one.
4. **Post-season review.** `analysis/06_compare_model_to_actual.py` attaches Curtis's real game log
   to the predictions and measures the misses.

## Results: model vs. what actually happened

Vanderbilt finished 4-8 (1-8 in the SEC). Curtis did not start until Week 3 and missed the Georgia
game with an injury, so the Curtis rows cover the 11 games he played.

| | Model | Actual |
|---|---|---|
| Vanderbilt wins | 6.5 | 4 |
| Vanderbilt points per game | 29.1 | 21.0 |
| Curtis pass attempts | 293 | 325 |
| Curtis completion % | 60.1% | 61.2% |
| Curtis passing yards | 2,195 | 2,251 |
| Curtis passing TDs | 24.5 | 10 |
| Curtis interceptions | 7.5 | 8 |
| Curtis rushing yards | 357 | 120 |
| Curtis rushing TDs | 3.8 | 2 |

**Win probabilities:** Brier score of 0.154 for this model vs. 0.129 for ESPN FPI (0.250 is a coin
flip). The model beat a coin flip, but FPI was better calibrated. The two external benchmarks
also overshot the season: FPI implied 6.1 wins and the sportsbook line was 5.5.

### What held up

Curtis's volume and efficiency. His passing yards landed within 2.5% of the projection and his
completion rate within about one point. He also threw more than projected (325 attempts vs. 293),
which fits a team that spent much of the season playing from behind.

### What missed, and why

**Vanderbilt's offense underproduced.** The model started from ESPN's preseason SP+, which rated
Vanderbilt's offense 15th nationally. After the regular season, SP+ had it 96th, and the team
averaged 21.0 points per game (113th of 138 FBS teams) against the 29.1 the model expected.
Two of the biggest misses trace straight back to that:

- **Touchdowns (10 actual vs. 24.5 projected).** The model derives Curtis's touchdowns from the
  predicted score in each game. When the real offense scored about 8 fewer points per game,
  the touchdown projection fell apart. Curtis moved the ball (2,251 yards, no interceptions in
  the final four games) but the offense kept stalling before the end zone. The team converted
  35.5% of third downs.
- **Rushing (120 yards vs. 357 projected).** The projection leaned on Curtis's high school
  numbers (about 47 rushing yards per game), which did not carry over. In college football,
  sack yardage counts against a quarterback's rushing total, and Curtis averaged 1.2 yards per
  carry on 104 carries. The whole run game struggled too, at 3.24 yards per carry as a team.
  This was also the lightest-researched piece of the model (only 5 of the 21 comps' rushing
  lines were individually verified), and it was the least accurate.

**The schedule was brutal.** Sports-Reference rates Vanderbilt's 2026 schedule as the 8th
toughest of 138 FBS teams. The Commodores played No. 2 Georgia, a top-10 Tennessee, Alabama, and
Ole Miss, and went 1-8 in SEC play. That said, the model already knew the schedule was hard
(the average opponent SP+ was 7.0 before the season), so difficulty alone does not explain the
miss. The bigger surprise was Vanderbilt's own offense falling far short of its preseason rating,
and the team's SP+ fell from 10.0 to -3.0 over the year.

**The quarterback situation changed.** Blaze Berlowitz started the first two games with Curtis
coming off the bench, and Curtis took over in Week 3. The model assumed Curtis started and stayed
healthy for all 12 games.

### What I would change next time

1. **Don't derive touchdowns only from the predicted score.** Blend in the comp set's own
   touchdown rates, so one bad team forecast does not wipe out the QB projection.
2. **Discount high school rushing much harder** and verify every comp's rushing line instead of
   estimating 16 of 21.
3. **Update the ratings during the season.** The model froze preseason ratings in March. Refreshing
   them weekly would have caught the offense's decline by about Week 4.

## Data sources

- [CollegeFootballData.com](https://collegefootballdata.com): recruiting rankings, player and
  team season stats, historical schedules (free API, requires a key)
- ESPN / Bill Connelly's SP+: 2026 preseason team ratings, a single source and single publish
  date for every team to avoid mixing rating vintages (see `docs/METHODOLOGY.md`)
- ESPN FPI and BCF Toys PFEI: external validation benchmarks only, not model inputs
- Sportsbook consensus win total: a third validation benchmark
- Sports-Reference, cfbstats.com, ESPN, and SEC / Vanderbilt athletics releases: Curtis's
  game log, team results, and the Freshman of the Year announcement

## Repo structure

```
├── data_collection/
│   └── 01_pull_comp_data.py           # Pulls recruiting data + historical QB comp stats from CFBD
├── analysis/
│   ├── 02_qb_passing_model.py         # Passing projection from the 21-QB comp set
│   ├── 03_team_win_simulator.py       # SP+ win probability model + Monte Carlo season simulation
│   ├── 04_score_and_rushing_model.py  # Per-game score prediction + rushing projection
│   ├── 05_generate_site_data.py       # Assembles everything into games_data.json for the site
│   └── 06_compare_model_to_actual.py  # Post-season review: predictions vs. actual results
├── site/
│   ├── vandy_2026_predictor.html          # Original pre-season predictions page
│   └── vandy_2026_model_vs_actual.html    # Model vs. actual, game by game
├── docs/
│   └── METHODOLOGY.md                 # Every modeling decision and why it was made
└── requirements.txt
```

## How to reproduce

1. Get a free API key at [collegefootballdata.com](https://collegefootballdata.com)
2. `pip install -r requirements.txt`
3. Set your key: `export CFBD_API_KEY=your_key_here`
4. Run the scripts in order, 01 to 05
5. Run the review: `python analysis/06_compare_model_to_actual.py site/vandy_2026_predictor.html`
6. Open either page in `site/` in a browser

## Why the project is structured this way

This is a documented process, including real mistakes that were caught and fixed before the
season started:

- An early version mixed 2025 team ratings with a hand-built quarterback discount, a
  rating-vintage mismatch that inflated the projected win total by more than two wins. Fixed by
  moving to a single-source, single-date rating table for every team.
- Per-game score predictions repeated identical scores across different games because of a
  fixed combined-points assumption. Fixed by deriving each game's total from real offense and
  defense splits.
- Curtis's touchdowns were originally computed separately from the predicted score and could
  contradict it. Fixed by deriving them directly from the score. (That fix is also why the
  touchdown projection missed so badly once the real offense underperformed. See above.)

Full details are in `docs/METHODOLOGY.md`.

## Disclaimer

A portfolio and educational project demonstrating sports analytics and predictive modeling.
It is not betting advice.
