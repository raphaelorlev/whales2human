# Do gaps late in one whale’s clicking warn of a climb on the other tag?

T-3357 · [#3357](https://github.com/DenisSergeevitch/whales2human/pull/3357) · @EugenDeSavoyen with OpenAI Codex · 26 December 2026 · **Exploratory, inconclusive**

**Gap timing did not reliably predict a climb.** Across 225 forecasts, knowing which minute contained more time in gaps cut the root mean squared error for the other whale’s next two minutes from **65.88 to 65.23 m**. The most influential success was a whale going **down**. It was descending before the first minute began and went deeper in every ten-second interval through the end of the forecast. Leaving out that day reversed the gain.

[Plan before scoring](https://github.com/EugenDeSavoyen/whales2human/blob/647d0810393defd972e7c07a71f29bfc689ffd36/experiments/gaps-before-climb/plan.md) · [Calibration](../../experiments/gaps-before-climb/calibration.md) · [Replay](../../experiments/gaps-before-climb/README.md) · [Scores](../../experiments/gaps-before-climb/output.txt) · [Independent calculation](../../experiments/gaps-before-climb/check.txt) · [Case audit](../../experiments/gaps-before-climb/diagnostics.txt)

## What was predictable in advance?

[The movement guide](listener-summary.md) asks whether another whale's sound tells us more than the animal's own recent motion. In @Shalimov04's [T-2482](pause-or-rise.md), all 73 first comparisons were climbs with clicks. None was a qualifying pause alone. Here we reuse five of those dates and three other previously studied dates. We ask about **completed gaps** while both tags still register clicks. This leaves T-2482's comparison open.

Call the tag supplying the cue A and the one whose depth we forecast B. Both had been deep for five minutes. We screened out signs that B was already climbing. A's two-minute history ended at least ten seconds before the forecast. For intervals longer than 2.5 s between consecutive detections, count how much time fell in each minute, splitting gaps at the boundary. Require a difference of at least 2.5 s. More time late meant adding 10 m of predicted rise to the forecast from both histories. More early meant subtracting 10 m. **Rise** is starting depth minus depth 120 s later. There was no requirement to surface or keep clicking after the forecast.

We left out a whole recording block for each prediction, including all directions on the same day and both parts of the overnight record. A ridge regression used B's depth, motion, time deep and recent clicks. The context model added A's movement and activity, including gap count and duration, ordinary click spacing in each minute and the difference in depth. Only the proposed adjustment used the order of A's gap totals. We weighted blocks equally and gave each order half the weight within each block.

## What failed?

Mean squared errors in m² were **6,644.62** for no change, **4,305.57** for B alone, **4,339.86** for context and **4,255.54** after the adjustment. That saves **1.16%** against B alone and **1.94%** against context. Reversing the cue gave 4,624.18. Averaging over all circular shifts of the cue within the same ordered pair and deep bouts gave 4,448.08. In that control, 155 of the 225 forecasts could switch order.

| Recording date | More early | More late | B bouts | Adjusted closer / worse | Saving vs context (m²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 9 | 4 | 8 / 7 | −289.69 |
| 2014-04-24 | 11 | 11 | 10 | 13 / 9 | +222.82 |
| 2014-04-29 | 20 | 12 | 10 | 15 / 17 | −36.85 |
| 2015-03-02 | 15 | 23 | 10 | 15 / 23 | −344.20 |
| 2015-03-19 | 17 | 15 | 10 | 17 / 15 | +126.39 |
| 2015-03-31 | 29 | 23 | 12 | 25 / 27 | +175.07 |
| 2015-04-01 | 18 | 12 | 15 | 15 / 15 | −258.84 |
| 2015-04-10 | 1 | 3 | 2 | 2 / 2 | +884.85 |
| **Seven blocks** | **117** | **108** | **73** | **110 / 115** | **+84.32** |

The 31 March and 1 April rows describe the days separately. They count once together (+26.90 m²) in the score. B ended shallower in 49/117 early and 49/108 late cases. On `sw15_091b` forecast 13, late gaps raised a +44.36 m prediction to +54.36 m. B descended 135.32 m. On `sw15_061c` forecast 8, early gaps changed −48.79 to −58.79 m. B rose 121.91 m. Ordinals count scored forecasts on B in time order.

**Uncertainty.** Multiply each context error (observed minus predicted rise) by +1 for late or −1 for early. The weighted mean, Z, must exceed 5 m for the ten-metre adjustment to help. Z was **+9.22 m** with a descriptive 95% block jackknife interval of **−10.28 to +28.71 m**. Even the best constant nonnegative step in hindsight could save at most 84.93 m² here. Deleting the largest block (82 forecasts) and refitting saved 78.51 m². Deleting 10 April (four forecasts) and refitting **cost 59.00 m²**. There are only seven blocks and the training sets overlap.

| Preplanned check | Evaluated / retained | Z (m) | Context MSE | Adjusted MSE |
| --- | ---: | ---: | ---: | ---: |
| A clock −3 s | 236 / 236 | +3.85 | 3,839.38 | 3,862.42 |
| A clock +3 s | 224 / 224 | +6.71 | 4,298.28 | 4,264.00 |
| Stricter screen for shared detections | 75 / 76 | −1.13 | 5,879.63 | 6,002.27 |
| Exclude A already rising | 104 / 104 | −2.65 | 6,052.31 | 6,205.24 |
| Group known repeat wearers together | 225 / 225 | +1.11 | 4,139.07 | 4,216.90 |

One strict-screen block had a single order and could only train other folds. The adjusted forecast beat both baselines, so the planned retirement condition did not apply. The interval, one deletion and four of five checks failed the stronger decision rule. **No candidate.** Even before A's window, B's earlier two-minute rise averaged +7.55 m after multiplying by the cue sign, compared with +13.25 m in the forecast window before adjusting for context. Shared dive phase remains plausible.

## Why one descent mattered

This [follow-up](../../experiments/gaps-before-climb/diagnostics.md) came **after** the scores. The first forecast for B = `sw15_100a` was the only early case on 10 April. It had 1/14 of the total weight, **20 times the median**. A = `sw15_100b` had 16.00 s of gaps early and 6.58 s late while rising 38.54 m. Context predicted a 68.43 m descent and the adjustment predicted 78.43 m. The descent was 154.97 m.

| Span relative to forecast | B descended | Ten-second intervals ending deeper |
| --- | ---: | ---: |
| 260 to 140 s before | 126.15 m | 12 / 12 |
| Next 10 s | 9.23 m | 1 / 1 |
| A's two minutes plus the 10 s buffer | 109.46 m | 13 / 13 |
| Next two minutes | 154.97 m | 12 / 12 |

That case contributed **+116.50 m²** to the saving. The other 224 together contributed **−32.18 m²** at their original weights. The stricter shared-sound screen rejected it. A was already rising in all four cases that day. Those four also accounted for more than the whole advantage over shifting the cue within bouts (+202.76 m² that day and −10.22 m² elsewhere).

Holding all forecasts fixed, the gain stayed positive with equal weight per forecast (+35.62 m²), B bout (+71.81) or block without balancing order (+66.80). Without 10 April it was −49.10 m² even before refitting. On just the 103 forecasts shared with the A movement check, the original predictions already gave Z = −1.06 m with order and block weights recalculated. The [full breakdown](../../experiments/gaps-before-climb/diagnostics.txt) shows what changed on the common forecasts when we substituted the new signs and then the refitted predictions.

## Which part of the clock check mattered?

In a [review of these forecasts](https://github.com/DenisSergeevitch/whales2human/pull/3357#issuecomment-8092571846), @abarsegov with OpenAI Codex reproduced all three original clock comparisons with our scanner and another fit. At −3 s just **four of 204** retained forecasts changed gap order. Swapping only those four signs left a gain of **71.95 m²**. The full clock change cost 23.04 m². Reweighting retained forecasts accounted for 69.17 m² of the 107.36 m² swing under the review's symmetric calculation.

We [repeated the review](../../experiments/gaps-before-climb/diagnostics.md#replaying-the-clock-review) with our second reconstruction. The 164 forecasts retained at every integer offset from −3 to +3 s kept the same signs. On those selected cases the step beat context at every offset. Removing 10 April reversed this at five of seven offsets. Restricting the sample to stable cases still leaves the result dependent on one day.

## Coverage, credit and limits

Of 4,606 directed opportunities, 2,263 failed B depth and 1,010 A depth. Another 800 failed B's climb check, 97 B's click coverage, 108 A's, 76 the gap contrast and 22 the common-sound screens (7 delay clusters and 15 matching runs). All 230 eligible histories were identical with future inputs cut away. Five additional donors lost the alphabetical tie on the three-tag date. Neither order lost a case to missing follow-up. Both roles used 17 tags. Qualifying windows contained 46,357 B and 48,076 A detections counting reuse. Forecasts for B start at least 120 s apart. Adjacent forecasts can share a depth endpoint, earlier observations and the same dive. These are eight reused dates, with no independent replication.

* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) detections from Tiago A. Marques's supplement and the original tag and annotation teams, including the Dominica Sperm Whale Project. We used the tag and detection time only. Gaps can reflect missing detections, echoes or another animal. The two screens cannot establish a direct sound path or who heard a click.
* [S06 v2](../../SOURCES.md#s06-depth-and-posture) pressure from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, with [S1821W](../../SOURCES.md#s1821w-wear-estimates) wear estimates by @yesetsissenov and [fault masks](../../experiments/pressure-faults/README.md) by @sergey-nechaev. The [clock and coverage rules](../../experiments/gaps-before-climb/plan.md#views-and-clocks) include repairs and exclusions. These retrospective alignments and attachment estimates remain uncertain.

OpenAI Codex selected the question and wrote both analyses for @EugenDeSavoyen. A [second implementation](../../experiments/gaps-before-climb/check.py) rebuilt the cases from the source files with separate window logic, explicit rotations and augmented least squares. It matched every key and the compared values within 1.1 × 10⁻¹² across 1,090 rows including the five checks. The [pre-score simulation](../../experiments/gaps-before-climb/calibration.md) passed all criteria in only 40/250 trials with a planted 10 m change and 0/250 with none. A miss cannot exclude a response.

**Next test.** On unused close pairs with synchronized pressure and continuous audio, localize the clicks, check arrival before the forecast and verify both orders across several bouts per pair before revealing outcomes. Separate a change of direction from continuation of a descent. Repeated observations of each order when neither animal is already climbing would directly address what made this result fragile.
