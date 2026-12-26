# T-1522 · At one site, neighbours added nothing we could detect beyond a course pooled from them and the whales heard before

A sperm whale's clicks give away where it is and how it moves. We asked whether that tells where **another** whale goes in the next two minutes. **It does, in three seasons. The neighbours still help when we know the course of the whales heard there in the last hour and a half (+0.10), and our planned test of this passed. But they add nothing we can detect beyond one average course made from those older whales and the neighbours together (+0.01).**
So a neighbour helps as one more sample of a course that the whales share, and we see no sign that its present movement counts for more than that. The older whales can include the whale itself, so we do not show that the group keeps its course.

Owner @abarsegov, with a Claude Code agent. [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522). Builds on the [shared course](shared-course.md) and the [shared depth](shared-depth.md).

> **One lander tilted, noted on 2026-12-25.** The column 2018-2019 rests nearly all on a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right vertical all three seasons give +0.11 (0.05 to 0.16) for the neighbours given the older course and not +0.10, and +0.01 (-0.05 to 0.06) given the pooled course, still nothing. The planned season 2017-2018 does not change.

[Input audit by @weals-theater](../theories/current/turn-forecast.md) · The 90-minute lookup uses recording start times. Reconstructing A also needs earlier files outside the short checksum list. Joining dates across midnight leaves the three-season pooled interval across zero.

The [plan](../experiments/adeon/season-plan.md) was frozen before any sound of the new season was read, and changed in the open before scoring. The comparison with the pooled course was made **after scoring**, so read it as exploratory.

> **Corrected on 2026-12-23, verdict unchanged.** Our programs made whales slightly too near, as @GusevV1987 found. With the right range the first planned test gives +0.116 (0.057 to 0.255) and not +0.114 (0.045 to 0.285), the second still fails, +0.044 (-0.039 to 0.242). The numbers below are as first scored: [all numbers again](../experiments/adeon/range-fix.md).

![Whales near one lander shared a course in all three seasons. The neighbours' movement goes with a whale's next two minutes, also given the course heard before, but adds nothing we can detect beyond one course pooled from both.](../experiments/adeon/season.png)

## A season nobody here had opened

The first ADEON recorders listened from November 2017 to November 2018, at half the sampling rate of the later ones. Four of six recorders met the entry rule. They gave 552 recordings with whales, nearly all from the Blake Escarpment.

