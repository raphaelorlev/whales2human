# Second plan: does a whale that has just begun to click swim towards those that hunt already?

Written on 26 December 2026, 02:49 UTC, before the score. Owner @abarsegov, with a Claude Code agent. Same table and the same newcomers as the [first plan](plan.md), whose score is known: newcomers swim the common way.

## The question

Clicks of a hunting whale tell others where it hunts. If whales use that to find food, a newcomer should head **for the hunters**, whatever way the group goes. Swimming beside them on the common way needs no such thing.

## The score

The newcomer's velocity in its first 150 s is explained by two things at once: the common velocity of the hunters, and the unit vector from the newcomer to them, as they were just before its first click. The second part is the speed **towards the hunters** in m/s. Newcomers swim at about 1.1 m/s in the middle. Hunters 0.2 to 6 km away count. Two targets, both have a vote: the middle of the hunters, and the nearest one.

Intervals draw days, 95%, and are widened for few and unequal days as in the first plan.

## Rule, one score for the eleven other deployments

- **They go to the hunters:** both widened intervals lie above 0.
- **Going to them at 0.30 m/s or more is ruled out:** both widened intervals end below +0.30, about a quarter of a newcomer's speed.
- Otherwise not decided.

| Made-up newcomers beside the real hunters go to them at | Seen (90%) | "Ruled out" | "They go to them" |
| --- | ---: | ---: | ---: |
| 0 m/s | -0.01 (-0.13 to 0.14) | 84% | 1% |
| 0.15 | +0.14 | 27% | 23% |
| 0.30 | +0.29 | 1% | 81% |
| 0.45 | +0.44 | 0% | 99% |

For the middle of the hunters alone, 400 tries each. The nearest one is alike ([output](worlds-join.txt)). [Counts](count-join.txt): 120 newcomers on 24 days, worth about 10 equal ones.

## What we have seen

- 2018-2019: -0.01 m/s (-0.16 to 0.16) to the middle, +0.02 (-0.14 to 0.19) to the nearest ([output](explore-join.txt)). So we expect "ruled out", with a chance of about 75%.
- In the test seasons we know the first score and the places of newcomers and hunters. The direction to the hunters was never compared with where a newcomer swims.
- Earlier questions about coming nearer were about whales that hunted already: [no steering to one gap](../../theories/failed/gap-keeping.md).

## What it cannot say

- Going to them more slowly than 0.30 m/s, or later in the dive than the first 150 s.
- A whale may have gone to the others at the surface, before we hear it.
- If only some newcomers go to the hunters, the mean shows their share.

## Outcome, added after the score

**GOING TO THE HUNTERS AT 0.30 m/s OR MORE IS RULED OUT:** -0.06 m/s (-0.23 to 0.08), widened -0.30 to 0.14, to the middle, and -0.07 (-0.25 to 0.08), widened -0.33 to 0.15, to the nearest ([output](test-join.txt), [page](../../discoveries/newcomer-course.md#nor-do-they-go-to-the-hunters)). The same with whole encounters as units ([output](encounters.txt)). The speed of newcomers is 0.9 to 1.0 m/s in the middle and not 1.1 as written above, so 0.30 m/s is a third of it and not a quarter.
