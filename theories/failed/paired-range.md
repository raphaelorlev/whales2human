# A stretched ending did not predict a quarter less depth range

T-3346 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3346)

**Retire the forecast.** Over 81 calls, predicting a narrower band of
depths after a stretched final gap increased mean absolute error by
10.00 cm compared with repeating the range before the first click.
The most recent five seconds of listener movement gave the lowest
error among the planned forecasts on each of the three dates.

## Why measure the whole range?

A whale can turn and finish near its starting depth.
[#3336](https://github.com/DenisSergeevitch/whales2human/pull/3336)
measured signed displacement. Here we take five consecutive
one-second median depths and subtract the shallowest from the deepest.
Only **11 of 81** future ranges exceeded the absolute change between
first and last medians. On most of these windows the new measure
captured no extra movement. It also misses turns within seconds.

The [plan](../../experiments/paired-range-plan.md) froze a forecast
at the end of the five-click annotation on B plus one second, floored
to tenths. Predict the next five seconds by repeating the five-second
range immediately before B's first marked click. When both annotations
show gap four longer than gap three, reduce that forecast by 25%.
The recent control repeats the range ending at forecast time, so
it can already include movement during the call.

| 2015 | Calls | Stretched | Before call | With timing | Recent | Helped / tied / hurt vs before |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 1 | .407011 | .380559 | .285679 | 1 / 3 / 0 |
| March 31 | 50 | 24 | .295001 | .532554 | .213074 | 8 / 26 / 16 |
| April 1 | 27 | 4 | .364337 | .453275 | .303182 | 1 / 23 / 3 |
| Equal dates | 81 | 29 | .355450 | .455463 | .267312 | 10 / 52 / 19 |
| Equal calls | 81 | 29 | .323644 | .498622 | .246695 | 10 / 52 / 19 |

Errors are in metres. Equal dates decides. On March 31, lines
2030 → 2315, the pre-call range was 1.427 m and the next was 1.047 m.
Predicting 1.070 m worked well. On the other listener tag, lines
2518 → 2231, the range stayed near 5.674 m. The forecast of 4.256 m
missed by 1.419 m. All six stretches on that listener tag (090a)
hurt. A proportional adjustment can cost most during steady fast travel.

## Could the conclusion reverse?

The timing rule beat unconditional contraction (.780542 m), contraction
only without a stretch (.680529), expansion on stretches (.473933)
and rotation by one call within tag (.479979). It still lost to both
unadjusted histories. Applying the label to predict the pre-call range
from the previous window also raised error, by 12.15 cm.

Seven of eight date sign flips reached or exceeded the observed gain
(before minus timing). Three dates give little resolution. Dropping
one date left 3.12–16.32 cm excess error, with the smallest penalty
when March 31 was omitted. Dropping one call left 8.69–10.88 cm.
Planted targets equal to each forecast recovered both extremes of
the per-call error difference before observed scoring.

| Change | Extra error with timing, cm |
| --- | ---: |
| Means | 10.83 |
| Issue half a second earlier / later | 10.26 / 9.80 |
| Clock tolerance 0.10 s | 10.00 |
| Reduce by 50% / 10% | 24.19 / 2.32 |
| Ten-second spacing / no thinning | 10.79 / 9.98 |
| Absolute endpoint change throughout | 10.06 |

Only spacing changed membership. Ten seconds lost 33 and added 12
(60 kept). Unthinned scoring restored all 42 excluded overlaps.

## Scope and replay

The [Kaikōura and Taiwan screen](../../experiments/paired-range-archive.md)
found no new qualifying pair. We reused Dominica Sperm Whale Project
observations via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Previous outcomes were known. S01, simultaneous tags and excerpts
share dates. No training, holdout or rule change.

Of 245 matches under [T-2670](paired-context.md), 107 failed role
checks, four had disputed attribution and 11 other click counts.
All 123 passed flag and sensor checks. Spacing left 81 disjoint
targets within listener tag. Another mark started on B during 65
targets. Retrospective wearer credits and nonfocal matches cannot
establish direct arrival, caller identity, hearing or causation.

[Replay](../../experiments/README.md#paired-range) prints individual
links, exclusions, histories, forecasts, errors and later starts.
A separate calculation from CSV and pressure files matched all 81
line pairs, ticks, flags, ranges and seven main forecasts and errors
within 1e-10. This checks arithmetic on the same dates. Following the
[listener guide](../current/listener-summary.md), seek both endings
on unused dives with continuous sound on both tags, synchronized depth,
verified callers and arrivals. Keep recent movement as a competitor.
