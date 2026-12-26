# One lander leaned another way in autumn, twice, and we had not noticed

**AMAR384 at Blake Escarpment tilted by nine to ten degrees between late August and late October 2019, and by eight more on 5 November. We used one vertical for its whole season, so every depth of these whales was off. With the right verticals no planned verdict of ours changes. One of another study does: in #2725 the forecast of depth goes from "stands" to "weakened". And for the first time a second lander confirms our depths: half of the whales lie within 12 m of each other, or 15 m with the water depth that the archive lists for it.**

T-2968 · [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). Correction of our own work by @abarsegov, with a Claude Code agent, on 2026-12-24. The change came out of a search after the fact, not out of a plan. @lemonleks, @solucas1, @antonakulov and @DenisSergeevitch have run parts of it again with programs of their own.

> **Corrected on 2026-12-25: four stands, not three.** @lemonleks [found](https://github.com/DenisSergeevitch/whales2human/pull/2986) the last one, from 5 November 2019. We had missed it, and both of our judges agree with them. It touches 44 of 862 recordings with whales. All numbers below are new, by a [plan](../lander-moved/plan-november.md) written before they were known. No verdict of ours changed between three stands and four ([outputs with three](../lander-moved/scores/three)), but one of [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725) did. We had expected that few numbers move by more than 0.02. More did: three rows of our own table by 0.03, the scores of #2714 and #2715 by 0.03 to 0.06, and cuts with few pairs by up to 0.13.

![Two plots of whale depth by one lander against depth by the other, to 4 November. With one vertical for the season the points scatter around the diagonal, with the vertical of its own weeks they lie on it.](../lander-moved/depth-by-two.png)

> **Corrected again on 2026-12-25, after three reviews.** @solucas1, @antonakulov and @DenisSergeevitch found that a verdict of #2725 changes and was missing here, that `waits.py` had not been run again, that both landers had the same water depth, and that one planned number was quoted as first scored. All of it is put right below.

## How it came up

AMAR384 and AMAR705 stood side by side from 28 October to 16 November 2019, 89 m apart by the positions in the archive. **The clicks of whales say 281 m (273 to 296)** ([two landers](https://github.com/abarsegov/whales2human/tree/claude/two-landers/experiments/two-landers), 26 December), and @eugeneasib had found 261 to 295 m before us ([#3414](https://github.com/DenisSergeevitch/whales2human/pull/3414)). Nothing on this page uses the way between them. We looked for the same whales on both, by the pattern of their clicks. Whales within 4 km of both landers:

| Days | Vertical of AMAR384 | Whales | Half of them within | More than 100 m apart | The same with 900 m of water over AMAR705 |
| --- | --- | ---: | ---: | ---: | --- |
| 28 October to 4 November | One for the season, as published | 116 | 48 m | 16% | 56 m, 18% |
| | **That of these days, from its own echoes** | 135 | **12 m** | **4%** | **15 m, 5%** |
| From 5 November | One for the season | 6 | 164 m | 67% | 155 m, 67% |
| | That of 28 October | 7 | 84 m | 43% | 88 m, 43% |
| | That of these days, from AMAR705 | 17 | 13 m | 0% | 30 m, 6% |

Our tracks have 868 m of water over both landers. The archive lists 900 m for AMAR705, so both readings are here. [More on this below](#how-deep-is-the-water).

To 4 November the new vertical knows nothing of AMAR705, so the second lander is a fair judge ([output](../lander-moved/both.txt)). All 75 recordings of AMAR384 compared here also served to find that vertical, and an error in the path of sound that both landers share would not show. **From 5 November it comes from AMAR705 itself**, since our own way through the echoes missed the step. There the test is to fit it on some days and judge it on the others: half of the whales within 11 and 22 m ([output](../lander-moved/second.txt)). With whales at any distance 10% are more than 100 m apart to 4 November, before 33%.

## Three clues agree

- **Echoes.** The direct sound of a click and its echo from the surface lie in one upright plane, and the delay foretells the height of the echo. The best date for one step lies between 26 August and 3 October 2019: 9.0 degrees, gain 204. With the days in random order, and every step tried each time, the largest of 40 gains is 86 ([output](../lander-moved/step.txt)). Plane and delay, each alone, show the change too.
- **The horizon.** No whale is below the sea floor. With the vertical of the first months 18% to 48% of the sounds from 28 October on would come from there, with that of its own days 0.3% to 5%. **From 5 November the vertical of 28 October puts 8.0% there and the new one 0.3%**, better in 33 recordings and worse in none. This clue uses neither echoes nor AMAR705 ([output](../lander-moved/horizon.txt)).
- **The second lander**, see above.

| Stand | Days | From the published vertical | From the stand before |
| --- | ---: | ---: | ---: |
| To 25 September 2019 | 78 | 4.9 degrees | |
| 3 to 23 October 2019 | 6 | 1.2 degrees | 6.1 |
| 28 October to 4 November 2019 | 8 | 4.9 degrees | 3.8 |
| From 5 November 2019 | 6 | 11.7 degrees | 7.8, +- 0.7 |

**In October we cannot tell one step from several.** The clues differ from day to day ([blocks](../lander-moved/blocks.txt)), and on the 3rd and 4th the first vertical still puts fewer sounds below the horizon than the second or the third. We do not know the cause either. The array kept its shape, so the whole lander tilted. **A turn about the upright axis would not show in any of these clues.** It matters for a comparison of courses across the season, not for whales heard together.

**Added on 26 December 2026: it hardly turned, and 28 October is not the date of a step.** @eugeneasib took the track of the research ship that worked there on 27 and 28 October. The north that ships had given until 3 October still points to it within 5 degrees on both days ([#3429](https://github.com/DenisSergeevitch/whales2human/pull/3429)), and within one degree in two recordings of that afternoon ([#3422](https://github.com/DenisSergeevitch/whales2human/pull/3422)). On the morning of the 28th the lean of early October fits the ship slightly better than ours for "from 28 October". **That does not touch our depths.** After 23 October we have next to no whales until 15:06 UTC on the 28th, so the third stand is used from that afternoon on. There the clues disagree ([recording by recording](../lander-moved/hours.txt)): at 15:26, 16:06 and 16:26 the lean of early October puts 19%, 31% and 13% of the sounds below the horizon and the third stand 1%, 9% and 4%, but the echoes at 16:06 and 16:26 speak for early October, and from 17:06 on for the third. So the second lean came between 23 October and the afternoon of the 28th, and we cannot say when.

**Corrected on 26 December 2026: bearings jumped on 5 November.** Our program measures a bearing from one axis of the instrument, and from another once the vertical comes within 26 degrees of the first. From 5 November it did, so 232 of 4,270 whales of AMAR384 had bearings 75 degrees off against those before. No depth or distance is touched. All programs that compare places or courses between days were run again, with one zero for all stands. No verdict changes. In the table three numbers move by 0.01, all from the first seasons and without a vote. The outputs and tables from before are in revision `7db71c20e8e`, and `follow.py --jump` makes them again. `scores/three`, `scores/other-shape` and `scores/listed-depths` were not run again.

**Tried and not used:** to fit the vertical to the echoes, follow the whales again and fit again until it stands still. In the last week that comes near the right one. In the eight days before, it walks away from it.

## Every number again

[Programs of the repository](../lander-moved/rescore.sh), run on the tracks before and after ([outputs](../lander-moved/scores)). Only AMAR384 changes, so results of other landers stay as they are. Followed again are the 862 recordings in which we had found a whale. Of the 999 others 17 would now have 36 whales, beside 4,270. They are left out ([output](../lander-moved/follow.txt)). Rows with "AMAR384" rest on this lander alone, the others mix it with those that stood still.

| Page | Measure | One vertical, as published | **Four verticals** | Shape and leans of @lemonleks |
| --- | --- | --- | --- | --- |
| [Shared depth elsewhere](../../discoveries/shared-depth-elsewhere.md) | Two whales of one recording, Blake Escarpment | +0.44 (0.38 to 0.52) | **+0.47 (0.40 to 0.56)** | +0.50 (0.44 to 0.58) |
| [Shared hour](../../discoveries/shared-hour.md) | Depth of a later whale, first seasons | +0.30 (0.17 to 0.42) | **+0.36 (0.26 to 0.46)**, held | +0.37 (0.24 to 0.50) |
|  | The same, less day and strangers | +0.21 (0.11 to 0.32) | +0.27 (0.18 to 0.37), held | +0.29 (0.17 to 0.40) |
|  | The same, planned test | +0.29 (0.22 to 0.43) | the same, held | the same |
|  | The same, part of the error taken off, all / waits of 12 minutes or more | 12% (7 to 18) / 2% (-4 to 17) | 13% (6 to 19) / **0% (-7 to 18)** | 13% (6 to 20) / 0% (-7 to 18) |
|  | Beside the own past, 5 min ahead, part of the error | 7% (3 to 12) | 6% (3 to 9) | 6% (2 to 10) |
|  | Up and down together, AMAR384 | +0.12 (0.00 to 0.29) | **+0.16 (0.08 to 0.27)**, now as in the planned test on other landers, +0.15 (0.06 to 0.30) | +0.13 (0.05 to 0.22) |
|  | The same less whales of other recordings within 1.5 hours | +0.02 (-0.05 to 0.08) | +0.09 (0.02 to 0.17), but see below | +0.07 (0.01 to 0.14) |
| [A forecast that looks only back](../../discoveries/shared-hour.md#a-forecast-that-looks-only-back) | Squared error, course: all / far whales | -13.4 / -8.3% | -13.1 / **-11.2%** (far: -15.5 to -6.8) | -13.0 / -13.0% |
|  | Depth | -17.9 / -2.7% | -18.1 / **-8.7%** (far: -14.0 to -1.2), but see below | -18.0 / -8.4% |
|  | Down or up | -4.5 / -1.5% | -4.3 / -1.4% (far: -4.2 to -0.3) | -5.2 / -1.5% |
|  | Pace | -15.4 / -6.1% | -16.0 / -6.7% (far: -12.9 to -1.5) | -16.1 / -6.4% |
| [How far](../../discoveries/shared-reach.md) | Far whales, all three seasons: course / pace | +0.70 / +0.30 | +0.68 (0.32 to 1.11) / +0.27 (0.14 to 0.44) | +0.75 / +0.25 |
| [Opposite ways](../../discoveries/opposite-ways.md) | Depth on opposite ways, all three seasons | +0.49 (0.26 to 0.74) | +0.54 (0.32 to 0.78) | +0.49 (0.30 to 0.71) |
| [Depth by distance](../../theories/failed/depth-by-distance.md) | Near pairs less far pairs, first seasons | +0.52 (0.36 to 0.67) | +0.40 (0.23 to 0.55), held | +0.30 (0.13 to 0.48) |
|  | The same, planned test | +0.08 (-0.10 to 0.52) | the same, not confirmed | the same |
| [Newcomers](../../theories/failed/newcomer-depth.md) | Slope on the depth of the hunters, first seasons only. The planned test on other landers, +0.17 (-0.11 to 0.51), did not confirm it and does not change | +0.50 (0.21 to 0.69) | +0.54 (0.22 to 0.73), held | +0.46 (0.10 to 0.67) |
| [Shared depth](../../discoveries/shared-depth.md) | Same minute, AMAR384 | +0.41 (0.20 to 0.65) | **+0.37 (0.17 to 0.60)** | +0.40 (0.23 to 0.58) |
|  | The same less strangers at the same range, 2018-2019 | +0.41 (0.21 to 0.64) | **+0.32 (0.12 to 0.57)** | +0.32 (0.16 to 0.50) |
| [Shared course](../../discoveries/shared-course.md) | Common velocity, AMAR384 | +0.159 (0.075 to 0.277) | +0.201 (0.125 to 0.287) | +0.161 (0.118 to 0.212) |
|  | Forecast of the next two minutes, AMAR384 | +5% (1 to 9) | +4% (0 to 7) | +2% (-1 to 6), **reaches 0** |
| [Group course](../../discoveries/group-keeps-course.md) | Neighbours, given the older course, all seasons | +0.10 (0.05 to 0.16) | +0.11 (0.05 to 0.16) | +0.11 (0.07 to 0.16) |
|  | The same, given the pooled course | +0.02 (-0.03 to 0.07) | +0.01 (-0.05 to 0.06), still nothing | +0.03 (-0.01 to 0.07) |
| [Side by side](../../discoveries/side-by-side.md) | Everyone in the recording, AMAR384 | -0.23 (-0.43 to -0.04) | -0.18 (-0.35 to -0.02) | -0.18 (-0.32 to 0.01), **reaches 0** |
| [Whales of other days at the same place](../../discoveries/shared-reach.md#depth-for-the-record) | Depth of a pair less that of such strangers, 2018-2019 | +0.38 (0.19 to 0.57) | **+0.25 (0.06 to 0.48)** | +0.18 (0.01 to 0.37) |
| [Tide and depth](../../theories/current/tide-depth.md) | Swing with the main tide, AMAR384 | +54 m (14 to 95) | +46 m (8 to 85) | +19 m (-19 to 57), **reaches 0** |
| [Dives in step](../../theories/failed/dive-in-step.md) | Extra descents for 100 whales, AMAR384 | +0.1 (-3.2 to 3.6) | -3.5 (-7.3 to 1.0), still none | -4.1 (-7.5 to -0.2), **fewer than by chance** |

The planned tests of course, side by side and same minute used later seasons without this lander. They do not change. The pace of clicks needs no vertical, but following the whales again gives other whales on AMAR384, 1,612 with a pace, before 1,468. So the numbers for pace move a little too. The [forecast table](https://github.com/DenisSergeevitch/whales2human/pull/2331) learns from this lander: with the new tracks another whale takes 19.5% (3 to 36) off the error of the depth in the test, before 21% (7 to 35). Beside the own past it adds 1.5% (-0.1 to 3.1), before 1.4% (0.5 to 2.4), so that one now touches 0 ([output](../lander-moved/scores/after/forecast-table.txt)).

## Whose vertical is right?

The last column takes the shape of the array and the four leans that @lemonleks measured in #2986, on the same clicks. It is a second look with no vote. The same two judges, for both of us ([program](../lander-moved/other_shape.py), [output](../lander-moved/other-shape.txt)):

| Stand | Recordings | Below the horizon: ours / theirs | Half of the whales within, on two landers: ours / theirs |
| --- | ---: | ---: | ---: |
| To 25 September 2019 | 1,366 | 2.2 / 2.3% | no second lander |
| 3 to 23 October | 174 | **2.9** / 5.2% | no second lander |
| 28 October to 4 November | 239 | 3.2 / **1.8%** | **12** / 36 m |
| From 5 November | 80 | 0.3 / 0.1% | 13 / 11 m, theirs without any help of the second lander |

**For the months to September, two thirds of the recordings with whales, neither judge can choose.** So where the two columns part, the number is not settled. That holds for four rows of the exploring season: the swing with the tide, side by side, the forecast of two minutes and dives in step. None of them is a planned test. The likeness in depth, up and down together, and the forecasts of course, depth and pace that look back stand with either.

## The forecast of depth is no firmer for its -9%

@solucas1 [found](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8067761641) that this table was missing here, and ran it. We got the same numbers, with three stands. Its weights are learned in 2018-2019, mostly on this lander. The one for the depth of far whales goes from 0.05 to 0.21 and rests on few days: without 3 October 2019, when the clues differ from day to day, it is 0.14 and -6.7% (-10.5 to -1.4) is left ([output](../lander-moved/scores/after/forecast-without-3-october.txt), `review.py` on the table without that day). Against each deployment's own average and the hour of the day, only 2.2% (-2.1 to 9.0) is taken off the error. That is the rule of #2725, [run again by @solucas1](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8074640512), and we get the same. We then looked for other programs of ours that read the same table and found three. No verdict of theirs changes ([outputs](../lander-moved/scores/after), names with `three-seasons` and `forecast`).

## Studies of others that read our tables

Our first list had left them out, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2968#pullrequestreview-6508772128). [`again.py`](../lander-moved/again.py) runs their programs on the corrected tables ([outputs](../lander-moved/scores/after/again)). **One verdict changes.** @solucas1 [reported it](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8074640512), @DenisSergeevitch found the same: in #2725 the forecast of depth must keep half of its gain against each deployment's own average. It kept 53% and now keeps 48%, so "stands" becomes "weakened". The number hardly moved, it had stood on the edge. The sentence in the README stands by their plan, since course and pace do. The others keep their verdict. With three stands we had written that the likeness of 2018-2019 by itself is weaker than it looked, at the edge of 0 in #2716. With four it is +0.32 where +0.42 was published, and clear of 0 there.

| Study | Measure | As published | **Four verticals** | Shape and leans of @lemonleks |
| --- | --- | --- | --- | --- |
| [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713) by @cheack, every day alike | Depth beyond strangers, all three seasons, planned | +0.29 (0.13 to 0.44), 87 days | +0.31 (0.15 to 0.47), 91 days | +0.31 (0.16 to 0.46), 94 days |
| | 2018-2019 alone | +0.44 (0.21 to 0.68) | +0.47 (0.24 to 0.71) | +0.45 (0.24 to 0.67) |
| [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714), every day alike | Neighbours' movement, given the own, planned | +0.56 (0.34 to 0.78) | +0.53 (0.30 to 0.76) | +0.56 (0.36 to 0.76) |
| | Given the older course too | +0.31 (0.06 to 0.56) | +0.28 (0.05 to 0.52) | +0.30 (0.11 to 0.51) |
| [#2715](https://github.com/DenisSergeevitch/whales2human/pull/2715), by month | Depth, late less early months | -0.13 (-0.45 to 0.18) | -0.19 (-0.52 to 0.12), still not shown | -0.18 (-0.49 to 0.12) |
| [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716), widened for heavy days | Depth beyond strangers, 2018-2019 | (0.10 to 0.75) | (0.04 to 0.66) | (0.10 to 0.58) |
| | Neighbours' movement, given the older course | (0.03 to 0.18) | the same | (0.06 to 0.17) |
| [#2718](https://github.com/DenisSergeevitch/whales2human/pull/2718), a stay of several days has one vote | Depth beyond strangers, 2018-2019 | (-0.01 to 0.69), on the line | (0.00 to 0.69), on the line | (0.08 to 0.60) |
| | Neighbours' movement, given the older course, every day alike | (0.00 to 0.66), on the line | (-0.02 to 0.61), on the line | (0.04 to 0.57) |
| [#2725](https://github.com/DenisSergeevitch/whales2human/pull/2725) by @solucas1, forecast against each deployment's own average and the hour | Depth, planned | 9.6% (1.7 to 19.7), 53% of the gain is left | **8.9% (0.9 to 19.1), 48% is left: weakened** | 8.5% (-0.8 to 19.3), 46%: undecided |
| | Course / pace, planned | 13.2 / 16.6%, both stand | 13.0% (8.8 to 16.4) / 17.2% (9.3 to 26.7), both stand | 13.0 / 17.2%, both stand |
| | Depth, far whales only, no vote | 1.5% (-0.2 to 4.2) | 2.2% (-2.1 to 9.0) | 2.6% (-2.4 to 10.1) |
| [#1760](https://github.com/DenisSergeevitch/whales2human/pull/1760) by @AndreyBobrov, newcomers | Odds that a whale leaves after a nearer newcomer, first season | 1.52 (0.96 to 2.68) | 0.94 (0.69 to 1.25). The verdict rests on the second season and stays | 0.90 (0.59 to 1.27) |

The interval of #2716 for 2018-2019 and ours (0.12 to 0.57) differ because theirs is widened for days of unlike weight.

The shared course of #2725 comes from other landers and does not change. **Not run again:** [#2289](https://github.com/DenisSergeevitch/whales2human/pull/2289) of @Anarh2404 stops by design if the published rows do not come back, and with these tables they do not. The [tide by pressure](../../theories/current/tide-by-pressure.md) of @NikitaZhidkov needs tide data from outside. Audits of our published tables, such as [turn-audit](../turn-audit), are about those tables and stay as they are.

## Other checks

**Other choices of the vertical, looked at with three stands.** With two, or with verticals from the horizon alone, two whales of one recording of AMAR384 gave +0.52 and +0.46, with our three +0.51. Published +0.42.

**One new difference is not a finding.** In 2018 to 2019 whales of one recording now go up and down more alike than whales of the same hour. The other seasons do not agree: +0.09 (0.00 to 0.30) in 2017 to 2018 and **-0.14 (-0.35 to -0.02)** in 2019 to 2020. All three together give +0.04 (-0.02 to 0.10), and the likeness is as high three minutes apart as in the same minute ([output](../lander-moved/moment.txt)). So it still belongs to the [hour and not to the moment](../../discoveries/shared-hour.md). Looked at after the correction, on seasons we had all seen.

## Other landers

The same search on the eleven others finds no step beyond chance ([output](../lander-moved/others.txt)). AMAR705 stands best, its best step is 1.9 degrees. AMAR532 at Wilmington comes close to chance's limit: 8.8 degrees between January and April 2020, gain 43 against 45. Four landers have so few days that a tilt could hide. So their depths are less sure than those of AMAR384 now.

## How deep is the water?

Our programs take one depth for each site. The archive lists one for each lander. At ten of the twelve they differ by 4 m or less, at AMAR679 by 24 m. **At AMAR705 it lists 900 m where we used 868.** AMAR508 stood 28 m from the same place and is listed at 867 m, so one of the two entries is off. **The sound speaks for one depth under both landers,** as in our tracks.

- **By the sound itself** the water over AMAR705 is 862 m deep (853 to 867) and over AMAR384 853 m (845 to 861), nine metres less and not 32. But the same measure gives 893 m for AMAR508, so it can be wrong by 26 m. In layered water it should also read 15 to 30 m too low, since [bent sound](../lander-moved/shallow.txt) arrives too steep. So it leaves both 868 and 900 m open ([program](../lander-moved/water.py), [output](../lander-moved/water.txt)).
- **Measured apart by @GusevV1987** ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8075951970)), with programs of their own and in 55 pairs of recordings to 4 November, AMAR705 stands 5 m deeper than AMAR384 (-3 to 14), or -5 to 11 m with other array shapes. 32 m came up in no draw. The bend of the sound is the same for both, so it does not spoil the difference. Which depth is right for both stays open.
- **The vertical from 5 November** does not depend on it: with 900 m it comes out the same to a tenth of a degree ([output](../lander-moved/second.txt)).
- **All planned tests again with the listed depths** ([program](../lander-moved/planned.sh), [as listed](../lander-moved/scores/listed-depths), [as used](../lander-moved/scores/after), names with `planned`). No verdict that stands today changes.

| Planned test | 868 m and the like, as used | As listed |
| --- | --- | --- |
| Depth in the same minute, 2019-2020 | +0.36 (0.16 to 0.80) | +0.37 (0.18 to 0.78) |
| Going up and down together | +0.15 (0.06 to 0.30) | +0.16 (0.06 to 0.32) |
| Depth of a later whale | +0.29 (0.23 to 0.42) | +0.28 (0.22 to 0.39) |
| The same, less day and strangers | +0.29 (0.22 to 0.43) | +0.26 (0.19 to 0.39) |
| Depth on opposite ways | +0.59 (0.20 to 0.98) | +0.56 (0.20 to 0.94) |
| Common velocity | +0.201 (0.076 to 0.308) | +0.244 (0.096 to 0.361) |
| Side by side | -0.47 (-0.58 to -0.25) | -0.47 (-0.59 to -0.20) |

**Four numbers do lean on it, none of them a standing verdict.** The forecast of depth that looks only back takes 13% (5 to 20) off the error and not 18%, since a wrong water depth moves a whole season. For far whales it is 6.0% (-11.4 to +1.8 as a change of the error) and reaches 0. Against each deployment's own average, where such a shift drops out, 9.9% (2.0 to 19.6) is left, 72% of the gain, so there #2725 would say "stands". The forecast of course for two minutes touches 0, which [counts as not confirmed](heading-plan.md) for another reason already, and so does the difference in pace between same and opposite ways, which was [withdrawn](../../discoveries/opposite-ways.md).

## What it does not mend

- **Wilmington.** There the water by sound is 339 to 421 m deep where 456 to 464 is listed. Bent sound explains part of it: in summer water of this depth we would measure 434 to 455 m. For AMAR379, with 339 m, the reason is open. So depths at this site are less sure than we have said, and most of them too shallow.
  **Its shared depth still holds.** [T-2559](../../discoveries/shared-depth-elsewhere.md), planned on Savannah Deep and Wilmington together, was +0.43 (0.27 to 0.58). With the listed water depths it is +0.40 (0.23 to 0.55), with those by sound +0.41 (0.27 to 0.55), and with all heights shrunk until the echoes fit +0.33 (0.15 to 0.51). Less strangers at the spot it stays above 0 each time. Wilmington alone, which was no planned test, reaches 0 in the last version: +0.23 (-0.01 to 0.47). Made after the score ([program](../lander-moved/shallow.py), [output](../lander-moved/shallow.txt)).

- [One echo in five does not fit](echo-check.md). The misfits hardly change: 14% to September, 26% in October, 11 and 12% after. So the tilt was not their cause.
- Ranges of the first season, 2017 to 2018, and of other sites have no second lander to check them.

**For others who use these recordings:** take the four verticals from [`verticals.json`](../lander-moved/verticals.json), in the frame of `scan.py`. Our tables of 2018 to 2019 are there [once more, corrected](../lander-moved/README.md#tables). A calibration for a season needs a check by date.

[Commands](../lander-moved/README.md)
