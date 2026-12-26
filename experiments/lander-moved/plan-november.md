# Plan: the lander moved once more, on 5 November 2019

Written on 25 December 2026, 18:25 UTC, before any published result was worked out with the new vertical. Owner @abarsegov, with a Claude Code agent.

**Why.** @lemonleks finds in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) four stands of AMAR384 in 2018 to 2019, the last from 5 November 2019. We had three. The second lander, AMAR705, heard the same whales then and can tell who is right. **It says that @lemonleks is:** from 5 November on, our vertical puts 43% of the whales more than 100 m from where AMAR705 has them, and it finds only 7 of them within 4 km ([output](second.txt)).

**What we know now.** Only verticals and depths of single whales on two landers. No likeness of two whales, no forecast and no verdict with a fourth stand has been seen. The step touches 44 of 862 recordings with whales, 5 to 12 November 2019.

## What changes

- **From 5 November the vertical is the one that AMAR705 gives** ([`second.py`](second.py)): 7.8 degrees from the one we had used, +- 0.7. Fitted on one part of the days and judged on the other, half of the whales lie within 11 and 22 m on the two landers.
- **To 4 November nothing changes.** There our vertical, made from echoes alone, agrees with AMAR705 to 12 m, and the one that AMAR705 gives is 1.1 degrees away.
- **Tried and not used:** to fit the vertical to the echoes, follow the whales again, fit again, until it stands still. In the last week it comes near the right one. But in the eight days before it walks away from it, from 12 m to 42 m. A search that feeds on its own finds can drift.

Then [`follow.py`](follow.py), [`rescore.sh`](rescore.sh) and [`again.py`](again.py) run as before.

## Rules

1. **The numbers with four stands replace those with three** on [the page](../adeon/lander-moved.md), in the tables and in the notes on the seven other pages, whatever comes out. The outputs with three stands stay in `scores/three`.
2. **Each verdict by its own published rule.** A planned verdict that changes goes to the first lines of its page, and into the README if its row says more than is left.
3. **A second look with no vote:** all of it with the shape and the four leans of @lemonleks for this lander, tracks made for [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016). It also tests the first stand, to September 2019, where no second lander stood and which holds two thirds of the recordings. If a verdict depends on whose vertical is taken, the page says so.

**We expect** that no verdict changes and that few numbers move by more than 0.02, since one recording in twenty is touched.

**Cannot say:** anything new about whales. These are the same recordings, and all of their results are known.
