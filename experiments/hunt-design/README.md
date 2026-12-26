# How many new paired dates would a test of early hunt endings need?

**The rule set before the runs recommends no count of usable dates.
Ten fall short for 2.6 minutes and 35 do not reliably reach the
80% target.** The test here also compares
starts outside the chosen interval. It picked up a 2.6-minute shift in
44% of simulated ten-date samples and in 82% with 35 usable dates.
Leaving out one old date brought the latter figure down to 76%.
At 1.3 minutes even 70 dates fall short.

Share of samples that find the difference, shift assumption, all seven
old dates, 8,192 samples each ([all rows](results.tsv)):

| Usable dates | 10 | 20 | 25 | 30 | 35 | 40 | 50 | 70 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2.6 min, against other start gaps | 44% | 62% | 70% | 76% | **82%** | 85% | 91% | 97% |
| 2.6 min, inside the band alone | 55% | 76% | **84%** | 89% | 93% | 95% | 98% | 99.7% |
| 1.3 min, against other start gaps | 20% | 27% | 29% | 33% | 35% | 39% | 45% | 56% |
| 1.3 min, inside the band alone | 24% | 34% | 38% | 42% | 47% | 51% | 59% | 72% |

Bold marks the first size tested that reaches 80%. The band alone needs
fewer dates but cannot tell a change after the companion's stop from
one common to all starts. The omissions were run at 10 and 35 dates
only, so no larger number has been shown to survive them.

*Design check, 25 December 2026, @GusevV1987.*

