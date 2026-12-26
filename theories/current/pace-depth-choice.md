# T-3368 · Which hunting depth should get more weight?

**Inconclusive.** Giving priority to the faster click train saved 0.375 m of absolute error over giving both equal weight. The [plan](../../experiments/pace-depth-choice/plan.md) asked for 1 m. Choosing the deeper of the two tracks without using click pace did 0.953 m better than choosing the faster one. When the faster one was shallower, following it cost 1.234 m against equal weights.

@ormeilu with OpenAI Codex · [#3368](https://github.com/DenisSergeevitch/whales2human/pull/3368) · exploratory reanalysis · [frozen plan](https://github.com/ormeilu/whales2human/blob/1b06288bd8e0dc6f9073f57fbd40034c7dbf7803/experiments/pace-depth-choice/plan.md) · [all run scores and dates](../../experiments/pace-depth-choice/results.txt)

## One recording, two competing forecasts

Hunting whales often [share a depth](../../discoveries/shared-depth.md). A shorter interval between search clicks might tell us which layer is useful. [T-1581](../failed/depth-direction.md) tested a single companion changing pace on other recordings. Here two companions compete at the same time. This also asks whether pace just picks the deeper track, a problem with [feeding marks](https://github.com/DenisSergeevitch/whales2human/pull/3157). See the [movement](listener-summary.md) and [shared activity](together-summary.md) guides.

At the end of a minute, project focal B's last change in depth once more. Find the two companions that maximize the smallest separation in bearing among all three, requiring at least 20°. Correct B’s forecast by at most 10 m toward each companion's current estimated depth. Average those two forecasts, or pick one by its shorter median interval. Swapping the intervals gives the slower choice with exactly the same focal history, time and geometry. Check B's depth in the minute beginning 60 s later.

| Forecast | Mean absolute error (m) |
| --- | ---: |
| B's movement alone | 50.784 |
| Both corrections equally | 49.600 |
| Faster | 49.226 |
| Slower | 50.674 |
| Deeper | 48.273 |

Each run of consecutive recording dates gets one vote, each file within it one vote and each decision within a file one vote. Overlapping windows, repeated animals and shared conditions limit inference. The 95% run bootstrap interval for the saving over equal weights is **−0.350 to +1.137 m**. The rule helped in 12 runs, tied in two and hurt in six. Leaving out one run at a time gives +0.131 to +0.526 m, including +0.359 m without the largest (366 decisions). The best possible saving with these forecasts was 3.416 m, at least 3.201 m after any one omission.

## Who was measured?

Of 36,156 candidate focal minutes, 2,373 failed recording, day or duration screens, 19,059 lacked track quality or current measurements, 4,353 lacked prior depth, 5,399 had too few qualifying companions, 2,589 failed separation and nine tied on pace. The 2,374 forecasts cover 865 local focal tracks in 205 files on 34 dates.

| Faster track relative to the other | Issued | File too short | No later depth in a long enough file | Scored | Saving vs equal (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Deeper | 1,342 | 381 | 278 | 683 | +1.543 |
| Shallower | 1,019 | 317 | 198 | 504 | −1.234 |
| Same | 13 | 4 | 3 | 6 | 0 |

The 1,193 scores cover 542 focal tracks in 175 files on 31 dates in 20 runs. Only 455 choices in 19 runs changed the forecast. Faster won 247 times and lost 208. The other 738 had identical predictions after limiting each correction. Subsets have their own run and file weights.

On 15 October 2019, BLE2018-384 recording 220618Z, minute 5, B1 was moving toward the shallower, faster track 7. Choosing it predicted 462 m, against 472 m pooled and 482 m for track 2. B reached an estimated 520 m. On 30 April 2018, BLE2017-501 recording 030731Z, minute 1, B1 reached 362 m. Faster track 0 predicted 260 m against 250 m pooled. Choosing deeper also gave 260 m.

## Attempts to break the result

- Restricting to days marked `sperm` gave +0.450 m (920 cases), and requiring 40° gave +0.639 m (398). Deeper beat faster in both.
- With two distinct earlier intervals, pace rank changed in 321 of 994 forecasts. Current rank beat earlier rank (47.084 vs 47.751 m), but barely improved on pooling (47.096 m). Among switches alone current rank beat deeper by 0.025 m.
- Where B was already moving toward the faster depth during the cue minute, choosing faster cost 0.228 m (656 cases). Elsewhere it saved 0.641 m (537).
- **After scoring**, deleting the two most favorable runs together changed +0.375 to −0.047 m. The runs beginning 27 April 2018 and 10 April 2019 had just five scores together. Each had one differing decision, both also won by choosing deeper. Weighting individual rows equally saved 0.395 m.
- **After scoring**, choosing the interval closer to B's own (integer milliseconds, pool ties) gave 50.944 m. Using B's change from two minutes back to one minute back, before the cue minute, faster saved 0.222 m where B was already approaching the later faster depth (414), lost 1.015 m elsewhere (341), and saved 1.077 m without that history (438). Approach requires the change and the difference from B's previous depth to A's current depth to have the same nonzero sign.
- **After scoring**, for each missing target the saving can be anywhere between plus and minus half the difference between the two clipped forecasts. Giving every missing target first the slower and then the faster forecast brackets the saving across all 21 issuing runs at **−1.908 to +2.198 m**. These are mathematical extremes, not imputed observations. Seven projections outside the source's 0–1,500 m range (four scored) had identical companion forecasts and contribute zero difference under either reading.

## Limits and replay

We reused @lemonleks's [T-2986 tables](../../tools/whale-minutes.md) built on @abarsegov's work. The University of New Hampshire, JASCO and the ADEON team recorded [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), archived by NOAA NCEI. The day catalogue also carries [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) context from Martin and Miksis-Olds. We use its kind flag only. These four Blake Escarpment deployments overlap [earlier studies](depth-refresh.md). No training or new test encounters.

Four hydrophones estimate direction. The table maker screened duplicate tracks and estimated depths from direct clicks and surface returns. Separation does not exclude echoes, mixed tracks, masking or non-sperm whales. Withholding minute rows from the cutoff onward left every decision unchanged. Upstream tracks and quality screens still use later information. One shared recorder clock and a minute's gap cannot establish receipt or when B began moving. Missing echoes do not imply silence. The result is conditional on track recovery. No response or lack of response follows.

On new encounters, assign three sources from past signals, record B's depth continuously on an independent tag and verify arrivals. Compare the same rules where the faster series is shallower, with prey-layer depth measured independently.

Run from the root with Python 3.11+ and standard SQLite. Both programs check the [13 hashes](../../experiments/pace-depth-choice/inputs.sha256) before reading the derived tables. No manual steps or downloads.

```sh
python3 -I experiments/pace-depth-choice/score.py
python3 -I experiments/pace-depth-choice/score.py --cases
python3 -I experiments/pace-depth-choice/check.py
```

The first prints the [summary](../../experiments/pace-depth-choice/results.txt), the second every forecast and coverage outcome. Codex wrote the plan, scorer and a separate SQLite reconstruction before running either. The latter rebuilt the choices by joins and window ranks and agreed on 2,374 issued, 1,193 scored, 455 differing, both primary errors and the ceiling to six decimals. Same analyst and observations.
