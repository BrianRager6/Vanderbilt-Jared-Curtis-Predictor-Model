# Methodology

This document explains every modeling decision in this project, including the mistakes that
were caught and corrected along the way. Stating those corrections plainly is intentional —
being able to identify when a model is wrong and explain why is a more useful skill to
demonstrate than a model that happened to be right on the first try.

## 1. The QB comp set

Curtis is a true freshman expected to start immediately or very early at Vanderbilt, so the
comp set is deliberately narrow: **blue-chip (0.95+ composite recruiting rating) quarterbacks
who started as true freshmen**, not merely highly-rated recruits in general, and not players
who waited a year or more to start. This distinction matters — several 5-star QBs in any given
recruiting class back up for one or more seasons before starting, which is a meaningfully
different situation from being handed the job immediately.

**Sample size tradeoff:** initially restricting to 5-star-only, single-digit-year windows
produced a comp set too small to trust (fewer than 10 players). The set was broadened to
include high-4-star recruits and a wider year range (2010–2025) specifically because the
narrower version was tested and found wanting — not broadened by default.

**Final comp set: 21 players.** See `data_collection/01_pull_comp_data.py` for the full list
and `docs/METHODOLOGY.md` §2 for how their stats were used.

## 2. Why rate stats instead of a regression

With only 21 data points and low variance in the recruiting-rating input (nearly all comps
are clustered between 0.95–1.00), a formal regression would imply more statistical precision
than the data can support. Instead, the comp set's **rate stats** (completion %, yards/attempt,
TD rate, INT rate) are used directly as a distribution — an average, a standard deviation, and
a realistic min/max — which is a more honest use of a small, carefully-curated sample than
dressing it up as a fitted model.

## 3. The vintage-mismatch bug (and the fix)

An early version of the team-strength model anchored Vanderbilt to their actual final 2025 SP+
rating (20.3, with an experienced Pavia) and applied a hand-built discount for the QB downgrade
to Curtis (based on a passer-efficiency-ratio comparison), while comparing against opponents'
**2025 final ratings** as well. Two problems: (1) the hand-built discount only accounted for
the QB position, not the roster-wide turnover a real preseason rating captures, and (2) even
after fixing that, mixing "2026 Vanderbilt" against "2025-form opponents" is not a fair,
same-vintage comparison for a 2026 projection.

**The fix:** every team's rating — Vanderbilt and all 12 opponents — comes from the same
single source and the same publish date: Bill Connelly's 2026 preseason SP+ ratings on ESPN,
published March 27, 2026. No hand-built adjustments, no mixed years.

One additional reading error along the way: an early ESPN snippet described Vanderbilt's
"-10.2" in the context of "largest projected regression," which was initially misread as
Vanderbilt's absolute 2026 rating rather than the *size of the decline* from 2025. The actual
2026 preseason SP+ figure is **10.0** (2025's 20.3 minus roughly 10.2 points of projected
regression). Reading errors on real data are exactly the kind of thing a second pass and an
external validation check are supposed to catch.

## 4. Win probability formula

For each game: `margin = Vanderbilt SP+ - opponent SP+ ± 2.5 home-field points`, then
`win probability = norm.cdf(margin / 16.0)`.

The 16.0 standard deviation is not an arbitrary choice — it was solved from a real, published
SP+ example (a 17.3-point projected margin corresponding to an actual 86% win probability):
`17.3 / norm.ppf(0.86) ≈ 16.0`.

## 5. External validation

The model's per-game win probabilities were checked against three independent sources:

| Source | Season win total (implied) |
|---|---|
| This model | 6.5 |
| ESPN FPI (summed per-game probabilities) | 6.1 |
| BCF Toys PFEI (independent public model) | 6.9 |
| Sportsbook consensus line | 5.5 |

