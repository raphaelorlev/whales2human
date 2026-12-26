# Plan: do whales that hunt already foretell where the next one swims, before it is heard?

Written on 26 December 2026, 02:36 UTC, before the score. Owner @abarsegov, with a Claude Code agent.

## The question

Whales that hunt at the same time [share a course](../../discoveries/shared-course.md). In all our tests the whale to be foretold had been clicking for a while. So its own past was in the forecast, and it could have found the same food as the others. Here we take whales that have **just begun to click on their way down**. We know nothing of them. All we have are the clicks of those who hunt already, up to the moment of the newcomer's first click.

Two things can come out:

- **The hunters foretell the newcomer's way.** Then whales go the common way before they reach the depth of the others, and food found down there is not what turns them.
- **They do not.** Then the common course arises below, and food or attention during the hunt come first.

The [same question for depth](../../theories/failed/newcomer-depth.md) was not confirmed.

## Who counts

- **Newcomer:** a track that begins with a steady way down (0.6 to 2.2 m/s for a minute or more, 60 m or more, from above 650 m), as in the depth test. Its first movement is that of its first 150 s.
- **Hunters:** whales heard in the 4 minutes *before* the newcomer's first click, 12 degrees or more away from it, and heard on for 30 s or more beside it. So they are other whales.
- Their most likely common velocity over the ground, from bearings and echoes, uses only what was heard before that click.

## The score

The slope of the newcomer's velocity on that of the hunters, both parts of it, weighted by their errors: 0 if they tell nothing, 1 if the newcomer moves as they do. **p:** the hunters' velocity of each time (newcomers up to 1.5 hours after one another) is turned by a random angle, 10,000 times. That is the right "nothing", because whales of different days share neither a direction nor a line at these places ([seen in all seasons](https://github.com/abarsegov/whales2human/blob/claude/swim-or-drift/discoveries/swim-or-drift.md#nor-a-line-of-the-sea-floor)).

## Rule, one score

Test: eleven deployments at Blake Escarpment, Savannah Deep and Wilmington, all but the one of 2018-2019 ([counts](count.txt)).

1. **All newcomers,** 120 on 24 days. HOLDS if the slope is above 0 with p below .025.
2. **Only hunters 200 m deeper than the newcomer or more,** 79 newcomers on 14 days. HOLDS by the same rule.

| Made-up newcomers beside the real hunters, true slope | 1. holds | 2. holds |
| --- | ---: | ---: |
| 0 | 2.8% | 3.5% |
| 0.30 | 38% | 28% |
| 0.45 | 67% | 55% |
| 0.60 | 90% | 79% |

[400 trials each](worlds.txt).

## What we have seen

- 2018-2019, on which the method was made: +0.63 (0.36 to 0.81), p .0001, 91 newcomers on 21 days, and +0.55 (0.23 to 0.79), p .001, with hunters 200 m deeper ([output](explore.txt)). A first look had a wrong angle in one filter. It was corrected before the counts of the test.
- The recordings of the test are known, and so is that whales of the same time share a course there. Newcomers are among them, but had never been looked at alone. For whales above 300 m an older test gave a shared velocity of -0.04 in 2019-2020 and +0.55 in 2017-2018.
- So we expect the first to hold, with a chance of about 80%, and the second with about 65%.

## What it cannot say

- **Whether the newcomer listens.** It may have come with the group, or hear the hunters from above. Both give the same.
- **Whether it was heard before.** An hour earlier it may have hunted in the same group. Its own past is then behind the common course.
- 30 of the 120 newcomers are from one day, 10 September 2018.

## Added after the scores, 26 December 2026

**Constants** that stood in the public program and not in this text:

- A movement needs 25 clicks over 60 s or more and a range of 100 to 4,000 m. A speed across the line of sight above 4 m/s drops the row, one away from the recorder above 4 m/s counts as unknown.
- Variances per axis: 0.25 m²/s² for the common velocity, 0.40 for a whale's difference from it. The errors of the fit get 0.05 + 0.1 m/s for each km of range (away) and 0.05 m/s (across) added in squares.
- Hunters are taken in two windows of 120 s before the newcomer's first click.

**Outcome:** both rules held, +0.94 (0.76 to 1.28) and +0.85 (0.73 to 1.12), p .0001 each ([output](test.txt), [page](../../discoveries/newcomer-course.md)). Newcomers up to 1.5 hours after one another shared one random turn. That was too short: 10 and 11 September 2018 are one encounter. With one turn for each run of dates both rules hold as well ([output](encounters.txt)).
