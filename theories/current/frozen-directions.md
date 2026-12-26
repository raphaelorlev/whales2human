# Does the other direction help predict the next click?

**No gain on these marks. The test remains inconclusive for a small beat.** With both recent trends, forecast error was **35.77 ms**. Learning where the other train was in its cycle raised it to **36.03 ms**. Even adding a known 10 ms beat to the targets failed the planned sensitivity check.

T02 · [#3574](https://github.com/DenisSergeevitch/whales2human/pull/3574) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [First plan](https://github.com/raphaelorlev/whales2human/blob/af9e46b8b9d7389033e1176002cbdb19c9876a1e/experiments/frozen-directions/plan.md) · [Inputs and replay](../../experiments/frozen-directions/README.md)

## What could the recorder predict?

Suppose the last five clicks from direction B were roughly 0.6 seconds apart. Does it matter whether a click from A has just arrived, or whether A is halfway to its next expected click?

[@storozhukkk's Hawaiian test](past-phase.md) had 272 forecasts in 21 minutes. Here we used **another ocean and twice as much history**, adapting the same rule to four-hydrophone seabed recorders. We picked two directions using only the previous minute of marks and held them fixed for half a minute. At each qualifying B click we predicted the next recorded gap, limiting the target to within 50 ms of B's recent median. All forecasts had access to the most recent five gaps in each direction. The baseline used both recent changes of pace. The new term learned the timing of a lengthening or shortening from A's cycle.

The [Atlantic tables](../../tools/whale-minutes.md) can follow a direction using later clicks. We rebuilt the assignments from individual delay vectors. We removed all marks later than each decision and repeated the direction search, choice of A and prediction. They agreed in **1,528 of 1,528** checks. This test starts with the released detections. The [detector](../../experiments/adeon/lander.py) uses surrounding sound, including a noise estimate for the second. The fixed species screen uses whole days.

| Predictor | Mean squared error (ms²) | Root mean squared error (ms) |
| --- | ---: | ---: |
| B's five-gap median | 1,465.52 | 38.28 |
| Both recent trends | 1,279.62 | 35.77 |
| Both trends plus A's phase | 1,298.41 | 36.03 |
| Both trends plus a steady clock at A's earlier pace | 1,278.32 | 35.75 |

Each of 25 occupied UTC weeks weighs the same. Phase helped on **726** decisions and hurt on **802**. The average saving was **−18.79 ms²** with a week bootstrap range of −30.09 to −8.31 (central 95%). Omitting any one week gave −20.62 to −15.72. Overlapping windows, repeated whales, sparse weeks and selected recording hours limit that uncertainty estimate. Pooling marks instead gave −4.23 ms², a check after scoring.

![A week can have one forecast or 519. Seven of 25 weeks improved. The mean saving is negative, and the largest losses are in weeks with relatively few predictions.](../../experiments/frozen-directions/weeks.png)

Rotating the learned phase at prediction time matched or beat the actual result in **970 of 999** draws. Requiring A to lead by at least 100 ms left 1,367 forecasts and −20.18 ms². Requiring directions at least 30° apart left 987 and −11.56. Even in hindsight multiplying the phase adjustment by any positive constant could not help. Expanding the squared errors gives a saving of −16.904 s − 1.885 s² for multiplier s.

## Why one subset looks better

In the planned retrospective check we kept only gaps inside the scoring band with no A mark within 15 ms of B's next mark. The resulting **844** forecasts saved **+0.47 ms²**. We could not have selected these at prediction time.

[After scoring](../../experiments/frozen-directions/after.txt) we separated the effect of selecting outcomes from the effect of giving them new weights. Three weeks disappeared. Among the 22 remaining weeks, a surviving mark got more weight when more neighbours were discarded. At the original weights those 844 outcomes contributed **−1.78 ms²** to the overall saving. Pooling them equally gave −5.56 ms². The small positive value depends on both selection and weighting.

We also asked how often the longer retrospective tracks supported the assignment. In **724 of 1,528** decisions, the last six marks in each direction had two distinct, consistent track numbers and no flagged echoes. The saving there was −13.79 ms². Also requiring the next B mark to appear within 1.5 seconds on the same track left 689 decisions and −0.42 ms². Those labels can depend on later clicks and reuse the same sensors. They cannot confirm two animals.

**Two examples from Cape Hatteras.** At 210.064 s in the file starting on 8 January 2018 at 13:05:56 UTC, B's 614.37 ms median was followed by a 684.13 ms gap. Phase lowered the forecast from 651.19 to 650.10 ms, farther from the capped 664.37 ms target. At 249.485 s on 12 April at 10:44:56 UTC, phase raised 651.19 to 651.88 ms, closer to the capped 688.75 ms target. The next mark was actually 1,091.69 ms later. Both examples passed the retrospective track check.

## What signal could get through?

We replaced both training and test targets with a cosine of A's estimated phase. We kept the measured histories, refitted the predictors and averaged over an unknown phase offset. We also added the cosine to the actual bounded targets.

| Amplitude | Signal alone, saved ms² | Added to measured targets, saved ms² |
| --- | ---: | ---: |
| 2.2 ms | +0.66 | −18.13 |
| 10 ms | +13.59 | −5.20 |

The clean 2.2 ms signal itself gave less than the planned 1 ms² saving. Adding 10 ms also missed that threshold. This is why the result is **inconclusive** despite enough weeks and forecasts. The exercise changes targets only. It cannot measure how an acoustic change would affect detection, travel, later behavior or eligibility.

**[Moving the clicks themselves](../../experiments/frozen-directions/moved.md)** gave too few forecasts on trains recorded in different weeks. On purely artificial regular trains a 10 ms effect passed the full decision in 64 of 64 trials without losses, 46 with 5% independent losses and 23 with 10% losses. A 2.2 ms effect never passed. The actual loss rate is unknown.

**Next test.** Measure loss on controlled mixtures of separate recordings. For a listener test, use independent source positions, synchronized clocks and known arrivals at B. The array alone cannot tell when a sound reached B or whether B heard it at all. Movement, changing visibility, prey and echoes remain plausible. No claim about an identified listener follows.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI · [T-2986](../../tools/whale-minutes.md) by @lemonleks building on @abarsegov's arrays · [Movement and hunting guide](listener-summary.md)
