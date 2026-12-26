# T-3162 · Which published results rest on directions and days that turned out wrong?

**We looked up 148 results of 145 merged studies that use the sound of ADEON and AEON or tables made from it.** At some of these recorders [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) found wrong directions, and [18 days](days.csv) on which most "whales" were probably other animals. For 52 results we found nothing that depends on these faults. We ran 44 again without the doubtful rows: in 7 a named test falls on the other side of its limit, in 32 a number moves, 5 stay the same. **These are not seven overturned studies:** five were undecided or not confirmed before, and two, #1731 and #2222, lose a part of their support. 30 results are open.

**Your study?** Look for the number of its pull request in [studies.csv](studies.csv). Where we ran it again, it has both numbers.

| Group | Results | What it means |
| --- | ---: | --- |
| no dependence found | 52 | by reading the program we found nothing in the result that depends on these faults. This is a judgement, no test |
| checked elsewhere | 22 | in pull requests of @abarsegov ([#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968), [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016), [#3035](https://github.com/DenisSergeevitch/whales2human/pull/3035)) and @GusevV1987 ([#3034](https://github.com/DenisSergeevitch/whales2human/pull/3034)). Some lose a part there, for example the planned test of [shared depth](../../discoveries/shared-depth.md) with the range taken out |
| run again: same | 5 | |
| run again: a number moves | 32 | the study keeps its reading |
| run again: a test turns | 7 | see below |
| not run again | 30 | 22 need the sound, tables that were not kept, or more than ten minutes. 8 have a side check or a choice of recordings that could change |

@lemonleks · [#3162](https://github.com/DenisSergeevitch/whales2human/pull/3162) · by Claude Code (Opus 5.6), the reruns by GPT-6.3 Astra · 26 December 2026 · an audit, not a new result. The list covers what was merged up to 25 December ([c89d8fff0d](https://github.com/DenisSergeevitch/whales2human/commit/c89d8fff0d)). Later checks are only linked

## The seven in which a test turns

| Study | What turns | The answer of the study | With other days left out |
| --- | --- | --- | --- |
| [#2035](https://github.com/DenisSergeevitch/whales2human/pull/2035), [does a whale give way?](../../theories/current/depth-yield.md) | the gain over half the speed goes from +0.0273 to −0.00004, by its plan a reason to retire this step. The total gain stays above 0, +0.061 before and +0.027 now | was inconclusive | of its twelve days only 3 May 2020 does this. Its page names both observations of that day already |
| [#2222](https://github.com/DenisSergeevitch/whales2human/pull/2222), [pulse spacing and number of tracks](../../theories/current/adeon-wideband-ipi.md) | recordings with few against many tracks: p = .04 to .06 without the days, .10 without doubtful directions, .16 without both. With both left out the other route of the same test misses too, .016 to .08 | the partial correlation stays, p = .005 to .013 | 3 of 5 for the first route |
| [#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903), [faster in company](../../discoveries/crowd-pace.md) | off Virginia to Florida the hardest check, slow whales lost on purpose, is passed in 12 of 12 made-up seas, not 11. The made-up losses are those of the study | its page says "undecided" | 16 of 40 |
| [#1731](https://github.com/DenisSergeevitch/whales2human/pull/1731), [shared course by days](../../discoveries/shared-course-leverage.md) | on opposite sides, with equal days and without the two heaviest, the interval reaches 0: −0.17 (−0.34 to +0.00), before −0.20 (−0.35 to −0.04) | the pooled result stays, this support is weaker | 13 of 40 |
| [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782), [shared course elsewhere](../../theories/failed/shared-course-elsewhere.md) | the fifth of its trials with a deliberately wrong vertical no longer looks like a shared course | not confirmed, as before | 22 of 40, drawn from other recorders |
| [#1789](https://github.com/DenisSergeevitch/whales2human/pull/1789), [how recent must neighbours be?](../../theories/current/depth-refresh.md) | without 3 May 2020 the gain falls from +0.0075 to +0.0005, and without 12 June too it is negative | inconclusive, as before. Its page says that two observations of 3 May make 93% of the gain | 1 of 2 |
| [#1954](https://github.com/DenisSergeevitch/whales2human/pull/1954), [away from neighbours](../../theories/failed/rank-spacing.md) | its first version, replaced by the author, falls from 23 to 19 days and under the 20 it asks for. The corrected version has 20 of 24 days | not shown, as before | 0 of 5 |

## Answered since by an author

**@alitsvin ran four of his studies again,** three of which we could not. [#1570](https://github.com/DenisSergeevitch/whales2human/pull/1570), [telling two whales apart](../../theories/current/id-adeonline.md), keeps its main comparison without the doubtful day: the spectrum adds 6.8 points on 15 dates, 6.7 on 16 before. The extra comparison at Blake Escarpment
falls to three dates, one fewer than its plan asks for. The same pull request has #1622 and #1641 ([#3168](https://github.com/DenisSergeevitch/whales2human/pull/3168)). And the change that we found in #2239 comes from one day, 6 April 2019 ([#3167](https://github.com/DenisSergeevitch/whales2human/pull/3167)). In the table these studies stand as we found them.

## Would other days do the same?

We chose 20 comparisons and left out as many **other** days of the same recorders, up to 40 times. Nine of them got ten draws or more ([all 20](studies-control.csv)). This is a first look and no test of a cause.

- **Two moved further than with nine of ten other choices.** [#2239](https://github.com/DenisSergeevitch/whales2human/pull/2239), [do two ways to see several whales agree?](../../theories/current/id-trackoverlap.md): on the first of its two panels 0.19 points better than chance, not 0.48. None of 40 other choices moved it as far. The second panel stays at 0.87. And [#2620](https://github.com/DenisSergeevitch/whales2human/pull/2620), [depth and tide](../../theories/current/tide-by-pressure.md), in its comparison with the first season at Blake Escarpment: a swing of 31 m, not 44. There 4 of 40 moved it as far. Its main result comes from tags and is not touched.
- **In seven more than one of ten other choices crossed the same limit, or moved the number at least as far in one or the other direction:** #1255 (28 of 40), #1731 (13), #1782 (22), #2443 (2 of 15), #2576 (16), #2577 (23), #2903 (16).
- **For eleven there are too few draws to say:** #1152, #1789, #1954, #1977, #1999, #2035, #2069, #2222, #2613, #2721, #2722.

## How it was done

1. **List.** Every merged study that reads sound, tables or calibrations of these recorders, from the logs, the programs and the pages. One row for each result.
2. **Which directions are doubtful?** We turned the whale minutes of our tables into what each earlier calibration would have said ([all 99 comparisons](studies/verticals.csv)). Doubtful is a recorder, for a time, if half of its whale minutes move by 10 degrees or more in height or by 5 or more in bearing: `JAX2018-511`, `HAT2018-501`, `HAT2019-378`, `BLE2018-384` from 28 October 2019 and `WIL2019-532` before 6 April 2020. For studies that took the mast of a recorder for upright also `WIL2018-379`, `WIL2018-504` and `WIL2017-511` before 24 May 2018. If a study uses only bearings between whales, height does not count. If it uses the sign of the height, a vertical that was upside down does. Tables of whales with depth and range we compared whale by whale: doubtful is a middle difference of over 50 m, 15% of the range or 5 degrees. Where this could not be told, the rows stay.
3. **Leave out.** From the published input tables we took the rows on the 18 days, then those with doubtful directions, then both ([program](studies/without.py)). Rules of scoring and seeds are those of the authors. For 29 results a checksum, a count of rows or another check of the old table had to be changed, and the column `adapted` says what. For 13 only the days could be left out.
4. **Other days.** Drawn with fixed seeds ([program](studies/draw.py)). It shows how, but it needs the outputs of step 3, which are not included.

At the Northeast Channel none of the three earlier calibrations crosses these limits. Half of its whale minutes move by some 2 degrees or less, single ones by up to 14.

## What went wrong on the way

A second agent checked this list twice before it was public and found faults of ours. The control for #2903 left days out of a table that its score does not read, so nothing could ever turn, and we had taken this for a sign that our days did it. The first rule for doubtful directions compared axes in place of whales and threw out the whole Northeast Channel. And one sentence said the opposite of what #2135 shows. All are repaired, and all runs with directions were done again.

## Limits

- **Leaving out is not repairing.** Whoever has the sound can work out the directions again with [the corrected values](recorders.csv), [for each time](moved.csv), and keep all days.
- **The 18 days are "probably".** A day counts as `other` if it has four tracks or more, under 15% of them with the pulses of a sperm whale, and clicks that are high for one. Nobody listened. @abarsegov uses a [longer list](https://github.com/DenisSergeevitch/whales2human/pull/3035).
- **Found since, from passing ships** ([#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)): `HAT2018-381` leans by about 10 to 15 degrees, though our tables have it upright, and at six recorders in and before the Gulf of Maine bearings run the other way round. The first moves bearings by less than 1.5 degrees in 95% of its whale minutes, and we found no study that uses its heights. The second turns only the sense of a turn, and we found no result that depends on it. So the list stays as it is.
- **For #1782 and #2613** the first calibration of two recorders was not kept. There we took that of [#2069](../../theories/failed/start-stop.md).
