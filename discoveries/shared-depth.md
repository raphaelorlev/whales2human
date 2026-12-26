# Whales that hunt together hunt at similar depths, at one site

Sperm whales in a group keep [one course](shared-course.md) while they hunt. **At any one minute they also hunt at similar depths.** This held in the season we had set aside for the test, but [there it may be a matter of range alone](#is-it-only-the-range). In the two seasons before, it is not. A drift towards the depth of its neighbours [failed](group-keeps-course.md) in a third season.

Owner @abarsegov, with a Claude Code agent. [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257), builds on the shared course. The plan came first, but its forecast [looked ahead](#the-forecast-does-not-settle-it), so read that part as exploratory. Four of the seven test deployments met the [entry rule](../experiments/adeon/heading-plan.md#outcome-2026-12-22). Nearly all data come from one of them.

> **Corrected on 2026-12-23, verdict unchanged.** Our programs made whales slightly too near, as @GusevV1987 found. Depths came out a few percent too shallow. With the right range the correlation in one minute is +0.364 (0.165 to 0.796) and not +0.357 (0.152 to 0.794). Whether it is a matter of range in 2019-2020 stays open. The numbers below are as first scored: [all numbers again](../experiments/adeon/range-fix.md). The verdict also stays without the [one echo in five that does not fit](../experiments/adeon/echo-check.md).

> **Corrected on 2026-12-25, planned verdict unchanged.** Nearly all of 2018-2019 comes from a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md), and we had used one vertical for the whole season. With the right ones its likeness beyond strangers at the same range is **+0.32 (0.12 to 0.57)** and not +0.42 (0.20 to 0.65), and in the same minute +0.37 (0.17 to 0.60) and not +0.41 on this lander. [Widened for heavy days](../experiments/day-intervals/README.md) the +0.32 clears 0 (0.04 to 0.66), and with one vote for each stay of several days it touches it (0.00 to 0.69), as published. That season was used for exploring. The planned one, 2019-2020, had another lander and does not change. With every day alike the three seasons give +0.31 (0.15 to 0.47).

> **Its planned test does not pass without the days of other animals, 25 December 2026.** On a few days the clicks were probably those of pilot whales. Without them the likeness in 2019-2020 stays +0.36 (0.15 to 0.88), but with the range taken out it falls from +0.17 (0.04 to 0.50) to +0.07 (-0.01 to 0.29), and the plan asked for this above 0 too. @lemonleks [found it](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8073860693). The other two seasons, and [two more sites](shared-depth-elsewhere.md), keep their likeness without such days. [All numbers](../experiments/which-animal/README.md#depth-in-one-minute-the-second-condition).

> **Checked on 2026-12-25 with the shape and vertical of the recorders by another person, stands.** With those of @lemonleks ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)) the depths of two whales in one minute give +0.35 (0.12 to 0.71) in the planned season, before +0.36. A third of the pair-minutes is lost, mostly because whales come out further away and pass the limit of 3,500 m. On the pair-minutes that both verticals have it is weaker, +0.30 (0.06 to 0.67) where ours gives +0.46 (0.10 to 0.96). Widened for heavy days that interval touches 0 (0.00 to 0.87), where the published one was just clear. [Four tests on depth again](../experiments/upright/README.md).

> **Placed again from the sound on 2026-12-25, verdict unchanged.** A second program placed the whales of 2019-2020 at Blake Escarpment anew, from the same 345 recordings. Depths in the same minute correlate at +0.44 (0.27 to 0.66), widened for the few nights 0.15 to 0.81. With range removed as on this page it is +0.23 (0.09 to 0.47). Beyond strangers at the same range it is +0.13 (-0.09 to 0.33). So [rank](side-by-side.md) and same-minute depth come back on the second program's full set of whales. On pairs both programs have, the depth is +0.26 (0.08 to 0.53) and its widened interval includes 0 (-0.06 to 0.75). Pairs only the second has give +0.52. Whether the shared depth goes beyond range stays open in this season. With all whales placed on bent sound paths, where fewer are near enough to count, the depth in the same minute is +0.26 (0.08 to 0.45), widened -0.03 to 0.57. Without the days marked `other` in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) by @lemonleks it is +0.43, widened 0.03 to 1.20, and with the first positions +0.36, widened -0.04 to 1.25. Both programs start from the recordings in which the first found whales, and share straight sound paths, the depth of the lander and the rules for pairs. No new recordings. @GusevV1987 with Claude Code, [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034), [programs, tables and check](../experiments/adeon/from-sound/README.md).

