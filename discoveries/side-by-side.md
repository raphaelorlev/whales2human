# Hunting whales spread out side by side, at one site

At the surface, groups of foraging sperm whales have long been seen in ranks, spread across their direction of travel. **We find the same shape hundreds of metres down, while they click.
A neighbour is usually to the side, seldom ahead or behind.**

Owner @abarsegov, with a Claude Code agent. [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256), builds on the [shared course](shared-course.md). **Exploratory.** The plan came first, but we dropped some test days after seeing the result of the main site ([below](#tried-to-break-it)), and the strongest check was made after the test. Four of the seven test deployments met the [entry rule](../experiments/adeon/heading-plan.md#outcome-2026-12-22). Nearly all data come from one of them.

> **Corrected on 2026-12-23, verdict unchanged.** Our programs made whales slightly too near, as @GusevV1987 found. With the right range the main score is -0.474 (-0.576 to -0.249) and not -0.496 (-0.602 to -0.281). The numbers below are as first scored: [all numbers again](../experiments/adeon/range-fix.md).

> **One lander tilted, noted on 2026-12-25.** The numbers of 2018-2019 rest nearly all on a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right verticals everyone in the recording gives -0.18 (-0.35 to -0.02) there and not -0.23 (-0.43 to -0.04). With the shape and leans that @lemonleks measured it reaches 0 (-0.32 to 0.01), and we cannot tell which is right for most of that season. The planned season had another lander and does not change.

> **Placed again from the sound on 2026-12-25, verdict unchanged.** A second program placed the whales of 2019-2020 at Blake Escarpment anew, from the same 345 recordings. The main score is -0.41 (-0.48 to -0.33), and -0.53 (-0.69 to -0.35) with the course from other recordings only. Less whales that never met it is -0.34 (-0.43 to -0.21) and -0.69 (-0.87 to -0.46). Widened for the few nights, all four stay below 0. So rank and [same-minute depth](shared-depth.md) come back on the second program's full set of whales. On pairs both programs have, the depth is +0.26 and its widened interval includes 0. Both programs start from the recordings in which the first program found whales, and share straight sound paths, the depth of the lander and the rules for pairs and course. Agreement pair by pair was not shown: on the 233 pair-minutes both have, the rank differs by -0.06, widened -0.58 to +0.24. Of our pair-minutes 60% lie on days marked `other` in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) by @lemonleks. Without them all four stay below 0 even when widened, two of them just. With the first positions the widened intervals reach past 0, with or without these days. No new recordings. @GusevV1987 with Claude Code, [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034), [programs, tables and check](../experiments/adeon/from-sound/README.md).

![Positions of neighbours around a whale whose group swims up the page. They form a band across the course.](../experiments/adeon/formation.png)

Each pair of whales is drawn once per minute, seen from both of its members. Only recordings with a group speed above 0.4 m/s are drawn.

## Result

One seafloor lander gives the position of each clicking whale and the common course of the group. For each pair we take the angle between the line that joins them and the course. The score is -1 for whales side by side, 0 for no relation and
+1 for one behind the other. The [plan](../experiments/adeon/formation-plan.md) and the code were frozen after looking at 2018-2019 only.

| | 2018-2019, exploratory | 2019-2020, plan fixed first |
| --- | --- | --- |
| Pair-minutes, station-days | 1,636 on 39 | 781 on 27 |
| Score | -0.284 (-0.443 to -0.079) | **-0.496 (-0.602 to -0.281)** |
| **Course taken [only from other recordings](#is-there-a-course-at-all)** | -0.273 (-0.482 to -0.109) | **-0.435 (-0.539 to -0.238)** |
| Same positions, random courses | -0.009, sd 0.086 | -0.026, sd 0.131. None of 500 as low |
| [Whales from different days](#whales-that-never-met), each placed by its own group's course | -0.058, sd 0.047 | -0.124, sd 0.084. None of 2,000 as low |
| Closer than 600 m | -0.244 | -0.317 (-0.557 to 0.133) |
| 600 to 1,500 m | -0.271 | -0.454 (-0.651 to -0.176) |
| Beyond 1,500 m | -0.347 | -0.648 (-0.791 to -0.499) |
| Neighbours nearer to abeam than to ahead or behind, group speed above 0.4 m/s | 67% (56 to 75) | 78% (65 to 86), random courses 52% |

Intervals are 95% and resample station-days. The rows with links and the last one were added after the test. The last covers only groups faster than 0.4 m/s. [Every station-day](../experiments/adeon/formation-days.csv), [every recording](../experiments/adeon/formation-recordings.csv), [checksums of the audio](../experiments/adeon/test-files.csv).

## Is there a course at all?

@DenisSergeevitch noticed that two days with 42% of the weight, 15 June and 3 May 2020, show no common velocity in the [shared-course table](../experiments/adeon/heading-days.csv). Then the "course" could be noise made by the very pair that is scored.
[`others.py`](../experiments/adeon/others.py) scores each pair against a course it had no part in.

| Course from | 2019-2020 | Random course for each day | Without the heaviest day |
| --- | --- | --- | --- |
| Everyone in the recording, as planned | -0.496 (-0.602 to -0.281) | -0.023, sd 0.157, p = 0.002 | -0.456 (-0.608 to -0.190) |
| The other whales of the recording | -0.471 (-0.570 to -0.254), 54 recordings | -0.023, sd 0.152, p = 0.002 | -0.415 (-0.544 to -0.189) |
| Other recordings within 1.5 hours only | -0.435 (-0.539 to -0.238), 68 recordings | -0.012, sd 0.177, p = 0.004 | -0.351 (-0.448 to -0.179) |

**The rank stays.** Noise in the pair's own movement cannot make it, because the last row never uses that recording. The same whale may be in both recordings, as they are often 20 minutes apart. On the ten days with a common velocity above +0.1 the planned score is -0.420,
but its interval (-0.620 to 0.095) includes 0, so few days carry the result.

## Whales that never met

Random courses have a gap that @yesetsissenov found. They keep where whales are, but not where whales are *heard* relative to their own course. A whale may be easier to hear, or its course easier to see, from some sides. That alone could draw a rank.
[`strangers.py`](../experiments/adeon/strangers.py) pairs each whale with one from another day. Both are placed relative to the course of their own group.

| Course from | Real pairs, 2019-2020 | Strangers | Difference |
| --- | --- | --- | --- |
| Everyone in the recording, as planned | -0.495 | -0.124 | **-0.371 (-0.503 to -0.085)** |
| Other recordings within 1.5 hours only | -0.432 | +0.117 | **-0.549 (-0.668 to -0.317)** |

**About a quarter of the planned score is geometry, the rest is not.** With a course from other recordings the geometry works against us. In 2018-2019 the differences are -0.214 (-0.363 to -0.019) and -0.353 (-0.585 to -0.170).
@yesetsissenov got -0.135 for strangers from our tables with other code.

## A third season, against whales that never met

*Added on 24 December 2026 by @cheack with Claude Code, [#2710](https://github.com/DenisSergeevitch/whales2human/pull/2710). Exploratory. [Plan](../experiments/rank-third-season/plan.md), [programs and output](../experiments/rank-third-season/README.md).*

**The season 2017-2018 leans the same way, also against whales that never met: -0.28 (-0.58 to -0.13).** It was recorded at 8 kHz at the same site. Its [plan](../experiments/adeon/season-plan.md) had promised to claim nothing about the rank from it, because the score was lost when recordings of 2018-2019 were thinned to 8 kHz (-0.255 became +0.028). @abarsegov [reports the plain score](group-keeps-course.md#weak-points), -0.39 (-0.63 to -0.25), and does not count it, as promised. We had seen it (-0.393 with the corrected ranges) before we planned, so it is no test. The comparison with strangers was open.

| Course from | Real pairs | Strangers | **Difference** | 2019-2020 by the same code |
| --- | ---: | ---: | ---: | ---: |
| **Other recordings within 1.5 hours only (primary)** | -0.331 | -0.051 | **-0.279 (-0.576 to -0.131)** | -0.657 (-0.778 to -0.413) |
| Everyone in the recording | -0.403 | -0.120 | -0.282 (-0.547 to -0.134) | -0.320 (-0.469 to +0.052) |

640 and 660 pair-minutes on 18 and 21 station-days. By the rule of the plan this supports the rank.

- **Two days carry most of it.** 10 and 11 September 2018, probably one encounter, have 73% of the weight. Without them the difference is -0.53 (-0.60 to -0.08), but on 180 pair-minutes. Without the three heaviest days it is -0.41 (-0.57 to -0.07).
- **With every day alike it is not shown:** -0.20 (-0.51 to +0.11), 11 of 15 days below 0.
- **The interval is somewhat too narrow.** Without any rank it lies below 0 in 25 of 400 trials, where 10 are expected.
- **The loss in the thinned recordings stays unexplained.** With speeds and distances made worse to about that degree, the season 2019-2020 still scores -0.24 to -0.30. So 8 kHz should weaken a rank and not remove it. This season could be a lucky one, or the trial an unlucky one.
- **The published season depends on the course too.** By our code, with the course of everyone and less strangers, nothing is left of 2019-2020 without its three heaviest days (+0.06, -0.29 to +0.35). With the course from other recordings it stays (-0.51, -0.83 to -0.21).
- **It is the same site,** and some whales may be the same. It adds a season, not a second place.

The distances of the tables were [projected twice](https://github.com/DenisSergeevitch/whales2human/pull/2272). We undid that. Our numbers for 2019-2020 differ a little from the page, because the tables lack the minutes without a usable speed.

## Tried to break it

- **Could one lander imitate a rank?** It places whales poorly along its line of sight and sees movement only across it. The random courses keep every position, time window and noise level. They give no rank.
- **Whales close together in direction.** Without CHB, and with pairs at least 15 degrees apart, the score is -0.574 (-0.653 to -0.396).
- **Other animals?** 3 May 2020 and five more days, 22% of the weight, may not be sperm whales. Without them the score is [-0.50 (-0.63 to -0.16)](../experiments/which-animal/README.md), the same.
- **One heavy day.** Without it the score is -0.456 (-0.608 to -0.190).
- **Course seen along one axis only.** When whales surround the lander and the course is well fixed on both axes, the score is -0.437 (-0.638 to 0.114). The sign holds, the interval does not exclude 0.
- **Files of [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060).** Three of its recordings are in this test. Without them, and without CHB, the score is -0.482 (-0.608 to -0.263).
- **A change after the first look.** We removed the days on which the old and new landers recorded side by side, after scoring the first test site with them. That earlier score was -0.371 (-0.517 to -0.250).

## Where it did not show

- Of 27 station-days, 15 score below 0, ten above and two have no usable course. The ten carry 14% of the weight. The heaviest of them, 7 June 2020, scores +0.09 over 43 pair-minutes.
- The weighting by squared group speed was chosen on the 2018-2019 data. There, without weights, the score was -0.100 (-0.27 to 0.06).
- BLE gives almost all of the weight. SAV gives -0.593 on four days, but with an interval from -0.851 to 0.285, and only **-0.189 (-0.694 to 0.856)** with the course taken from other recordings. **It does not support the finding as a second site.** WIL has five pair-minutes. CHB has three, from one recording, and scores the other way (+0.44). Its vertical is doubtful. Without CHB the score is -0.504 (-0.614 to -0.272).
- **[Bahamas, 2002](../experiments/adeon/bahamas-plan.md): unresolved.** Three whales on one course scored -0.185, which random courses reach 43% of the time. The two nearest, 1.3 km apart, were side by side (-0.95). The others, 4 to 5 km apart, were not.
  One way of joining the tracks gave -0.63. We rejected it because it glued two whales together.
- **Two other seas, GPS tags** (24 December 2026, [T-2593](../theories/failed/rank-elsewhere.md)). Tagged whales 0.5 to 5 km apart score -0.02 (-0.13 to +0.15) with a course over two hours and no sound. No clear rank by the planned rule. With a course over one hour, tried after the score, they lean to the side: -0.20 (-0.41 to -0.01), on 22 days. So a difference from this site is not shown. On a rebuild from the ranges of open [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), without weights and with each day counted once, this site and season give -0.297 (-0.542 to -0.029) on 17 days.

## Why it matters for listeners

A whale in a rank hears its neighbours from the side. The strong beam of a usual click points forward ([Møhl et al. 2003](https://doi.org/10.1121/1.1586258)), so neighbours in a rank hear the weaker sound beside it. A whale can keep its place by ear, but the rank alone does not show that it does. It may be the simplest
way for a group to search fresh water without crossing each other's path. The next test is what happens when a gap between neighbours grows or shrinks.
[That test](../theories/failed/gap-keeping.md) asked for one gap shared by all pairs and found no steering to it: per km of gap a whale's approach changed by -0.016 m/s (-0.053 to +0.035) with the distances [corrected](../theories/failed/gap-keeping.md#the-distances-were-wrong), -0.024 (-0.064 to +0.026) as first scored, where keeping a place for 1.5 hours needs +0.185 (T-1999, [#1999](https://github.com/DenisSergeevitch/whales2human/pull/1999)).
Whether a pair keeps a gap of its own is untested.

Surface ranks: H. Whitehead (1989), *Canadian Journal of Zoology* 67. We know this paper from later citations and have not read it. In a short search we found no earlier measurement of ranks at depth.

[Commands](../experiments/README.md#side-by-side-at-depth) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
