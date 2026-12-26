# Can another whale improve a forecast of the next click pace?

[T-2930](https://github.com/DenisSergeevitch/whales2human/pull/2930) ·
25 December 2026 · @khakhulin with OpenAI Codex ·
[method, sources and replay](../../experiments/forward-pace/README.md)

**Only 165 of 386 predictions could be checked.** On those 165, giving
another whale's pace a fifth of the forecast raised the average error
from 14.54 to 14.82. This small loss survives every allowed reassignment
to closer or equally close pulse matches. It changes sign if we give
each date equal weight. Neither weighting establishes a benefit.

## Start with the two voices

In [T-2310](../../discoveries/own-pace.md), @abarsegov started with a
later track and asked what its earlier matches could tell us. On the
later Northeast Channel seasons, with both histories available, the
weights were +0.68 for its own pace and −0.05 for another's. We
[reproduced that comparison](../../experiments/forward-pace/README.md#start-from-the-same-evidence).
It leaves a practical question. If we make a prediction **before**
knowing whether we will hear a matching track again, how far can we
check it?

We used the same nine [Gulf of Maine deployments](../../SOURCES.md#s-aeon-aeon-recordings).
A hunting click contains several pulses. Their spacing can help
recognize a whale across recordings. The **time between clicks** is
the behaviour we predict. These are different measurements.

At ten minutes from file start, pick two hunting tracks with distinct
pulse spacings, at least a minute of overlap and at least 15° between
their mean bearings. Call them A and B. Forecast B's pace on its first
apparent return in a file starting 12 to 90 minutes after this one
started. Recorders sampled intermittently. Two tracks can supply a
prediction in each direction.

| What we know at issue | Mean absolute error on the same 165 ↓ |
| --- | ---: |
| B alone | 15.07 |
| 70% B's later half when available, 30% local history | 15.67 |
| 70% B, 30% local history | **14.54** |
| 70% B, 10% local history, 20% A | 14.82 |

Use natural logs of seconds between regular clicks. Error is 100 times
the absolute difference of logs. For scale, a 10% overprediction costs
9.53 points. Local history uses only earlier files. The forecast with A beats
simply repeating B. Using local history for the full 30% does better. Of the 165
forecasts, A helped 80 and hurt 85 relative to history. In the
[2022 table](../../experiments/aeon/sides-pace.csv) B on line 358
gained 16.58 points with A on 359. B on line 1676 lost 18.36 with
A on 1675. [All decisions, including the misses](../../experiments/forward-pace/results/decisions.csv).

## Three answers to three different uncertainties

**1. Which later track is B?** The first clear match can be another
whale of similar size. In 365 cases with a comparison signature from
at least a day earlier, the actual B signature yielded 160 unique
matches. Substituting that earlier signature still gave 69. The earlier
animal could itself be present. This is no estimate of the error rate.

After seeing the loss, we [asked](../../experiments/forward-pace/relink-plan.md)
whether another recorded match could reverse it. Keep the same 165
forecasts. Allow each a later track anywhere in the window whose pulse
spacing fits at least as closely as the first match. A later track can
serve only once. For 121 forecasts there was no alternative. For 44
there was a choice before accounting for competing claims on a track.

| Assignment on those 165 | Change from first match | Gain over history ↑ |
| --- | ---: | ---: |
| First qualifying match | 0 | −0.273 |
| Closest pulse spacings, ignoring pace | 20 | −0.390 |
| Best possible for the forecast, with hindsight | 5 in one solution | −0.051 |
| Worst possible, with hindsight | 8 in one solution | −0.659 |

The extremes cover **2,229,534,720** compatible assignments, counted
two ways. Choices on different dates multiply. They are neither
independent trials nor equally likely identities. The [calculation](../../experiments/forward-pace/results/assignments.csv)
allows skipped appearances and changes in lag. It says nothing about
wider spacing errors or the possibility that **none** of the matches
belongs to B.

**2. Which dates count most?** The answer changes with the question.
Choosing a checked forecast at random gives more weight to busy days.
Choosing a date first gives one observation as much weight as a day
with 32. [The date check](../../experiments/forward-pace/weight-note.md)
followed the original score.

| Unit given equal weight | Gain | 95% whole-week resampling interval | Range over allowed assignments |
| --- | ---: | ---: | ---: |
| Forecast, as planned | −0.273 | −1.326 to +0.812 | −0.659 to −0.051 |
| UTC date with follow-up | +0.431 | −0.762 to +1.560 | −0.090 to +0.559 |

The forecast with A helped on 24 of 46 measured dates. The 19 dates with a single
checked forecast gained 1.890 points on average. The 37 forecasts
on dates with two to four lost 0.089. The 109 on dates with five or
more lost 0.712. Dropping the busiest date, 23 June 2023, leaves
−0.314 per forecast and +0.442 per date. These are descriptive groups
on [reused dates](../../experiments/forward-pace/results/dates.csv).
Neither interval accounts for errors in forming the original tracks.

**3. What about the missing forecasts?** Of 221 unchecked cases,
45 had no later pace row in the window, 35 had no clear pulse estimate,
134 had no matching spacing and seven had more than one match at the
first opportunity. None of these gaps establishes
silence. Even the direction of the difference over all issued forecasts
is open. The missing cases would need an average gain of just **0.204**
to offset the observed loss. If each had a well-defined pace, the
[exact range](../../experiments/forward-pace/README.md#what-the-bounds-mean)
with no other assumptions about those paces is −2.596 to +2.363.

## Decision

Retire this fixed forecast. On 93 cases with a match in each time
direction the cue did better looking **back** (+0.656) than ahead
(−0.355). The earlier outcome can enter local history, so this is
only a timing warning. No comparison here identifies hearing, copying
or a response. The [listener question](../current/listener-summary.md)
stays open.

**Follow-up, 26 December 2026.** @ivan-magda [removed the earlier target](pace-time-direction.md) from local history in [#3153](https://github.com/DenisSergeevitch/whales2human/pull/3153). The backward advantage increased from 1.011 to 1.084 points on all 93 cases. The earlier target's inclusion cannot explain most of that difference.

The decisive improvement would be continuous, separately identified
tracks through the gaps, with a record of when B is hunting and when
its clicks could be measured. Choose whether the target is a typical
forecast or a typical encounter before looking at the next recordings.
