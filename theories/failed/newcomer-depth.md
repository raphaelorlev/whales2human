# T-2559 · Whales that hunt already do not surely foretell where the next one stops

Whales that hunt at the same time [share a depth](../../discoveries/shared-depth-elsewhere.md). Then the clicks of those who hunt already should tell how deep the next one will go, before that one is heard. **It looked so in two seasons. In the planned test on other recorders it was not confirmed.**

Owner @abarsegov, with a Claude Code agent. [Plan](../../experiments/newcomer-depth/plan.md) committed as `93fe0f783` before the score.

## Result

We took whales on their way down, and the depth of others that hunted before the newcomer's first click. The slope says how much deeper the newcomer stops if the others hunt 1 m deeper.

| | Slope (95%) | Newcomers, stop seen, days |
| --- | --- | --- |
| Blake Escarpment 2018 to 2020, looked at first | +0.50 (0.21 to 0.69) | 199, 26, 44 |
| **Nine other recorders, planned, scored once** | **+0.17 (-0.11 to 0.51)** | 143, 46, 24 |
| All together, after the score | +0.35 (0.19 to 0.60) | 342, 72, 68 |

By the plan this is **not confirmed**. It is no proof of the opposite either: the first value lies just inside the interval. With slope and spreads frozen from the first seasons, the forecast was a little worse than one without the hunters (-0.013 for each newcomer in log likelihood, -0.053 to +0.044).

## Why the test was weaker than it looked

- **One day supplies almost half.** 66 of 143 newcomers and 30 of 46 stops are from 10 September 2018. The hunters were at 622 m then, and the stops we saw at 413 m. We had counted days beforehand, but not the heaviest one.
- **Most stops are not seen.** A recording ends before the whale gets there. Such whales count as deeper than their last depth.
- Before the score, stops drawn with a true slope of 0.5 passed in 84% of 80 draws, with 0.3 in 52%.

## What stays open

*Added on 26 December 2026:* where the newcomer **swims** [is foretold by the hunters](../../discoveries/newcomer-course.md), in a planned test on 120 newcomers. The depth of its stop remains open.

Whether the shared depth can be used ahead of time. It needs long recordings without a pause at a place where whales can be ranged, or tags on several whales of one group.

[Commands](../../experiments/README.md#the-stop-of-a-newcomer) · Outputs: [first seasons](../../experiments/newcomer-depth/development.txt), [test](../../experiments/newcomer-depth/test.txt), [power](../../experiments/newcomer-depth/power.txt), [after the score](../../experiments/newcomer-depth/after.txt) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
