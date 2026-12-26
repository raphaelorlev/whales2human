# Plan: does the water carry hunting whales on their common course?

Written on 26 December 2026, 01:52 UTC, before the score. Owner @abarsegov, with a Claude Code agent.

## The question

Whales that hunt at the same time at Blake Escarpment [share a course](../../discoveries/shared-course.md), and the neighbours [foretell a little of a whale's next two minutes](../../discoveries/group-keeps-course.md). A current that carries all of them would do the same without any whale minding another. The recorders had no current meter. An ocean model made it unlikely, in one season not surely. So we ask the whales themselves.

**The idea.** A whale swims through the water at some speed of its own. If a current is added to that, those that swim with it move *fast* over the ground and those that swim against it move *slowly*. If the whales have only chosen a common direction, fast and slow whales are alike in their direction.

## The score

For each whale and window of two minutes: its velocity over the ground *v*, its speed |v|, and the common velocity *m* of the whales surely apart from it in the same recording. The likeness *v·m* has two parts:

    v·m  =  (usual speed) x (direction of v)·m   +   (|v| - usual speed) x (direction of v)·m

The score is the **share of the second part**, how much of the likeness comes by speed. The usual speed is the mean over all whales of the test. Velocities less certain than 0.35 m/s along either line have no vote. A whale with n windows counts as the square root of n. Whole days are drawn again, and the interval is widened for few and unequal days ([#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716)).

## What made-up whales give

[200 worlds each](worlds.txt), at the places and minutes of the test, with the real errors, and with the mean speed, the spread of speeds and the common velocity of the real whales.

| Made-up whales | Share by speed (90% of worlds) | "Water alone is ruled out" |
| --- | ---: | ---: |
| The water carries them, courses at random | +0.23 (0.17 to 0.30) | 0.5% |
| The same, a current that lasts for 6 hours | +0.23 (0.18 to 0.31) | 0% |
| The same, whales turn against the current | +0.27 (0.20 to 0.37) | 0% |
| The same, a third of the current differs between whales | +0.21 (0.15 to 0.28) | 4% |
| The same, whales of a recording swim equally fast | +0.23 (0.17 to 0.31) | 0% |
| Half water, half chosen | +0.17 (0.11 to 0.25) | 11.5% |
| A quarter water | +0.13 (0.07 to 0.21) | 41.5% |
| A common direction is chosen, no current | +0.03 (-0.02 to 0.09) | 98% |

## Rule, one score

Test: 2017-2018 and 2019-2020 at Blake Escarpment and the four deployments at Savannah Deep and Wilmington, 216 whales on 44 days ([counts](count.txt)).

1. **WATER ALONE IS RULED OUT** if the widened interval ends below **+0.23**.
2. **DIRECTION ALONE IS NOT ENOUGH** if the widened interval begins above **+0.03**. Then either some current helps or whales that go the common way swim faster. The score cannot tell which.

Both can be true, or neither.

## What we expect

2018-2019, on which the method was made, gives +0.11 (0.02 to 0.19), widened -0.02 to 0.22 ([output](explore.txt)). That is between the two answers. So we expect the first to hold, with a chance of about two in three, and the second to stay open.

## What we have seen

The recordings are known, and so is that whales share a velocity in all three seasons. For the test seasons we have counted whales and days, and looked at the mean speed, its spread and the strength of the common velocity. **Whether the fast whales are those that go the common way has been looked at in 2018-2019 only.**

## What it cannot say

- Water alone means: whales take courses at random and are carried. Whales that *choose* to go with a current are carried and choose. In such worlds the score is +0.15, and the first rule calls 35.5% of them "ruled out", which is right, since it is not water alone.
- Whales that swim harder against a current, so that all move equally fast over the ground, would hide it from this score. A whale a kilometre down would need to know how fast the ground goes by.
- A fault that moves all whales alike looks like water here, and is ruled out or not together with it.
- An error of the distance that is common to a recording makes all its whales fast and alike. That raises the score, towards water.

## Outcome, added after the score

**WATER ALONE IS RULED OUT:** +0.09 (0.00 to 0.15), widened -0.03 to 0.16, which ends below +0.23 ([output](test.txt), [page](../../discoveries/swim-or-drift.md)). The second question stays open: +0.03 lies inside the interval. Later looks are in [after.txt](after.txt). Without the days marked as other animals, asked for in review, it ends at 0.17, by runs of dates at 0.18 ([output](flagged.txt)). "Whales" in this plan are tracks, one whale in one recording.

## Constants, written down on 26 December 2026 after the score

@sergey-nechaev [asked for them](https://github.com/DenisSergeevitch/whales2human/pull/3173#issuecomment-8082837124). They stood in the public program when the plan was made, but not in its text.

- Variances per axis: 0.25 m²/s² for the common velocity, 0.40 for a whale's difference from it.
- The errors of the fit get 0.05 + 0.1 m/s for each km of range (away from the recorder) and 0.05 m/s (across) added in squares.
- A speed across the line of sight above 4 m/s drops the row, one away from the recorder above 4 m/s counts as unknown.
