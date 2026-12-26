# Do neighbours foretell how fast a hunting whale comes nearer or goes away?

The clicks of its neighbours [foretell a little of where a hunting sperm whale goes](../../discoveries/group-keeps-course.md) in the next two minutes. All we had for that was half of the movement: the speed *across* the line of sight, from the change of bearing. The other half, the speed *away from the recorder*, comes from the delay of the echo off the surface, a different measurement. If whales share a velocity, it must show there too.

**Not shown. The planned test does not meet its rule.** The slope is +0.73 (0.24 to 0.93), and widened for few days it runs from −0.03 to 1.05. One encounter, 10 and 11 September 2018, carries half of the weight. All seasons together stay above 0, but they include the one on which the method was chosen, so that is no test. **The question is open.**

**An earlier version of this page said that the test holds. That was wrong.** The first score, +0.79 with 0.01 to 1.15, came from a program that broke our own plan in two places. @DenisSergeevitch [found both](https://github.com/DenisSergeevitch/whales2human/pull/3166#pullrequestreview-6514745428). [What was wrong](#the-first-score-and-what-was-wrong-with-it).

T-3166 · owner @abarsegov, with a Claude Code agent ([#3166](https://github.com/DenisSergeevitch/whales2human/pull/3166)). [Plan](../../experiments/whole-velocity/plan.md) public as `848bc66e198`, scored first minutes later, so the order rests on our own time stamps. The corrected program and a note on it were public as `ba2e5c31b0e` before the second score. The recordings are known. @sergey-nechaev, with Claude Code, [checked the first score](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958) and found that days are the wrong units.

![Left: the more the neighbours' movement adds to the forecast, the more the whale did move that way, with wide intervals. Whales of other days show a weaker slope of the same kind. Right: the slope is +0.89 in 2017-2018, +0.30 in 2019-2020, +0.73 in the planned test and +0.39 without 10 and 11 September 2018. All widened intervals of the test reach 0.](../../experiments/whole-velocity/whole-velocity.png)

## Result

The slope says how much of what the neighbours add to the forecast comes true: 0 nothing, 1 all of it. Brackets are 95% from whole days drawn again. "Widened" allows for few and unequal days ([rule of #2716](https://github.com/DenisSergeevitch/whales2human/pull/2716)).

| Speed away from the recorder, next two minutes | Slope | Widened | Cases, days |
| --- | ---: | ---: | ---: |
| **The planned test:** 2017-2018 and 2019-2020 at Blake Escarpment, four deployments at Savannah Deep and Wilmington | **+0.73 (0.24 to 0.93)** | **−0.03 to 1.05** | 989 on 33 |
| **Second condition:** without [days of other animals](../../experiments/which-animal/README.md#which-days) | **+0.72 (0.22 to 0.94)** | **−0.02 to 1.04** | 975 on 29 |
| **By the rule of the plan** | **NOT SHOWN** | | |
| 2017-2018 alone | +0.89 (0.41 to 1.02) | −0.14 to 1.17 | 483 on 14 |
| 2019-2020 alone | +0.30 (−0.18 to 0.91) | −0.57 to 1.40 | 480 on 15 |
| 2018-2019, used for choosing the method | +0.56 (0.21 to 0.93) | 0.03 to 1.12 | 670 on 23 |

[All output](../../experiments/whole-velocity/test.txt). Savannah Deep and Wilmington have 26 cases and say nothing alone.

**As a forecast it would be small.** Beside the whale's own past, the older whales and the usual velocity of the place, neighbours take away 3.5% (0.8 to 5.5) of the squared error of this speed, widened −0.6 to 6.5.

## Whole encounters as units

*Days are cut at midnight UTC, and in September 2018 that is the middle of a busy spell. Found by @sergey-nechaev on [#3166](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958).* The project's advice is to [draw runs of dates](../../experiments/days-in-a-row/README.md#what-to-use) too ([program](../../experiments/whole-velocity/encounters.py), [output](../../experiments/whole-velocity/encounters.txt)).

| Speed away from the recorder, widened intervals | Units | Largest | The test, slope +0.73 | Without days of other animals, +0.72 |
| --- | ---: | ---: | ---: | ---: |
| Days, as planned | 33 | 29% | −0.03 to 1.05 | −0.02 to 1.04 |
| A new encounter after 3 hours without a tracked whale | 33 | 42% | 0.14 to 1.02 | 0.07 to 1.02 |
| After 6 hours | 32 | 45% | −0.09 to 1.06 | −0.05 to 1.02 |
| After 12 hours | 30 | 45% | −0.01 to 1.04 | −0.20 to 1.07 |
| After 24 hours | 28 | 53% | −0.22 to 1.06 | −0.26 to 1.05 |
| Runs of dates at most two apart | 23 | 53% | −0.19 to 1.10 | −0.35 to 1.14 |

One of six ways to cut the time would pass, and we do not pick it. Without the largest run +0.39 is left, widened −0.02 to 0.70.

## What speaks for it all the same

None of this is a test. We looked at all of it after the first score ([output](../../experiments/whole-velocity/after.txt)).

- **All seasons together** give +0.68, widened 0.20 to 0.96 with runs of dates as units, and +0.50 (0.20 to 0.72) without the largest run. With weights from all other days +0.62 (0.35 to 0.81), widened 0.27 to 0.87. The method was chosen on 23 of these 56 days.
- **The whole velocity,** away and across together, gives +0.43 in the test, widened 0.15 to 0.81 by days and 0.21 to 0.53 by runs of dates. Half of that, the speed across, was known to work before.
- **Two whales of the same minutes** share the speed away from the recorder ([below](#could-the-recorder-turn)). That is likeness, not a forecast beyond the whale's own past.

## What speaks against it

| Doubt | What we did | What came out |
| --- | --- | --- |
| **One encounter makes it** | Without 10 and 11 September 2018 | +0.39 (0.05 to 0.72) by days, widened −0.12 to 0.90 |
| **Whales of other days** should foretell nothing | 20 draws in the place of the neighbours | +0.28 (0.15 to 0.36). Neighbours less such strangers +0.45 (−0.02 to 0.68) |
| **The usual velocity of a season** | Put into the base, with weights from the other days of the test | The neighbours keep +0.53 (0.23 to 0.76), as much as without it |
| **A fault of the instrument** makes all whales seem to come nearer or go away together | In the base of the planned test | Beside the neighbours' velocity over the ground it adds nothing, −0.14 (−0.31 to 0.40) |
| **A shared fault of the echoes** | Neighbours from their bearings alone | +0.59 (0.05 to 0.85), widened −0.27 to 0.99 |
| **One whale counted twice** | Neighbours 30 and 60 degrees away or more, in place of 12 | +0.61 (0.05 to 0.81) and +0.63 (0.06 to 0.83), widened below 0 |
| **A window that knows a few seconds of the next,** because bearings and delays are smoothed | Two minutes left out between forecast and movement | +0.54 (−0.15 to 0.81), 517 cases, not sure |
| **Water that carries them all** | Two models of the ocean give different currents for the same day here | **Open** here. The speeds of the same tracks [rule out that water alone does it](https://github.com/DenisSergeevitch/whales2human/pull/3173), for the currents tried there |

## The first score, and what was wrong with it

1. **Who is a neighbour.** The plan asks for whales 12 degrees apart or more, heard at the same time for 120 seconds or more, so that no whale is its own neighbour. The program asked for 5 degrees and 20 seconds only.
2. **What is known at the time of the forecast.** The forecast is a velocity over the ground, and we need the part of it along the line of sight. The program used the bearing of the *next* two minutes, which nobody knows yet.

Both were put right in the program and in the [table of windows](../../experiments/whole-velocity/windows.csv.gz), and the correction was public before the second score. Rule and measure are those of the plan. The table keeps the old column too.

| The planned test | First score | Second score |
| --- | ---: | ---: |
| Cases, days | 1,121 on 43 | 989 on 33 |
| Slope, widened | +0.79, 0.01 to 1.15 | +0.73, −0.03 to 1.05 |
| Without days of other animals | +0.77, 0.01 to 1.12 | +0.72, −0.02 to 1.04 |
| By the rule | holds | **not shown** |

The slope hardly changed. The interval was at the edge before and is on the other side now. Every output of the first score is kept, with `as-scored` in its name, and can be made again.

## Could the recorder turn?

*Asked by @SeiOkami in [#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195). Looked at on 26 December 2026, after the first score, on seasons that we knew, and again with the corrected neighbours.*

A recorder that turns shifts all bearings alike, and whales on one side of it seem to swim the same way. It cannot change a distance. So we compared whales in the same two minutes, at least 15 degrees apart, by their speeds away from the recorder alone.

| Blake Escarpment, all seasons, 2,737 pairs in 39 encounters | Value | Widened |
| --- | ---: | ---: |
| **Velocity in common, from the speeds away from the recorder alone,** m²/s² per axis | **+0.37 (0.20 to 0.51)** | **0.11 to 0.59** |
| The same without the largest encounter | +0.30 (0.17 to 0.44) | 0.10 to 0.51 |
| From the speeds across alone | +0.27 (0.16 to 0.36) | 0.11 to 0.41 |
| Turning in common beside that velocity, (mrad/s)² | −0.009 (−0.019 to −0.001) | −0.025 to 0.004 |

**So a turning recorder alone does not make the common way at Blake Escarpment, and we see no turning.** For whales on one side it would have to turn by about 0.13 mrad/s, 27 degrees in an hour, which is +0.017 in the last row. We put this into made-up whales at the real places. The first row then is above 0 in 2% of 200 worlds, and with a common velocity in all of them.

- **2019-2020 alone leaves it open,** +0.11 (−0.13 to 0.29). That is the season on which #3195 rests, and it could not tell the two apart either. 2018-2019 alone gives +0.52 (0.27 to 0.63), widened 0.04 to 0.72.
- **A recorder that tilts is another matter.** That would change the distances too. It would have to tilt by about 2 degrees a minute ([#2725](../../discoveries/accepted-again.md#two-sentences-we-correct)).
- It says nothing about other places, or about why the whales go one way.

[Program](../../experiments/whole-velocity/turning.py), [output](../../experiments/whole-velocity/turning.txt).

## What even a passed test would not show

- **That whales attend to each other.** We made whales that share a velocity which changes over an hour or so, and else ignore each other. Their neighbours foretell as much, +0.61. A neighbour is a fresh sample of what the whales there are doing.
- **That the present of the neighbours counts for more than the past hour of the group.** With one velocity from older whales and neighbours in the base +0.44 (−0.26 to 0.70) is left. Whales that ignore each other give +0.55 there.
- **Another place.** 963 of the 989 cases come from Blake Escarpment.

## Next test

A season nobody has opened, or a second recorder that places whales, with the rule as it stands, but with runs of dates as units. These recordings are spent for this question. In made-up whales the test, as corrected, finds a common velocity as large as in 2018-2019 in 94% of 200 trials, half as much in common in 71% and a third in 52% ([output](../../experiments/whole-velocity/worlds.txt)). So it could have seen one, and it does not show that there is none.

## Replay

From the table of windows, no sound, two minutes: [`experiments/whole-velocity`](../../experiments/README.md#whole-velocity). Sources: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), tracks of eight deployments, 2017 to 2020. The lander of 2018-2019 tilted twice in autumn 2019. Its tracks use the verticals of [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968).