Per-game mean absolute difference vs. ESPN FPI: 4.6 percentage points. The two largest
single-game gaps are Alabama and Ole Miss, where this model favors Vanderbilt more than FPI
does — plausibly because FPI incorporates player-level and roster-specific factors that one
aggregate team rating doesn't fully capture. This is presented as a finding, not resolved by
force-fitting the model to match FPI exactly.

## 6. Predicted scores

**The bug:** an earlier version assumed a single fixed combined-point total (e.g., "50 points
total") for every game and split it according to the margin. When two different games had
similar margins, they produced identical predicted scores — an obviously broken result once
spotted.

**The fix:** each team's expected points are computed from real Offense/Defense SP+
sub-ratings (same source and date as above), so the *total* varies game to game based on
actual matchup quality (a projected shootout produces a higher total than a projected
defensive grind). The *split* of that total is then locked to the same margin driving the win
probability, so the score and the win% on a given game card can never contradict each other.

**Sourced constants:** the league-average scoring baseline (28.5 points/team) is not a guess —
it's grounded in NCAA-audited scoring trends (30.04 points/team in 2016, sustained or higher
since in the spread-offense era) and cross-checked against Vanderbilt's own actual 2025 scoring
(38.5 points/game scored, 22.8 allowed).

## 7. Connecting Curtis's stat line to the score (the second consistency bug)

**The bug:** Curtis's passing yards and touchdowns were originally computed from a rate-based
formula driven only by opponent strength, entirely independent of the predicted score for that
game. This produced situations where, e.g., a game with a low predicted score for Vanderbilt
still projected a high number of Curtis touchdowns — internally inconsistent.

**The fix:** Curtis's touchdown total is now derived directly from Vanderbilt's own predicted
score in that game (roughly 6.8 points per scoring drive, with a 50% passing share based on
Vanderbilt's actual 2024–2025 rush/pass TD split). Passing yards and volume also respond to
the game's predicted **pace** (combined total points), not just opponent strength in isolation,
so a projected shootout produces both more volume and better per-throw efficiency.

## 8. The playing-time assumption

Whether a true freshman plays a full workload in a lopsided game or gets pulled early for rest
is a genuine coaching-philosophy question with no universally correct answer — some staffs
protect a young starter once a game is decided, others prioritize development reps regardless
of score. **This model assumes Vanderbilt's staff plays Curtis for development reps even in
blowouts, per an explicit decision made for this project** — a stated judgment call, not
something the data forced.

## 9. Rushing projection — a lighter-touch extension

Curtis's high school profile (2,100+ rushing yards, 48 TDs, ~47 yards/game; scouts compare his
running style to Josh Allen) makes him a legitimate dual-threat, unlike several of the more
pocket-bound quarterbacks in the passing comp set. His rushing baseline blends his own
high-school per-game average (discounted 50% for the competition jump and for sacks counting
against rushing yardage in college football) with the 21-QB comp set's average rushing
production.

**This piece is explicitly built to a lighter standard than the passing model:** only 5 of the
21 comps' rushing lines (Caleb Williams, Bo Nix, Jayden Daniels, Deshaun Watson, Trevor
Lawrence) were individually verified via search. The remaining 16 use reasoned estimates based
on each player's known mobility profile (functional runner vs. pure pocket passer), not
per-player research. That's a real limitation, stated here rather than hidden.

## 10. Known limitations

- Austin Peay's team rating is a reasoned estimate — FCS programs aren't in the FBS SP+ table.
- The 28.5 national scoring baseline is a well-sourced estimate, not an exact recent-season
  average (no single clean official figure was found for the current season).
- The playing-time assumption (§8) reflects one plausible coaching philosophy among several
  reasonable ones.
- 16 of 21 rushing comps (§9) are estimated, not individually verified.
- A correlation test found no statistically meaningful relationship between opponent strength
  and QB efficiency in the 21-player comp set (all |r| < 0.12) — schedule-strength context is
  therefore treated as descriptive, not built into a quantitative adjustment.

This is a demonstration of end-to-end predictive modeling, including the debugging process,
not a claim of superior accuracy to any professional system. It is not betting advice.