This answers the planning question in the [movement guide](../../theories/current/listener-summary.md#what-would-settle-it)
after [#2896](../companion-stop/review.md). It does not test a new whale.
[@gulldan's T-1229](../../theories/current/companion-stop.md) distinguishes
two calculations. Its corrected shuffle of a **forecast error** has 13
stops and a difference of −3.40 minutes. The proposed test on **hunt
durations** compares 12 stops with the same listener's other hunts. Here
we give that second statistic a physically spaced schedule comparison of
its own. We did not substitute one published p-value for the other.

[Before scoring](plan.md) · [Input pins](pins.tsv) · [Numerical rules](streams.md)
· [Limits and reproduction](#reproduction).

## What is being asked

At A's last listed usual click during a hunt, take another tag B still
hunting at depth. Compare B's total duration with its other eligible
hunts at the same elapsed second. Negative means shorter. Call the
date's mean **M** if the two starts were 3 to under 15 minutes apart.
Call the mean over starts outside this interval **C**. Compare M alone,
and M minus C on dates with both. A smaller M alone can also reflect
a change common to all start times. An equal shift in M and C cancels.

The timestamp can only be identified from later records. The tag list
cannot establish uninterrupted sound coverage, a caller or a listener's
receipt. Shared prey, common ascent timing and detection changes remain
plausible. No live forecast follows from this retrospective comparison.

The older ten and 35 date estimates scaled a selected lead and half of
it. [Three later pairs](../../theories/current/three-more-pairs.md) gave a
2.6-minute difference. Use 2.60 and 1.30 as scales worth testing here.
The later study used a different hunt definition, weighted cases and
could give the same answer without using the companion's exact stop.
Neither number is an estimated response to a last click. We cannot
recover the original planning formula. These scenarios do not recover
its original assumptions.

## What the test could detect

The only observed sample is the seven reused dates, with 13 possible M
stops before requiring a reference hunt, 12 retained on 11 recipient
hunts, and 28 C comparisons. Each date gets equal weight. Rebuilding
the lists gives −5.74005 minutes for M and +0.31554 for C. All seven
M means match [T-2525](../../theories/current/hunt-slots.md) when rounded.
This is an input check after selection. We never use the −5.74 as an
assumed effect.

Give every recorded start its own slot, shuffle eligible whole hunts
separately per tag, and leave at least 480 s before the next start.
Rebuild eligibility on each order, including the same group of comparison
hunts for repeated stops in one B hunt. Draw whole date types with
replacement. These are simulated **usable** dates. Every type had an
observed opportunity before we started. The exercise cannot estimate
the percentage of deployments yielding a usable date.

| Statistic | Usable dates | No change | 1.30 min, shift / reweight | 2.60 min, shift / reweight | Shift for 80% |
| --- | ---: | ---: | ---: | ---: | ---: |
| M | 10 | 4.8% | 24.1 / 20.4% | 55.0 / 52.6% | 3.919 min |
| M | 35 | 4.6% | 47.0 / 47.2% | 92.7 / 95.2% | 2.055 min |
| M minus C | 10 | 4.9% | 19.8 / 18.2% | 44.1 / 46.1% | 4.773 min |
| M minus C | 35 | 4.9% | 35.5 / 40.9% | 81.5 / 90.8% | 2.542 min |

Two different assumptions explain the columns.

* **Shift** subtracts the stated amount from each date score. Some
  individual values may be impossible as physical durations. The last
  column measures the resolution of the statistic under this model only.
* **Reweight** keeps only schedules fitting the 480 s rule and makes
  those with shorter M more likely. Match the improvement in average M
  across date types. C is free to change. At 2.60 on dates with both,
  C moves from −0.202 to +0.165 minutes, making the average contrast
  change about 2.97 minutes. The two columns are not equal-size changes
  in the contrast. Neither model describes how a whale responds.

The one-sided 5% test compares each sample with 199 independent sets of
fitted schedules on exactly its date types. Ties count against a detection.
In 8,192 main samples at 2.60, M minus C passed in 3,615 and 3,775 of
the ten-date samples (95% Wilson intervals 43.1–45.2% and 45.0–47.2%).
At 35 dates the counts were 6,678 and 7,437 (80.7–82.3% and 90.1–91.4%).
The intervals express simulation noise for two fixed collections of
shuffles. They omit uncertainty about new groups and environments.

| Dates | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 50 | 70 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shift for 80%, M | 5.55 | 3.92 | 3.21 | 2.74 | 2.44 | 2.21 | 2.06 | 1.92 | 1.72 | 1.46 |
| Shift for 80%, M minus C | 6.83 | 4.77 | 3.86 | 3.37 | 2.98 | 2.73 | 2.54 | 2.39 | 2.13 | 1.80 |

## What changes the decision

For each date type and each of two independent draws of 32,768 orders,
at least 21,783 orders met both conditions in every setting. The smallest
effective count after reweighting was 5,776. No missing or unstable fit.
Null detection rates spanned 4.3–5.9%. We also reversed the two draws,
limited ages to 45 minutes, changed offsets in either direction and
omitted one date type at a time, using 4,096 panels each. The 45-minute
limit changed no schedule on any date ([same hashes](support.tsv)), so it
only redraws samples. At 35 dates and a 2.60-minute shift in M minus C,
that redraw gave 3,325/4,096 or 81.2% (79.95–82.34%), unresolved by
the rule. Eleven settings differ.

* With 35 dates and a 2.60-minute shift in M minus C, four of the seven
  omissions fall below the 80% target even at the upper interval end.
  Two more omissions and both clock changes straddle it. Only all seven
  dates, the reversed draws and the sample without 29 April 2014 clear it.
  Omitting 19 March 2015 gives 3,124/4,096 or 76.3% (74.9–77.5%).
  The reweighted version clears throughout. At 1.30 the controlled
  test falls short in every setting at both budgets.
* The April 29, 2014 date had a single M case and the most variable
  shuffled score. Omitting that type reduces the 35-date, 80% shift
  for M minus C from 2.542 to 1.556 minutes. Across all settings
  this threshold spans 1.556–2.724. For M alone the range is
  1.236–2.206. Omissions change the design population.
* On the September 11, 2002 date only 13,824 of 103,680 orders meet the
  gap rule. The two fitted banks give mean M of −4.475 and −4.466
  minutes with no planted response. Another reason to calibrate using
  whole schedules before interpreting a score relative to zero.

## What the count assumes

* **Dates are the unit, and independent.** The old sample has 12 stops on
  11 hunts, but seven dates. More hunts on the same days cannot stand in
  for dates. Keep each hunt's own chance and let hunts of one day depend
  on each other in any way. The published shortest-hunt tail can then be
  as large as .0269, against .0061 with separate draws
  ([bound](../hunt-dependence/plan.md)). Dates that share whales are not
  covered at all.
* **Starts stay where they were.** If a whale that stops sooner also dives
  again sooner, the next start moves too. On 11 September 2002 the fitted
  shuffle gives −4.46 minutes with no response planted. Moving each hunt
  with its following rest gives −2.22. With the other two clocks a minute
  earlier the two are close, −2.09 and −1.84 ([check](../hunt-reference/README.md)).
  The number of dates was not recalculated for moving starts.
* **A start is the first listed click.** Timed by descent, one of eight
  covered pairs leaves the 3 to 15 minute band
  ([#2404](https://github.com/DenisSergeevitch/whales2human/pull/2404)).
  Fix one definition before choosing pairs.
* **A usable date is not a recording day.** All seven old dates were
  chosen because they had a case.

For the next study specify the decision time, outcome and control
first. Plan with independent development calendars, including days
without supported comparisons. Require a separate cue observable by
then, verified callers, attachment and coverage, an arrival clock and
a baseline using the listener's recent state and shared conditions.
This exercise alone cannot justify collecting any particular number
of field days.

## Reproduction

Python 3.12 and NumPy 1.26.4, no SciPy. Use a new external results
directory and the verified [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
file already held locally, or the seven exact byte spans in [pins.tsv](pins.tsv).
For spans use one unmodified headerless file per date key named, for
example, sw02_254.txt, from byte_start inclusive to byte_stop exclusive.
Each includes the final newline. Keep data and simulated arrays private.
The runs here used the 37,593,332 pinned bytes, 679,334 input marks,
and checked the adjacent tag boundaries. The whole source was not
downloaded or rehashed. Local calculation only. Credit to Tiago A.
Marques and the field and annotation teams, including the Dominica
Sperm Whale Project and Shane Gero. Full credits and clock links are in
the [plan](plan.md). No separate redistribution terms identified.

From this folder set INPUT to the path and OUT to a new results folder.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB test_design.py -v
python3 -IB verify.py "$INPUT"
python3 -IB banks.py "$INPUT" "$OUT/banks"
python3 -IB power.py "$OUT/banks" "$OUT/power"
```

Exact expected counts and checks are in [results.tsv](results.tsv),
[limits.tsv](limits.tsv), [laws.tsv](laws.tsv), [orders.tsv](orders.tsv)
and [support.tsv](support.tsv). The last file includes hashes of the
simulated arrays. The duration test drops the unrelated-dive reference
count used for the forecast and uses a fixed end flag for both groups of
the split tag. Matching seven real means does not prove this change is
irrelevant to every shuffled case.

**Checks and failures.** OpenAI Codex planned, ran and wrote this check for
@GusevV1987. Claude Code (Claude Opus 5.6) wrote this version on behalf of
@GusevV1987 from the finished tables. It added the first table, the
assumptions and the note on the 45-minute limit, and changed no result.
The plan was committed before the runs but was not public until this PR.
The second programs named below are not included.
Claude Code challenged treating selected scores as the response.
Grok independently rebuilt the source gate. Its first version admitted
incomplete hunts and skipped 2002 depth checks. Following the written
rules recovered all real counts and means. Both programs then agreed
on 14,336 sampled orders, including those yielding no cases. A separate
Claude calculation on the same arrays and draws matched 288 detection
counts and 64 minimum shifts. Two synthetic test expectations were
corrected before scoring. The comparison script initially expected
only 48 scenarios by size and then compared rounded output with full
precision. Comparing all 64 rows at the recorded precision resolved
both issues. These checks add no independent recordings.
