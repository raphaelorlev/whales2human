# Which six clicks survive when two recordings are added?

**How far a click stands above the background helps predict whether a detector will still find a whole run of six.** At Cape Hatteras a rule learned at three other sites beat a constant forecast in all nine pairs of recordings. These are digital mixtures of sound from different weeks. The sources could not have reacted to one another in this test.

T-3615 · [#3615](https://github.com/DenisSergeevitch/whales2human/pull/3615) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [First plan](../experiments/six-in-mixtures/plan.md) · [Fourth-site plan](../experiments/six-in-mixtures/transfer-plan.md) · [Replay](../experiments/six-in-mixtures/README.md)

## Why six?

A forecast that uses the last five intervals needs six successive clicks. Lose one click and several later decisions can lose their history. [One test](https://github.com/DenisSergeevitch/whales2human/pull/3574) dropped marks at random to see what the forecast could recover. But if the detector loses ten marks together instead of ten marks scattered along a train, many more runs may stay intact.

We paired two-minute clips from different weeks on the same recorder. We balanced their background levels, added the sound channel by channel and ran the same detector again. A mark survived if a detection still lay within **1 ms and 3°** of where it was found in the unmixed sound. Every one of the six had to survive. Extra detections are possible. This check cannot guarantee that a tracker will still group the six or that a forecast will qualify.

![On three sites, 60% of runs stayed intact against 41% under uniform losses. At a fourth site, predictions made before mixing track the observed fractions, with individual misses.](../experiments/six-in-mixtures/survival.png)

## The three sites used to develop the rule

We recovered all 4,829 original marks in the isolated clips. Of 3,828 marks contributing to a regular six-click history, 3,214 survived mixing. **1,845 of 2,829** overlapping histories stayed intact. That is 65.2% pooled. Giving each of the 36 clips equal weight, as planned, gives **60.0%**.

Take a Jacksonville clip from 28 March 2020. Mixing retained 62 of the 85 marks in its histories. Pick 62 positions at random among 85, and on average only 6.33 of 45 histories keep all six positions. In the sound **17** did. Requiring the random loss to match the observed loss within each 3 dB band of the original level above background raises the expectation to **13.65**.

| Where the lost marks may go | Expected intact | Observed minus expected, percentage points |
| --- | ---: | ---: |
| Anywhere in the same clip | 41.21% | +18.80 (13.70 to 23.95) |
| Same 30 seconds | 49.03% | +10.98 (8.06 to 13.97) |
| Same 3 dB band | 56.93% | +3.08 (1.75 to 4.43) |
| Same 30 seconds and band | 58.01% | +2.00 (0.45 to 3.55) |

These are **retrospective** expectations. They use how many marks actually survived. The ranges resample whole pairs within each site. [Seventeen of 18 pairs](../experiments/six-in-mixtures/result.txt) exceeded the uniform expectation. Pair 13 off Jacksonville fell 1.95 points short. The mean excess remained between 17.68 and 20.02 points after dropping any pair. The station means were +13.40 at Jacksonville, +23.78 at Wilmington and +19.21 at Virginia Canyons.

The excess remained +11.85 points with the recorded levels unchanged, +19.01 when matching only by time and +20.69 after excluding histories with another accepted mark in the other clip within 15 ms. That last check kept 2,063 histories across all 18 pairs. Close overlaps alone do not explain the discrepancy. The checks cannot distinguish every effect of background, changing direction, echoes and relative level.

## Could we predict the losses on another recorder?

After the first result we set aside **nine further pairs** from 18 other weeks at Cape Hatteras. We knew their individual recordings and identified 1,073 histories. Before adding the sounds we published [the model and a digest of each clip's predictions](https://github.com/raphaelorlev/whales2human/blob/25e0d7df7b8af091daaf4a73c099c785bdfe0163/experiments/six-in-mixtures/forecasts.csv). No Hatteras mixture outcome entered the fit.

For each of the six original marks, estimate its chance of surviving from the rate in the same level band at the other three sites. Multiply the six probabilities. Compare that with predicting the training average for every history. A second alternative assumes doubling the background power costs 3.01 dB and simply checks if all six still clear the detector threshold.

| Rule | Predicted intact | Brier score (smaller is better) |
| --- | ---: | ---: |
| Training fraction of intact histories | 60.01% | 0.2586 |
| **Six levels, fitted elsewhere** | **49.72%** | **0.1352** |
| Hard threshold after doubling background | 76.72% | 0.2681 |
| Overall mark survival raised to the sixth power | 35.03% | 0.2746 |

The [observed fraction](../experiments/six-in-mixtures/transfer.txt) was **50.72%** with equal clip weight. Pooling all histories gives 608 of 1,073, or 56.66%. The level rule saved **0.1234** in mean squared probability error against the constant, with a 95% pair bootstrap range of 0.1081 to 0.1405. Leaving out any one pair gave 0.1170 to 0.1270. It beat the hard threshold on average but lost to it in pair 8.

**Where it missed.** In the 21 July 2020 clip, the mean forecast was 40% and just 1 of 20 histories survived. In a [check after scoring](../experiments/six-in-mixtures/recheck.txt), forecasts of at least 80% averaged 86% while 97% survived. The rule also beat the best constant picked in hindsight for each clip in 13 of 18 clips. These checks show useful variation within clips and imperfect probabilities.

## What to use this for

When testing the effect of missed marks, include losses that depend on level and test the whole chain on mixed waveforms if possible. Uniform deletion alone can seriously understate how many histories remain intact. This exercise starts from unusually clear single-track recordings. In a real group we seldom know all the unmixed levels. Neither the observed fractions nor the estimated probabilities give the true proportion of missed whale clicks in the sea. A next check should vary the level of a second train while keeping the same background.

[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90) · [T-2986](../tools/whale-minutes.md) by @lemonleks with @abarsegov's detector and array methods · waveform mixtures after [#2985](../experiments/crowd-pace/from-sound/README.md) by @GusevV1987 · [Chance and power guide](../theories/current/chance-summary.md)
