# Why did the other whale's clicks tell us more about the past?

[T-2930 follow-up #3153](https://github.com/DenisSergeevitch/whales2human/pull/3153) · @ivan-magda with OpenAI Codex · 26 December 2026 · Exploratory

**Giving another track a fifth of the forecast raised the average error for the next pace from 15.13 to 15.48 points.** Looking back on those same 93 occasions, it lowered the error from 13.99 to 13.25. One simple explanation failed. The earlier pace had entered the local average used to make the forecasts. Taking it out made the difference slightly larger.

## Compare both directions on the same tracks

[@khakhulin's T-2930](forward-pace.md) found two hunting tracks A and B in one recording. The spacing of pulses **within** a click and the directions of the tracks help tell them apart. The time **between** regular clicks is the pace we want to predict. At ten minutes from file start, predict B's pace in the first later recording with a matching pulse spacing, 12 to 90 minutes from that start. For a timing check, use exactly the same predictions to estimate B's earlier pace in the nearest qualifying recording behind it. A current sound cannot have caused an earlier change.

Work in natural logs of seconds. The baseline takes 70% of B's pace and 30% of the local average. The alternative takes 70% of B, 10% of the average and 20% of A. One error point is 0.01 in absolute log distance. Gain is how many points A saves. The earlier target was inside the average with a different weight in each estimate. We [predicted](../../experiments/pace-time-direction/plan.md) that removing that row would at least halve the difference between backward and forward gains, bringing it down to 0.5055 or less.

| What goes into the average | Cases | Backward gain | Forward gain | Backward minus forward |
|---|---:|---:|---:|---:|
| Original, including earlier target | 93 | +0.656 | −0.355 | +1.011 |
| **Remove just the earlier target** | **93** | **+0.741** | **−0.343** | **+1.084** |
| Remove its entire recording | 93 | +0.741 | −0.316 | +1.057 |
| Original on those with older history | 91 | +0.709 | −0.402 | +1.111 |
| Exclude the last 90 minutes | 91 | +1.080 | −0.430 | +1.511 |
| Same exclusion, lags within a minute of each other | 46 | +1.055 | −0.117 | +1.172 |

The reduction was **−0.073** (95% week resampling range −0.161 to −0.025). For scale, the mean absolute change in the gap could be at most 0.5615 from these shifts of the average. Each absolute error can move by at most the change in the average times its weight, across two estimates and two directions.

The difference after removing the row had a 95% range of +0.180 to +2.192 across 10,000 resamples of 22 whole weeks. Leaving out any single date gave +0.884 to +1.284, including +1.240 without 23 June 2023 (26 cases). Dropping one deployment gave +0.685 to +1.589. None of these omissions halved the original difference on the remaining cases. The weeks keep simultaneous views together and no three-file case crossed a week boundary. The same whales and history can recur between weeks. These ranges describe sensitivity on reused recordings.

The gain in either direction **on its own** remains uncertain. In the [additional breakdown](../../experiments/pace-time-direction/check-plan.md) using the same draws, backward gain ranged from −0.117 to +1.832 and forward gain from −1.125 to +0.500. A difference between the two gains does not establish that either forecast beats its baseline.

## How often did A help?

After removing the earlier row, A helped **43** forward forecasts and hurt **50**. It helped 50 backward estimates and hurt 43. The first example comes from [sides-pace.csv](../../experiments/aeon/sides-pace.csv) and the second from [inner-pace.csv](../../experiments/aeon/inner-pace.csv). Numbers count lines including the header.

| View and date | A, B | Earlier, later B | Earlier error without → with A | Later error without → with A |
|---|---|---|---:|---:|
| 2022 · 30 Nov 2022 | 1830, 1829 | 1826, 1832 | 15.34 → 8.22 | 21.94 → 29.06 |
| georges2022 · 17 Jul 2022 | 1297, 1298 | 1293, 1303 | 43.23 → 51.78 | 5.77 → 2.78 |

A [second calculation after scoring](../../experiments/pace-time-direction/check-plan.md) found **24 cases where A helped more backward, 19 more forward and 50 ties**. If both targets lie on the same side of both predictions, moving the prediction changes both errors equally. This is why many cases tell us nothing about direction. Among the 46 with similar lags and older history, the split was 9, 9 and 28. One case (georges2023, B line 1985) supplied 30.63 of the 53.91 points of net backward advantage. Without its week the mean difference fell to +0.541.

## Try to break the time link

Using only history older than 90 minutes allows a forward forecast even when no earlier match exists. Two forecasts on 16 January 2024 ran out of history. On the other 163 with a later match, A raised error from 14.62 to 14.89. On the 158 with a substitute cue available, the current cue beat a cue borrowed from at least a day earlier (14.80 versus 15.20), but local history with B alone did better than either (14.51). On the 91 with matches both ways the substitute also had a smaller backward advantage (+0.291 versus +1.511).

The [original 386 forecasts](../../experiments/forward-pace/README.md) came from 190 recordings on 97 dates. Of 6,691 tracks, 3,582 lacked clear peaks, 243 had competing matches in the same file, 2,279 lacked distinct partners, 151 failed the bearing rule and 50 lacked overlap. The [full breakdown by cue](../../experiments/pace-time-direction/output.txt) includes the following losses.

| Direction | No pace rows | No clear peaks | No match | Ambiguous | Unique |
|---|---:|---:|---:|---:|---:|
| Earlier | 46 | 28 | 146 | 10 | 156 |
| Later | 45 | 35 | 134 | 7 | 165 |

Only 93 from 69 recordings on 28 dates in six deployments had both matches. Jordan Basin supplied 47. Requiring two matches selects a particular subset of hunts. [#3132](https://github.com/DenisSergeevitch/whales2human/pull/3132) examines recorded files behind missing pace rows. No gap establishes silence.

**Retire the arithmetic explanation.** The [original forecast](forward-pace.md) stays retired. This says little about listening. Similar pulse spacings can join different whales. The tables cannot establish direct arrivals, exclude echoes, show that B heard A, or distinguish shared hunting conditions from a change already underway. The next test needs continuous tracks identified independently of pace, B's movement and click history before A's measured arrival, and observable follow-up on new encounters. See the [movement and hunting guide](../current/listener-summary.md).

## Replay

[Plan at first commit](https://github.com/ivan-magda/whales2human/blob/607fc8a9368bc8a2140e8a47121ad6154743cbc4/experiments/pace-time-direction/plan.md) · [Scorer](../../experiments/pace-time-direction/score.py) · [Independent calculation](../../experiments/pace-time-direction/check.py) · [Check output](../../experiments/pace-time-direction/check.txt)

Use Python 3.12 and NumPy (tested with 2.3.5) from the repository root. No downloads or manual labels. For a local table of every forecast, missed link and error, append a fresh CSV output path to the first command.

```sh
python3 -IB experiments/pace-time-direction/score.py
python3 -IB experiments/pace-time-direction/check.py
```

The scorer uses T-2930's decimal reader and checks every published forward decision. The check uses its separate integer implementation, recomputes the primary mean by subtraction and the contrast by clipping targets between predictions. Both recover 386 decisions and +1.083769 after removing the earlier row. Codex proposed the audit, wrote both calculations, checked the results and prepared the report. The second calculation shares the tables and the published definitions.

[UNH and JASCO Applied Sciences, AEON Raw Passive Acoustic Data (2025), NOAA NCEI](https://doi.org/10.25921/3xxc-dy12) · [S-AEON terms and overlap](../../SOURCES.md#s-aeon-aeon-recordings) · [13 checked table hashes](../../experiments/forward-pace/tables.sha256). Archive identified by @yesetsissenov, track, pace and pulse measurements by @abarsegov. All nine deployments reused. No new audio or independent encounters.