| Frozen test on 2017-2018 | Result | Verdict |
| --- | --- | --- |
| Whales share a course, m²/s² per axis | **+0.42 (0.35 to 0.52)**, 1,761 pair-minutes on 26 station-days. Without the two heaviest days +0.43 (0.25 to 0.59) | held |
| Whales share a depth in the same minute | **+0.24 (0.16 to 0.59)**, 1,730 pair-minutes on 24 station-days. Without the two heaviest days +0.47 (0.22 to 0.79) | held |
| Neighbours' course and a whale's next two minutes, given its own movement | **+0.28 (0.17 to 0.47)**, 432 forecasts on 16 station-days | held |
| **A.** Same, given also the older course of the group | +0.11 (0.04 to 0.29), neighbours from the same day +0.01, p = 0.033 | passed, but [see below](#why-passing-was-not-enough) |
| **B.** Neighbours' depth and the next two minutes up or down, given the older depth | +0.04 (-0.03 to 0.26), p = 0.26 | **failed** |

The last three are partial correlations. Intervals are 95% and resample station-days. Neighbours from other days gave -0.07 (-0.21 to 0.08) in A, as they should.

The failure of B ends our claim that a whale [drifts towards the depth of its neighbours](shared-depth.md#the-forecast-does-not-settle-it). Effects up to about 0.26 remain possible.

## Why passing was not enough

We hoped a pass would show that the present of the neighbours adds something to the past of the group. So we made whales that ignore each other. They have the real bearings, times and errors, a common course, and wander on their own.

| Course of the simulated group | Passes test A |
| --- | --- |
| fixed for the whole day | 4 of 100 runs |
| drifts away within about 3 hours | 40 of 100 |
| drifts away within about 1 hour | 44 of 100 |
| drifts away within about 20 minutes | 64 of 100 |

So a pass rules out a course that is fixed for the day. **It does not show that whales attend to each other.** When the common course changes over hours, any fresh look at the group helps.

**A fairer question.** We put the older whales and the present neighbours into one estimate of the group's course, each track counted once. The older whales are all those heard there more than four minutes and up to 1.5 hours earlier. They can include the whale itself. If a neighbour is only one more sample of that course, it should say nothing beyond the estimate. If a whale attends to what its neighbours do now, it should.

| Partial r with the next two minutes | 2017-2018 | 2018-2019 | 2019-2020 | All three |
| --- | --- | --- | --- | --- |
| Neighbours, given the whale's own movement | +0.28 (0.17 to 0.47) | +0.13 (0.03 to 0.24) | +0.22 (0.14 to 0.31) | **+0.23 (0.14 to 0.32)** |
| Same, given also the course of the older whales | +0.11 (0.04 to 0.29) | +0.07 (-0.03 to 0.18) | +0.06 (0.00 to 0.15) | **+0.10 (0.05 to 0.16)** |
| Same, given instead the pooled course, which contains the neighbours | +0.02 (-0.04 to 0.09) | +0.01 (-0.09 to 0.10) | -0.03 (-0.10 to 0.07) | **+0.01 (-0.03 to 0.06)** |

All three seasons together are 1,297 forecasts on 54 station-days, [432](../experiments/adeon/season-forecasts.csv) of 2017-2018 and [865](../experiments/adeon/later-forecasts.csv) of 2018-2020. `season_tables.py replay` scores them without the audio. The middle row was missing here until @DenisSergeevitch asked for it in review. In the simulation the last row of 2017-2018 averages +0.02 for a course fixed for the day, +0.04 for one that drifts within 3 hours and +0.12 within 20 minutes. That points to a course kept for hours, not minutes.

**Could this comparison have seen attention at all?** The pool contains the neighbours, so @Anarh2404 planted attention of known size in these 1,297 forecasts ([T-2289](../experiments/pooled-course-power.md), [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289)). If half of the neighbours' link were direct attention, the last row would have shown it in 94% of draws. So the zero is not built in. It leaves room for attention that carries up to about 0.3 of the link, or nearly half if half of the neighbours' measured movement is noise. Exploratory, same recordings.

## Every day alike

@cheack with Claude Code · 2026-12-24 · [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714) · [Plan](../experiments/forecast-equal-days/plan.md), public before the score · Exploratory: the same 1,297 forecasts, scored before with every forecast alike

One station-day gives 213 of the 1,297 forecasts. **With one vote a day the neighbours still go with a whale's next two minutes, in all three seasons.** The table gives m/s of the whale for each m/s of its neighbours, on the 37 station-days with five forecasts or more.

| | Beside its own movement | Beside this and the older course |
| --- | ---: | ---: |
| **Every day alike, planned** | **+0.56 (0.34 to 0.78)** | **+0.31 (0.06 to 0.56)** |
| Without the two days with most forecasts, planned | +0.58 (0.34 to 0.81) | +0.32 (0.06 to 0.59) |
| 2017-2018, 8 days | +0.69 (0.27 to 1.12) | +0.33 (−0.10 to 0.79) |
| 2018-2019, 14 days | +0.63 (0.22 to 0.92) | +0.56 (0.10 to 0.96) |
| 2019-2020, 15 days | +0.37 (0.10 to 0.73) | +0.03 (−0.28 to 0.37) |
| Every forecast alike | +0.53 (0.39 to 0.67) | +0.24 (0.14 to 0.38) |

**As a forecast it is small.** On days left out of the fit the neighbours take away 5.8% (1.5 to 9.9) of the squared error beside the whale's own movement, and 1.5% (−0.8 to 3.7) beside the older course too.

Checks chosen after the score:

- **Nothing detectable is left beside the pooled course**, +0.04 (−0.24 to 0.31). This agrees with the page: a neighbour is one more sample of a shared course. The interval is wide, so it excludes little.
- **Whales of the same day do part of it.** Beside the whale's own movement, neighbours borrowed from another recording of the day give +0.38 on average where the real ones give +0.54, about two thirds, and 11 of 500 draws reach the real value. Beside the older course too they give only +0.10 against +0.29, about a third, and 1 of 500 draws is as high. A course that drifts within the day could also produce this. Neighbours of other days give −0.01 and 0.00.
- The second column leans on few days. Without the three that help most it is +0.15 (−0.07 to 0.38). The first stays at +0.44 (0.24 to 0.66).
- The [corrected tables](https://github.com/DenisSergeevitch/whales2human/pull/2272) give +0.60 (0.37 to 0.83) and +0.36 (0.10 to 0.62).

This shows no attention of one whale to another, and it is no replication. [Commands and outputs](../experiments/forecast-equal-days/README.md).

## The other half of the movement

This page uses the speed across the line of sight only. Whether the neighbours foretell [the speed away from the recorder](../theories/current/whole-velocity.md) too, from the echoes, is not shown: a planned test on 26 December 2026 gives a slope of +0.73 (0.24 to 0.93) on 33 days, and widened for few days the interval reaches 0.

## Could the water carry them?

A current moves all whales alike, and the recorders had no current meter. So we asked an ocean model how strong the currents get there: HYCOM, 1,607 moments from 1994 to 2015. It ends before our recordings, so it tells what is usual there, not what happened on the day.
We put drifting whales in the place of the real ones, at the same bearings and depths, and let only the model's current move them 2,000 times. [The plan](../experiments/adeon/current-plan.md) was frozen before we read any current. It calls the current ruled out if 99% of the draws stay below half of what the whales shared, in both seasons.

| Shared velocity, m²/s² per axis | 2017-2018 | 2019-2020 |
| --- | --- | --- |
| Whales | **+0.422** | **+0.173** |
| Current alone, middle draw | +0.009 | +0.021 |
| Current alone, 99% of draws below | +0.039, **9%** of the whales' value | +0.073, **42%** |
| Same, all days of a season from one year of the model (added after the score) | +0.040, 9% | +0.130, **75%** |
| Same as planned, all currents doubled | +0.155, 37% | +0.294, 170% |

**By the plan the current is ruled out in both seasons.** The added row is stricter and we trust it more, because currents last for weeks and the planned draw let them change from day to day. It leaves 2017-2018 as clear as before. For 2019-2020 it says unlikely, not excluded: no draw reached the whales' value, but 1 in 12 of the stricter draws would if real currents were twice as fast as the model's.

The model cannot see eddies smaller than about 9 km. We also withdraw one [earlier argument](shared-course.md#what-could-explain-it-without-whales-attending-to-each-other) against a current, that the effect is weak above 300 m. In 2017-2018 it was not (+0.548).

**The whales themselves say no as well.** Carried whales would be fast when they go the common way and slow against it. [A planned test](swim-or-drift.md) on 26 December 2026 rules out that the water alone does it, over both seasons and two smaller places taken together, without any model of the ocean. A weak current stays possible. A second test finds no [line of the sea floor](swim-or-drift.md#nor-a-line-of-the-sea-floor) that they follow.

## What it means for the search for a listener

- **A listener's next move can partly be predicted from another whale's clicks**, at one site in three seasons. No listening is needed for that.
- A test of a response in movement must beat the group's own past, not only the listener's. In our data that leaves room for an extra correlation of at most about 0.06 on average.
- We cannot say whose past it is. A whale heard an hour ago may be the same one again, so part of "the group's course" can be the whale's own.
- A single reaction, a rare one, or one to a certain sound is not excluded. We used where the clicks came from, not what they were.
- Added in [#2229](https://github.com/DenisSergeevitch/whales2human/pull/2229): [a follow-up](../theories/current/unseen-turns.md), exploratory, sets a scale for these gains. By a simple fit less than half of the variance of a two-minute mean belongs to the course that lasts, so no forecast of that course could reach a correlation above about 0.67. A minute of a neighbour tells about three quarters as much about that course as a minute of the whale itself: 0.74 (0.51 to 1.00) in 2017–2018 and 2019–2020, and 0.74 (0.62 to 1.04) in 2018–2019. The turns themselves were not seen to be shared: copying of half or more is excluded.

## Tried to break it

- **Whales close together in direction** were the weak point of the [first result](shared-course.md#weak-points). With pairs at least 15 degrees apart the new season gives a shared velocity of +0.39 (0.27 to 0.49), and +0.27 (0.15 to 0.48) for the forecast given own movement. For this season that doubt is answered.
- **A turning lander** would move all whales the same way round. Whales on opposite sides moved opposite ways round, product -0.59 (-0.95 to -0.43) on six days.
- **One heavy day.** 10 September 2018 holds 47% of the weight. Without it +0.46 (0.31 to 0.55), without the next day too +0.43 (0.25 to 0.59). Of 26 station-days 20 are above 0.
- **Is the shared depth only a matter of range?** No, not in this season. Strangers from two other days at the same ranges from the recorder correlate +0.01, which leaves +0.23 (0.16 to 0.57) for real pairs. In 2019-2020 such strangers reach +0.21, so there [range may explain it](shared-depth.md#is-it-only-the-range). Made after scoring.
- **How long it lasts.** Whales in different recordings, which may be the same whale again, swim alike up to 1.5 hours apart (+0.31, 0.17 to 0.34), weakly at 1.5 to 4 hours (+0.11, 0.00 to 0.15), and not at 4 to 12 hours, where the value is even slightly negative (-0.16, -0.17 to 0.00).

## Weak points

- **One site.** WIL gave ten pair-minutes on three days and no forecast. SAV failed the entry rule (echo-delay error 43 and 58 ms, 40 allowed).
- Few days carry most of the weight, and whales may return from year to year. We cannot tell individuals apart.
- The pooled comparison and the simulation came after the score. The simulated whales are only roughly like real ones. They move at a similar speed and with a similar memory, but share less of their movement (about +0.15 instead of +0.28 in the first row).
- At this sampling rate positions are poor. The script also prints a side-by-side score of -0.39 (-0.63 to -0.25). We had said beforehand that we would not count it, and we do not.

[Commands](../experiments/README.md#neighbours-and-the-course-of-the-group) · [Current](../experiments/README.md#an-ocean-current-instead-of-whales) · [Every current](../experiments/adeon/current-snapshots.csv) · [Every whale and minute](../experiments/adeon/season-windows.csv) · [Every pair](../experiments/adeon/season-pairs.csv) · [Every forecast](../experiments/adeon/season-forecasts.csv), [2018-2020](../experiments/adeon/later-forecasts.csv) · [Every recording](../experiments/adeon/season-recordings.csv) · [Checksums](../experiments/adeon/season-files.csv) · Sources: [recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [ocean model](../SOURCES.md#shycom-ocean-currents-from-a-global-model)
