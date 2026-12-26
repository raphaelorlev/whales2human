# Plan: do other whales foretell how fast a hunting whale comes nearer or goes away?

Written on 2026-12-26, 01:19 UTC, before this speed was set beside another whale's in any season but 2018-2019. Owner @abarsegov, with a Claude Code agent.

**Why.** We found that the clicks of its neighbours foretell where a hunting whale goes in the next two minutes ([T-1522](../../discoveries/group-keeps-course.md), [T-1254](../../discoveries/shared-course.md)). All of that rests on **one half of the movement:** the speed across the line of sight, from the change of bearing. The other half, the speed away from the recorder, comes from the delay of the echo off the surface. Nobody has scored it. If whales really share a velocity, it must show there too, and in one place no fault of the bearings can make it.

**Question.** Does the velocity of its neighbours now foretell the speed of a whale away from the recorder in the next two minutes, beyond

- its own velocity in the last four minutes and in the whole recording so far,
- the velocity of all whales heard there up to 1.5 hours before,
- the usual velocity at the place (one arrow for all days),
- and what a fault of the instrument would do: all whales nearer, or all further, as seen from the recorder?

**Data.** Whales tracked at our eight deployments of four-channel landers, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), after [`echo_check.py`](../adeon/echo_check.py), cut into windows of two minutes ([table](windows.csv.gz), made by `velocity.py table`). A case is a whale in two windows in a row with at least one neighbour in the first. Neighbours are whales heard at the same time for 120 s or more and 12 degrees away or more, so no whale is its own neighbour.

| | Cases | Days | Worth as many equal days | Without days of other animals |
| --- | ---: | ---: | ---: | ---: |
| 2018-2019, Blake Escarpment, for choosing | 762 | 28 | 13.2 | 579 |
| **Test: 2017-2018, 2019-2020 there, and four deployments at Savannah Deep and Wilmington** | **1,121** | **43** | **9.7** | **1,092** |

**Seen before.** These recordings are spent for other questions. In the test seasons we know depth, distance, pace and the speed *across* the line of sight, which neighbours foretell. Of the speed away from the recorder we have seen only how large it is and how large its errors are. The season 2018-2019 was looked at freely: [every look](explore-as-scored.txt).

**Measure** ([`velocity.py`](velocity.py)). Each forecast is a most likely velocity over the ground, made from measured speeds with their errors, then seen along the line of sight of the whale. The base (own past, older whales, place, instrument) is fitted on 2018-2019 only. **The slope** says how much of what the neighbours add beyond the base comes true: 0 if nothing, 1 if all. Weights of the cases by the error of the measured speed. Interval: whole days drawn, then widened for few and unequal days by the rule of [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716).

**Rule, scored once,** on all test deployments together:

