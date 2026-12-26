# Whales that hunt at the same time tend to share a course, at one site and in one season at a second

Sperm whales search for food hundreds of metres down, often a kilometre apart, each making its own clicks. **We found that they keep a common course while they do it.**
We also tried to forecast a whale's next two minutes from the movement of the others. **That was not confirmed.** The error fell by 4.8%, with an interval from -0.3 to 8.2.

Owner @abarsegov, with a Claude Code agent. [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254). The plan was fixed before the test recordings had tracks. We changed it once after scoring the first test site ([below](#weak-points)). Four of the seven test deployments met the entry rule. Nearly all data come from one of them.

> **Corrected on 2026-12-23, verdict unchanged.** Our programs made whales slightly too near, as @GusevV1987 found. With the right range the common velocity is +0.201 (0.076 to 0.308) and not +0.173 (0.062 to 0.263), and the forecast is still not confirmed, +0.056 (-0.009 to 0.102). The numbers below are as first scored: [all numbers again](../experiments/adeon/range-fix.md).

> **One lander tilted, noted on 2026-12-25.** The numbers of 2018-2019 rest nearly all on a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right verticals its common velocity is +0.201 (0.125 to 0.287) and not +0.159 (0.075 to 0.277). The forecast of the next two minutes there is +4% (0 to 7) and not +5%, and with the shape and leans that @lemonleks measured +2% (-1 to 6), so it is not settled. The planned season had another lander and does not change.

## How a single lander can see it

A seafloor lander with four hydrophones hears where each click comes from. The direction changes as the whale swims, which gives its sideways speed. Two whales
on the same side of the lander, swimming the same way, drift the same way round. Two whales on opposite sides drift opposite ways round. A turning lander would
move all whales the same way round, so it cannot copy this pattern, and [distances, which no turning can change, show the common way too](../theories/current/whole-velocity.md#could-the-recorder-turn). A tilting one could, but it would have to tilt by about 2 degrees a minute ([corrected in #2725](accepted-again.md#two-sentences-we-correct)).

> **Checked from the sound in [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725).** New tracks by separate code give +0.29 (0.17 to 0.43, or 0.10 to 0.49 when widened for a few heavy days) on a scale where 1 is always the same way, the published ones +0.33, and +0.21 on the same 26 days. It stayed undecided there whether this is more than whales of other days share at the same hour. [Whales of other years](way-of-the-place.md) say that it is more than a habit that is the same every year. Days 3 to 15 apart stay undecided. [Accepted findings, checked again](accepted-again.md).

![Whales on one side of the lander drift the same way and on opposite sides opposite ways. The effect fades within hours.](../experiments/adeon/heading.png)

## Result

We looked at 2018-2019 recordings first, froze the [plan](../experiments/adeon/heading-plan.md), the code and all coefficients, then scored 2019-2020 recordings.

| | 2018-2019, exploratory | 2019-2020, plan fixed first |
| --- | --- | --- |
| Pair-windows of 30 s, station-days | 3,559 on 39 | 2,830 on 31 |
| Shared velocity, m²/s² per component | +0.166 (0.093 to 0.269) | **+0.173 (0.062 to 0.263)** |
| Mean product, whales on the same side | +0.128 | +0.124 (0.018 to 0.221) |
| Mean product, whales on opposite sides | -0.268 | **-0.259 (-0.341 to -0.098)** |
| Same without the two heaviest days, 26 June and 6 July 2020 | | +0.088 (0.016 to 0.227), 1,261 on 29 |
| Part of the forecast error that neighbours remove, planned version with [a leak](#a-leak-we-found-later) | 5.1% (0.7 to 9.1) | 7.3% (3.1 to 9.7), 477 forecasts on 22 station-days |
| **Same, nothing from the future: not confirmed** | 4.2% (0.0 to 8.3) | **4.8% (-0.3 to 8.2)** |
| Same without the two heaviest days | | 1.8% (-2.3 to 6.3) |
| Planned version, neighbours from another day | 0.2% | -3.6% on average, worse in all of 20 random choices |

Intervals are 95% and resample station-days. A shared velocity of 0.173 means a common speed of about 0.6 m/s. The baseline forecast uses the whale's own last 30 s and its own mean over up to four minutes.
**Two days carry 53% of the common-velocity weight.** Without them the pooled shared velocity halves and its interval stays above zero. A [station-day audit](shared-course-leverage.md) found all opposite-side pairs at BLE. Their negative product survives both removing the two days and giving each contributing day equal weight. The equal-day common-velocity interval includes zero.

Tables: [every whale and 30 s](../experiments/adeon/heading-windows.csv), [every pair](../experiments/adeon/heading-pairs.csv), [every forecast](../experiments/adeon/heading-forecasts.csv), [recordings](../experiments/adeon/heading-recordings.csv), [station-days](../experiments/adeon/heading-days.csv), [checksums of the audio](../experiments/adeon/test-files.csv). [One command](../experiments/README.md#shared-course) scores them again without the audio.

The signal lasts from one recording to the next for about four hours. At 4 to 12 hours it has turned slightly against the first course, -0.085 (-0.127 to -0.021), where we had predicted nothing. In different recordings it can be the same whale heard again, so this shows how long a course lasts, not how long two whales share it. Changes of course within a recording were
not seen to be shared (+0.001, -0.007 to 0.013).

**Corrected on 23 December 2026 ([#2229](https://github.com/DenisSergeevitch/whales2human/pull/2229)).** This page went on: "Whales did not copy each other's turns within two minutes." The test behind that sentence would hardly have seen it: with copied turns hidden in made-up whales, lasting minutes and as large as single whales suggest, it noticed 80% copying in 11% of 400 runs. A test that can see was then run on three seasons. Exploratory: it found no common turning, +0.026 (−0.093 to +0.182) of a whale's turning, where whales that copy half of it would give +0.290. What can be said now: **we see no sign that whales copy half or more of their neighbour's turning.** [Weaker copying is not excluded](../theories/current/unseen-turns.md). The shared course itself is not affected.

## A leak we found later

The planned forecast looked slightly ahead. Bearings were smoothed over 15 clicks, so the last few seconds before the forecast also held clicks after it. The range came from up to a minute on both sides.
@DenisSergeevitch found a similar fault in the [shared depth](https://github.com/DenisSergeevitch/whales2human/pull/1257) work, and we then checked this one. [`strict.py`](../experiments/adeon/strict.py) smooths the two sides apart and takes the range from
earlier clicks only. **The gain falls to 4.8%, and its interval touches zero. By the rule of the plan this version would not have passed.** The neighbours' course does go with the next movement: partial r +0.22 (0.10 to 0.28), and
+0.20 (0.09 to 0.32) in 2018-2019. The smoothing made most of the difference, the range almost none. The shared velocity is not a forecast and does not change.

**Is it only the course of the day?** We gave each recording the neighbours of another recording from the same day. The partial r fell from +0.22 to +0.04 (sd 0.05, p = 0.0005), and from +0.20 to +0.06 in 2018-2019 (p = 0.0015).
So the course of the moment counts, not just the course of the day. Both checks were made after the main test.

## A second place and a second method

In March 2002 six hydrophones on the floor of the Tongue of the Ocean, Bahamas, recorded several sperm whales for 20 minutes. Here every click can be placed on a map by its arrival times. We
[wrote the prediction down](../experiments/adeon/bahamas-plan.md) before opening the audio.

![Tracks of the whales. Three of them, one to five kilometres apart, swim the same way.](../experiments/adeon/bahamas.png)

Three whales, 1.3 to 4.9 km apart, swam at 1.03, 1.02 and 0.96 m/s on courses of 150, 137 and 146 degrees for 16 to 17 minutes. Three random courses agree that well with probability 0.004.
Under the strictest rule for joining track pieces only two whales qualify and the test is void by its own plan. They agree too (p = 0.07).
This is one encounter, and the rule that joins the pieces of a track was written after we had seen them.

## What could explain it without whales attending to each other

- **A current.** It would carry all whales alike, and the landers carried no current meter. We compared with an [ocean model](group-keeps-course.md#could-the-water-carry-them): currents alone give a shared velocity of about +0.02 here, against +0.173 for the whales.
  [The speeds of the whales](swim-or-drift.md) rule out that a current alone does it, in a later planned test without a model.
  The model rules a current out under the plan of its own test. A stricter version leaves it unlikely, not impossible, in this season. In 2017-2018 it is far too weak. We first argued from depth: the effect was stronger below 300 m (+0.236) than above (-0.038).
  The later season does not show that difference, so we withdraw that argument. The effect also faded within hours, while a current of this region should last for days. That test passed only barely: the interval at 24 to 48 hours (-0.051 to 0.163) stops just below the main value.
  In the Bahamas the whales moved at 1 m/s. A 1964 survey reports near-bottom peaks of about 0.26 m/s ([source](../SOURCES.md#sautec-tongue-of-the-ocean-currents)).
  **A current that turns with the day** would escape the argument from fading, as @yesetsissenov pointed out, and would also give the negative value at 4 to 12 hours. The model has the turning currents that wind makes, but no tides. A tide would have to carry whales at 0.6 m/s, hundreds of metres down.
- **A plan made earlier.** The whales may have set off together and simply keep going. We added the course of the group in the previous hour and a half to the forecast ([`earlier.py`](../experiments/adeon/earlier.py)).
  It is a strong predictor, even for a whale with no neighbour in the recording (partial r = +0.39). The present neighbours still add to it: +0.14 (0.00 to 0.25) in 2019-2020, +0.13 (0.05 to 0.22) in 2018-2019, with nothing from the future.
  With the leak it was +0.18 and +0.15. **We did this after the main test, so it is exploratory.** We froze the same comparison for the four deployments that had no tracks yet. They gave no forecast at all. A third season [repeated it as a planned test](group-keeps-course.md#why-passing-was-not-enough), and it passed there: +0.11 (0.04 to 0.29). But we detect nothing beyond a course pooled from those earlier whales and the neighbours themselves.
- **Something they all meet now**, such as prey, a slope or a sound. The data cannot separate this from attention to neighbours. It is the rival that remains.
  It is not something they first meet at the depth of the hunt: a whale that has just begun its dive [goes the way of the others already](newcomer-course.md). The whales also [hunt at similar depths](shared-depth.md), as one food layer would suggest.
- **A tide.** The main tide of 12.42 hours [is ruled out](../theories/failed/tide-carries-whales.md) as the main cause: at most about a quarter of the shared velocity, or half of the common speed. Daily tides were left open in 2017-2018. With [three years on one compass](way-of-the-place.md) they too make at most a fifth, and a habit of the place at that hour at most 16%. Tides that lose their phase within days stay open.

So this is a fact about what whales share, and **not evidence that they listen**. It does set a trap for listener studies. A neighbour's sounds carry its position, its position carries the group's
course, and the recipient swims that course too. Any test of a response in movement has to beat this first.

## Weak points

**The interval of the planned season is too narrow.** Its 31 days weigh like 5.8 equal ones, and then drawn days hold the truth in 84 to 92% of made-up worlds and not in 95%. Widened to make up for it, +0.173 has (−0.01 to 0.32) in place of (0.06 to 0.26). The later season 2017-2018 stays clear of zero, (0.30 to 0.58) ([T-2716](../experiments/day-intervals/README.md), 24 December 2026).

The gains in this list belong to the planned forecast, with the leak.

- **Whales close together in direction.** Keep only pairs at least 15 degrees apart (without CHB) and the test value drops to +0.101 (-0.034 to 0.188), the gain of the planned forecast to 3.6% (-2.1 to 6.8). The Bahamas and opposite-side
  results do not depend on such pairs. Without the two heaviest days as well, nothing is left: +0.001 (-0.090 to 0.143), computed by @yesetsissenov. So **in this season the shared course of well separated whales rests on two days.**
  In a [third season](group-keeps-course.md#tried-to-break-it) such pairs give +0.391 (0.269 to 0.486), so this doubt is smaller now. We found no sign that they are echoes. Close pairs share click times no more often than distant ones.
- **Other animals?** Not the reason. Without the days on which other animals were probably heard the shared velocity is [+0.18 (0.06 to 0.27) in 2019-2020 and +0.42 (0.33 to 0.51) in 2017-2018](../experiments/which-animal/README.md), as before.
- **One site dominates this page.** BLE gives 24 of the 31 station-days and 98% of the pair-windows. This is one site in another season, not another population. SAV agrees on three days (+0.107). WIL has three pair-windows and shows nothing. Without the heaviest day the value is +0.167 (0.036 to 0.282).
- **Other sites: one planned test failed, one held.** Four other recorders were asked with a [measure that needs directions only](../theories/failed/shared-course-elsewhere.md). It gives +0.36 and +0.33 at BLE. The first planned test gave +0.06 (-0.12 to 0.32), mostly from Virginia canyons. The second, on an earlier season, gave [+0.56 (0.22 to 0.88)](shared-course-hatteras.md), [widened for few days](../experiments/interval-width/README.md) 0.01 to 1.08, nearly all of it from Cape Hatteras.
- **Three deployments did not enter.** VAC and HAT failed the calibration (83% and 72% of loud clicks on the ellipsoid, 90% needed). JAX had no whale with enough surface echoes to find the vertical. CHB entered by the letter of the rule with 13 pair-windows from one recording.
  Its vertical is not trustworthy, because two ways of finding it disagree by 90 degrees, and the rule did not check this. Without CHB the value is +0.165 (0.045 to 0.250) and the gain 7.0% (2.9 to 9.4).
- **A change after the first look.** The old and new landers recorded side by side for some days. We noticed after scoring the first test site and removed those dates. Before that, this site alone gave +0.218 (0.137 to 0.311) and a gain of 6.6%.
- **The Bahamas tracks have no outside check yet.** Another team published five tracks of the same encounter ([S185B](../SOURCES.md#s185b-bahamas-tracks)). We could not reach them from here and have not compared.
- **Overlap with earlier work.** [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh was the first recipient test on these landers. It asked whether a whale's direction bends after a neighbour speeds up or pauses, and found no bend.
  Three of its recordings are in this test ([T-1060](../theories/failed/adeon-3d-listener.md)). Of its 26 files 15 come from our test landers, but the other 12 are not among our recordings. Without the three, and without CHB, the value is +0.162 (0.031 to 0.244) and the gain 7.2% (2.9 to 9.6).
  [T-1152](../theories/current/adeon-onsets.md) by @weals-theater read other clips from the same recorders. It asked whether a speed-up on one track is followed by one on another, and had too few cases.

[Commands](../experiments/README.md#shared-course) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [Three-whale clock study in Norway, T-95](../theories/failed/shared-foraging.md)