![Depths of two whales correlate at 0.35 to 0.4 in the same minute and not at all after two hours. Whales in different recordings can be the same animal. Movement towards the neighbours' depth is weak and its intervals mostly include zero.](../experiments/adeon/depth.png)

## Result

A seafloor lander hears each click directly and again after it bounces off the surface. The delay gives the depth. We looked at 2018-2019 first, froze the [plan](../experiments/adeon/vertical-plan.md), code and coefficients, then scored 2019-2020 once.
Before scoring we knew one number about test depths: the median depth difference of a pair, 121 m.

| | 2018-2019, exploratory | 2019-2020, plan fixed first |
| --- | --- | --- |
| Correlation of depths, same minute | +0.40 (0.18 to 0.64) | **+0.36 (0.15 to 0.79)**, 1,818 pair-minutes on 30 station-days |
| Same, without the heaviest day, 15 June 2020 | | +0.21 (0.13 to 0.34) |
| Same minute, after removing what range explains | +0.37 (0.16 to 0.60) | +0.19 (0.04 to 0.54) |
| **Beyond strangers at [the same range](#is-it-only-the-range)** | **+0.42 (0.20 to 0.65)** | **+0.14 (-0.13 to 0.55)**, without 15 June 2020 -0.01 (-0.16 to 0.10) |
| Whales in recordings 2 to 4 hours apart | -0.02 | +0.04 (-0.09 to 0.24) |
| Neighbours' depth and a whale's next two minutes, given its own depth and movement, as planned | +0.08 (-0.01 to 0.15) | +0.13 (0.06 to 0.26), 656 forecasts on 17 station-days |
| Same, with nothing from the future | +0.03 (-0.08 to 0.13) | +0.13 (0.06 to 0.25), 629 forecasts on 16 station-days |
| Error removed from the forecast, planned and then strict | 0.7% (-0.9 to 1.9), 0.0% (-1.6 to 1.3) | 1.7% (0.8 to 3.0), 1.5% (0.9 to 2.6) |
| Neighbours' vertical speed, same test | -0.01 (-0.11 to 0.12) | +0.08 (-0.08 to 0.30) |

Intervals are 95% and resample station-days. **One day, 15 June 2020, supplies about half of the correlation.** [Every whale and minute](../experiments/adeon/vertical-minutes.csv), [every pair](../experiments/adeon/heading-pairs.csv), [every recording](../experiments/adeon/vertical-recordings.csv), [every strict forecast](../experiments/adeon/vertical-forecasts.csv), [checksums of the audio](../experiments/adeon/test-files.csv).

**How long it lasts we cannot say.** Depths in recordings less than an hour apart are alike too (+0.37), and at one to two hours still a little (+0.21), but those can be the same whale heard again. Only within one recording do we know that there are two.

**One prediction failed.** We expected the neighbours' vertical speed to be useless within ±0.2. The interval reaches 0.30, so that question is open.

## Is it only the range?

Whales of a group are often about equally far from the lander. If depth goes with range, for example because deep whales are heard further away, then any two whales at those ranges share a depth. We had removed a parabola in range. @yesetsissenov asked for more: compare with whales from **other days at the same ranges**.
[`same_range.py`](../experiments/adeon/same_range.py) puts two such strangers, from two different days and within 10% of the ranges, in the place of each real pair.

| Season | Real pairs | Strangers at the same ranges | Real minus strangers |
| --- | --- | --- | --- |
| 2017-2018, scored later under [its own plan](group-keeps-course.md) | +0.24 | +0.01 | **+0.23 (0.16 to 0.57)** |
| 2018-2019, exploratory | +0.41 | 0.00 | **+0.42 (0.20 to 0.65)** |
| 2019-2020, the planned test | +0.35 | **+0.21** | +0.14 (-0.13 to 0.55) |
| 2019-2020 without 15 June 2020 | +0.20 | **+0.21** | -0.01 (-0.16 to 0.10) |

**So the planned test does not show a shared depth beyond range.** Without its heaviest day nothing is left. The two other seasons do show one, and there range explains nothing. But one of them was used for exploring, and the other belongs to a pull request that is still open. We do not know why depth goes with range in 2019-2020 only. **These comparisons were made after all three scores**, so a shared depth beyond range still waits for a planned test.

Part of why depth goes with range may be the straight sound paths that all our depths assume. They make [far whales look too shallow](../experiments/adeon/rays.txt), as @abarsegov showed for the [main tide](../theories/current/tide-depth.md). For the same whales and minutes, paths bent by an assumed warm layer give [new positions of 2019-2020](../experiments/adeon/from-sound/README.md) in which strangers at the same range have +0.21 instead of +0.30, and pairs in the same minute +0.34 instead of +0.44. The difference stays (+0.13 both times). The other seasons were placed with straight paths too, so this does not tell why it is so in this one only.
Tables: 2018-2019 [every whale and minute](../experiments/adeon/first-minutes.csv) and [every pair](../experiments/adeon/first-pairs.csv), 2019-2020 as above, 2017-2018 in [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522).

**Is it autumn?** 2019-2020 has almost no days from September to December. With one vote a day the two older seasons are as alike without these months, so [the time of year is not shown to explain it](../theories/failed/depth-by-month.md). Days with five pair-minutes or more leave it undecided ([#2715](https://github.com/DenisSergeevitch/whales2human/pull/2715), exploratory).

## Is it one echo for two whales?

Not for whales at least 20 degrees apart. @NikitaZhidkov asked whether the echo of one whale was paired with the clicks of another, or one whale split into two tracks ([#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370)). That can happen only to pairs close together in direction. By the program's own rule an echo can be lent over at most about 8 degrees in these tables. Pairs at least 20 degrees apart are alike as well, +0.19 (0.03 to 0.42) beyond whales of other days over 2017–2018 and 2019–2020, and +0.23 (0.10 to 0.41) with 2018–2019 added after review. Without the two heaviest days that is +0.06 (−0.04 to 0.16) and +0.17 (0.05 to 0.34). [Shared depth by angle](depth-by-angle.md).

## Every day alike

@cheack with Claude Code · 2026-12-24 · [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) · [Plan](../experiments/depth-equal-days/plan.md), public before the score · Exploratory: all three seasons had been scored with other weights

**Over three seasons a usual day does show a shared depth beyond range: +0.29 (0.13 to 0.44)** on 87 station-days, 65 of them above zero. Without the two heavy days, 10 September 2018 and 15 June 2020, it is +0.28 (0.12 to 0.44). So busy days do not make it. **But the planned season, 2019-2020, still shows nothing by itself.**

| Real pairs less strangers at the same range, one vote a day | Days | Likeness (95%) |
| --- | ---: | ---: |
| 2017-2018 | 24 | +0.43 (0.24 to 0.64) |
| 2018-2019, exploratory | 37 | +0.44 (0.21 to 0.68) |
| 2019-2020, the planned test | 26 | −0.06 (−0.37 to 0.27) |
| **All three** | 87 | **+0.29 (0.13 to 0.44)** |

Depths are repaired for the [range fault](https://github.com/DenisSergeevitch/whales2human/pull/2272). As published they give +0.32 (0.16 to 0.48).

What limits it, all chosen after the score:

- **Without 2018-2019, where the likeness was first found, it is +0.18 (−0.03 to 0.38).** The two other seasons alone do not settle it.
- **2019-2020 is lower than the two older seasons by 0.49 (0.14 to 0.83).** We do not know why. By itself it would miss a true 0.3 in 126 of 200 made-up seasons, so its miss alone proves little.
- About half may belong to the day and not to the minute. On the 44 days with whales in other recordings at the same range, the likeness is +0.43 beyond whales of other days and +0.22 (0.04 to 0.42) beyond those of the same day. [#2370](https://github.com/DenisSergeevitch/whales2human/pull/2370) found the same for pairs far apart in direction.
- Without the eight highest days +0.14 (0.01 to 0.27).
- **Beyond range, with every day alike, 2019-2020 depends on which program placed the whales.** At Blake Escarpment alone, [positions from a second program](../experiments/adeon/from-sound/README.md) give +0.29 (-0.03 to 0.63) on 27 dates, and the ones used here -0.07 (-0.41 to 0.28) on 23. On the 21 dates both have, the second is higher by 0.35 (0.06 to 0.69). Dates with one to nine pair-minutes make part of that: without them it is +0.24 against +0.09. The two agree on the depths of the whales both have, and pairs of such whales show nothing beyond range (+0.03, -0.27 to 0.24, every pair-minute alike). Chosen after the score. @GusevV1987 with Claude Code, [#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034).

Of the 87 days, 70 are from Blake Escarpment, with 5,322 of 5,416 pair-minutes. No new encounters. [Commands and outputs](../experiments/depth-equal-days/README.md).

## The forecast does not settle it

Two readers found faults in our first version.

- **It used the future.** @DenisSergeevitch saw that the range of a whale was fitted over its whole track, the forecast minutes included. [`depth_checks.py`](../experiments/adeon/depth_checks.py) uses only clicks before the forecast. The effect stays in 2019-2020 and
  almost vanishes in 2018-2019 (table). With no change of range at all it is +0.12 (0.05 to 0.24) and +0.04 (-0.05 to 0.12).
- **Whales that ignore each other can produce it.** @palsol simulated whales that share nothing but the feeding depth of the day. Our planned test then gave +0.10 to +0.17 on average, as much as we found.

So we compare with neighbours borrowed from another recording of the same day. They know the depth of the day but not of the moment.

| Partial r in the strict forecast | Real neighbours | Same day, other recording | One-sided p |
| --- | --- | --- | --- |
| 2019-2020, range as a line | +0.12 | +0.04 | 0.051 |
| 2019-2020, constant range | +0.11 | +0.04 | 0.072 |
| 2018-2019, range as a line | +0.04 | -0.02 | 0.23 |

**This does not reach the usual bar.** The depth of whales in recordings up to 1.5 hours earlier does not explain the effect in 2019-2020 (+0.19, 0.10 to 0.33), but in @palsol's simulation that control leaves +0.03 to +0.06 by itself.
**With the ranges of both whales in the forecast** the effect shrinks from +0.13 to +0.07 (0.00 to 0.20), and with their squares to +0.04 (-0.04 to 0.18). @yesetsissenov found the same. Once [echoes that do not fit](../experiments/adeon/echo-check.md) are out, it is no longer detected: +0.03 (-0.04 to 0.11). That interval still allows the earlier value.
By phase of the dive nothing is clear: sinking whales +0.12 (-0.02 to 0.27), level +0.09 (-0.04 to 0.23), rising +0.01 (-0.13 to 0.24). All of these checks were made after the main test.

The simplest reading is one food layer. **This is not evidence that a whale listens.** **The recordings of 2017-2018 then failed to show the drift**: +0.04 (-0.03 to 0.26), p = 0.26 against the same day. The shared depth itself [held there](group-keeps-course.md).

**Food or company?** [T-1401](../theories/current/shared-layer.md) by @katymyk asks this with tags in warm water. Whales taken as companions share a slowly changing depth (+0.36, p = 0.015). For seven pairs taken as apart it is not shown (+0.10, p = 0.30). They are too few to tell, and the four at a measured distance were exposed to sonar.

**Tags have shown one such pair before.** In Norway two whales, sw19_241a and b, dived in step: their depths correlate at +0.50 over 994 minutes ([T-339](../theories/failed/buzz-copy.md#after-scoring-two-whales-diving-in-step)). They are the only Norwegian tag pair with [evidence of being close together](../theories/failed/norway-pair-separation.md). Our whales are not tagged, but there are many pairs.

## A mistake worth sharing

We first asked whether the group's depth *around* the time explains the effect, 1.5 hours before and after. It seemed to explain all of it. The recordings made afterwards contained the same whale at the depth it was swimming to. With earlier recordings only, the answer reversed. Any control that looks at the group should stop at the moment of the forecast.

## Weak points

- **Since then it [held at two more sites](shared-depth-elsewhere.md)** with a measure for whole tracks.
- One site gives most of the data: 1,776 of 1,818 pair-minutes come from BLE, one site in another season. SAV agrees in sign on four days, WIL has too few. CHB has five, from one recording, and its vertical is doubtful. Without CHB the planned forecast gives +0.12 (0.05 to 0.24).
- Four of the 17 station-days of the planned forecast go the other way. The heaviest is 9 June 2020 with 67 forecasts.
- **A wrong range makes false movement.** We first wrote that it only stretches depth. That holds for a constant error. If the range is thought to grow by 1 m/s too much, a level whale 500 m deep and 1,500 m away seems to move at about 0.3 m/s. The forecast effect is about half of that.
- Old and new landers recorded side by side for some days. Those days were dropped before this question was asked.
- Three of our recordings were scored before in [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh, two of them with pairs. (Of its 26 files 15 come from our test landers, but the other 12 are not among our recordings.) Without the three, and without CHB: +0.29 (0.14 to 0.59) and +0.11 (0.04 to 0.22). The strict forecast then gives +0.10 (0.03 to 0.22), and against the same day p = 0.08.
- **Bent sound is not the reason** that whole hunts of one recording look alike in depth at this site, all seasons together ([bent sound](bent-sound.md)). That check was not made minute by minute.

[Commands](../experiments/README.md#shared-depth) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · [Three whales with depth tags in Norway, T-95](../theories/failed/shared-foraging.md)