- **NOT SHOWN:** the widened interval of the slope reaches 0.
- **LEANS ON DAYS OF OTHER ANIMALS:** it does not, but does without the days on which other animals may have clicked ([rule](../which-animal/README.md#which-days)).
- **HOLDS:** both stay above 0.

We foretell HOLDS, with a slope between +0.3 and +0.8. In 2018-2019 it is +0.62 (0.22 to 0.99, widened 0.07 to 1.12), and +0.68 without days of other animals.

**Could it fail, and could we see it?** Made-up whales in the places, minutes and errors of the real ones, 200 worlds each ([output](worlds-as-scored.txt)):

| World | Slope | Found in | With one velocity of older whales and neighbours in the base |
| --- | ---: | ---: | ---: |
| Whales share as much velocity as in 2018-2019, for about an hour | +0.61 | 96% | +0.55 (0.31 to 0.82) |
| The same, for about four hours | +0.44 | 74% | +0.32 (0.06 to 0.56) |
| Half as much in common | +0.48 | 74% | +0.43 (0.17 to 0.71) |
| A third as much | +0.39 | 55% | +0.35 (0.08 to 0.64) |
| Only what the place gave 45 minutes before | +0.19 | 14% | +0.17 (−0.06 to 0.38) |
| Every whale keeps a velocity of its own, nothing shared | +0.02 | 0.5% | +0.01 |
| Nothing shared, but a fault of the instrument moves all whales of a recording | −0.01 | 1% | −0.02 |

**No vote, printed with the score:** how much of the squared error goes away, the whole velocity (half of it is known to work), the speed across alone, each season, neighbours 30 and 60 degrees away or more, the hour before *and after* in the base, one velocity pooled from older whales and neighbours in the base, neighbours from their bearings alone, the two minutes after the next two, without the heaviest day, and whales of other days in the place of the neighbours.

**Cannot say, whatever comes out.**

- **That whales attend to each other.** In all these worlds they do not, and the neighbours foretell all the same, as fresh samples of a velocity that changes within hours. This is true of the last column too, so a slope there is no sign of attention either.
- **That it is the whales that move.** Water that carries all of them would do the same. We tried to take the current of the day from two ocean models, and they do not agree with each other from day to day.
- Bearings are smoothed over 15 clicks and delays over 5, so a window knows a few seconds of the next. The look at the two minutes after the next two is free of this.

## Outcome of the first score, withdrawn

**This score did not follow the plan, see [below](#the-first-score-broke-the-plan-twice).** HOLDS, narrowly: +0.79 (0.30 to 1.01, widened 0.01 to 1.15), and +0.77 (0.27 to 1.00, widened 0.01 to 1.12) without days of other animals ([output](test-as-scored.txt), [page](../../theories/current/whole-velocity.md)). With other random numbers for the widening the first lower end stays above 0 every time, the second in five of nine ([later looks](after-as-scored.txt)). **Not foretold:** whales of other days in the place of the neighbours give +0.20 and not 0, and two days in a row carry half of the weight.

## Constants, written down on 26 December 2026 after the score

@sergey-nechaev [asked for them](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958). They stood in the public program when the plan was made, but not in its text.

- A window of two minutes needs 25 clicks over 75 s or more and a range of 150 to 4,000 m. A speed across the line of sight above 4 m/s drops the row, one away from the recorder above 4 m/s counts as unknown.
- The errors of the fit get 0.05 + 0.1 m/s for each km of range (away) and 0.05 m/s (across) added in squares.
- Variances per axis: 0.25 m²/s² for the common velocity, 0.40 for a whale's difference from it, 0.10 for the change of one whale between windows.
- A case weighs 1 / (error² + 0.35 m²/s²).
- The units of the rule were station-days in UTC. **That was a mistake of the plan:** 10 and 11 September 2018 are one encounter. [With whole encounters](encounters-as-scored.txt) the rule is not met.

## The first score broke the plan twice

Written on 26 December 2026, 14:14 UTC, before anything was scored again. @DenisSergeevitch [found both](https://github.com/DenisSergeevitch/whales2human/pull/3166#pullrequestreview-6514745428).

1. **Who is a neighbour.** The plan says 12 degrees away or more and heard at the same time for 120 s or more. The program took the flag of [`heading.read`](../adeon/heading.py), which asks for 5 degrees and 20 s. Nothing stricter stood before it.
2. **What is known at the time of the forecast.** The forecast is a velocity over the ground, and the program looked at it along the bearing of the *next* window, which is not known yet. It changes by up to 33 degrees.

**Scored again once, with the rule and the measure above unchanged:** neighbours as the plan says, from both whole tracks of a recording, and every forecast seen along the bearing of the last window. The base is fitted on 2018-2019 in the same way. The verdict of the plan is the one that comes out of this. Beside it stand whole encounters and runs of dates as units, which were found to be the right ones after the first score. The first score stays on the page and can be made again with `python3 velocity.py test as-scored`.

**What we know when we write this:** the first score, +0.79, its widened interval of 0.01 to 1.15, and that whole encounters do not show it. Fewer pairs can only make the interval wider, so NOT SHOWN is what we expect.

## Outcome of the second score

**NOT SHOWN.** +0.73 (0.24 to 0.93), widened −0.03 to 1.05, and +0.72 (0.22 to 0.94), widened −0.02 to 1.04, without days of other animals ([output](test.txt)). With runs of dates −0.19 to 1.10 ([output](encounters.txt)). The test has 989 cases on 33 days, worth 8.7 equal days, in place of 1,121 on 43. In made-up whales a common velocity as large as in 2018-2019 would be found by the corrected program in 94% of 200 worlds, half as much in common in 71% ([output](worlds.txt)). The slope is as large as we foretold. One encounter with half of the weight makes the interval wide. Every later look, from the bearings of the neighbours alone to the usual velocity of a season, is in [after.txt](after.txt) and [test.txt](test.txt).
