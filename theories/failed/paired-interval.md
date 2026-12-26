# A stretched ending was a poor warning of large movement errors

T-3353 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3353)

**Retire the warning.** Widening the forecast after a stretched ending
covered four more movements in 81 calls. Widening after every call
covered thirteen more and scored better even after paying for the extra
width. Widening only without a stretch also beat the warning.

[T-2667](paired-surprise.md) asked how much a whale's pace would change.
[#3346](https://github.com/DenisSergeevitch/whales2human/pull/3346)
measured the span of depths. Here we asked when to allow more uncertainty
about the next five seconds of signed movement. We kept the centre
of every forecast identical.

## What the warning bought

At the listener's last marked click plus one second, floored to a tenth,
predict a repeat of its last five seconds of movement. Measure depth
change between the first and last one-second medians, positive down.
Allow the previous absolute prediction error on either side, at least
10 cm. Add 10 cm on both sides when both tags show the fourth gap
longer than the third.

The [frozen plan](../../experiments/paired-interval-plan.md) targets 80%
coverage. Score is full width plus ten times the distance outside
the interval, in metres. Lower is better. These are proposed intervals
with no prior calibration. Average calls within date and dates equally.

| Widening rule | Coverage | Mean width, m | Score |
| --- | ---: | ---: | ---: |
| None | 70.15% | .9385 | 1.464902 |
| Stretched ending | 72.81% | .9970 | 1.455692 |
| Every call | 82.22% | 1.1385 | 1.439171 |
| Only without stretch | 79.56% | 1.0799 | 1.448381 |
| Rotate flags one call within tag | 74.05% | .9970 | 1.490589 |
| Fixed 10 cm radius | 37.37% | .2000 | 2.217148 |
| Last movement error grew | 75.85% | 1.0462 | 1.471095 |

The baseline missed 11 of 29 stretches and 21 of 52 other calls.
The warning converted four misses into hits, all on March 31.
Only one of those four improved the score. On S19A lines 2222 → 2509,
the error exceeded the original radius by 1.1 cm. Covering that miss
saved .111 in penalty for .200 extra width. Conversely, on 2667 → 2737
the error was .669 m. Even the widened radius of .501 m missed,
but it saved .800 in score. All three April wins were still misses.

| 2015 | Calls | Stretches | Score wins / ties / losses vs baseline | Gain |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 4 | 1 | 0 / 3 / 1 | −.050000 |
| March 31 | 50 | 24 | 5 / 26 / 19 | −.003852 |
| April 1 | 27 | 4 | 3 / 23 / 1 | .081481 |
| Total, equal dates | 81 | 29 | 8 / 52 / 21 | .009210 |

## Attempts to break the result

The gain was 0.63%. Four of eight date sign flips reached it.
Dropping April 1 reversed it (−.026926). Dropping March 19 or 31
gave .038815 or .015741. Omitting one retained call ranged from
−.0000018 to .025877. Removing any one of B lines 2629, 2676 or
2737 effectively erased the gain. Equal calls also favoured always
widening (1.240726 vs 1.311416 warning and 1.333730 baseline).
The earlier target, which includes the call, gave .005010 gain.

| Single change | Gain over corresponding baseline |
| --- | ---: |
| Means | .009068 |
| Issue half a second earlier / later | −.004830 / .005318 |
| Clock tolerance .10 s | .009210 |
| Widen by 5 / 20 cm each side | .006630 / .001957 |
| Minimum radius 5 / 20 cm | .015143 / −.001411 |
| Ten-second spacing / no thinning | .000575 / .006266 |

Only spacing changed membership. Ten seconds dropped 33 and added 12.
No thinning added 42. Planting the centre and a point 30 cm above
the upper limit before scoring gave the predicted −.20 and +.80 on
changed cases and zero otherwise under the main rule.

## Limits and replay

The [archive screen](../../experiments/paired-interval-archive.md)
found no new qualifying pair. Exploratory reuse of Dominica Sperm Whale
Project observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Earlier outcomes known, simultaneous views including S01 grouped by
date, no fitting or holdout. Plan unchanged.

[T-2670](paired-context.md) linkage gave 245 matches. Role checks
removed 107, disputed attribution four and other click counts eleven.
All 123 passed sensor and flag checks. Spacing removed 42 overlapping
targets. Another mark began on B in 65 retained targets. A wearer
credit on A and a compatible nonfocal annotation on B cannot verify
identity, direct arrival, hearing or causality.

[Replay](../../experiments/README.md#paired-interval) prints individual
exclusions and forecasts. An independent calculation from the CSV and
pressure files matched all 81 line pairs, ticks, flags, histories,
targets and all nine sets of radii, coverage and scores within 1e-10.
Following the [listener guide](../current/listener-summary.md), test
against blanket widening on unused paired dives with both endings,
continuous raw audio, synchronized depth and verified callers and arrivals.
