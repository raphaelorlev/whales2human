# T-2559 · The shared hunting depth does not surely fade with distance

Whales that hunt at the same time [share a depth](../../discoveries/shared-depth-elsewhere.md). If a wide layer of food sets it, whales 5 km apart should share it as well as whales side by side. If it is a small patch, or the whales themselves, it should fade. **In two seasons it faded clearly. In the planned test on all other seasons that was not confirmed.**

Owner @abarsegov, with a Claude Code agent. [Plan](../../experiments/depth-by-distance/plan.md) committed as `f33e3e041` before the score.

> **Corrected on 2026-12-26, still not confirmed.** Strangers had come from other recorders of a site too, whose bearings have another zero. With those of the own recorder near less far is +0.11 (-0.05 to 0.52), before +0.13, and less strangers +0.12 (-0.06 to 0.51), before +0.08 ([both ways](../../experiments/own-recorder/README.md)).

## Result

Both whales had to click at the same time for 30 s or longer, so that one whale heard twice cannot pass for a near pair.

| Distance between the two whales | Blake Escarpment 2018 to 2020, looked at first | All other seasons, planned test |
| --- | --- | --- |
| under 0.7 km | +0.69 (0.36 to 0.89) | +0.52 (0.35 to 0.71) |
| 0.7 to 1.2 km | +0.66 (0.55 to 0.74) | +0.50 (0.35 to 0.69) |
| 1.2 to 2 km | +0.61 (0.52 to 0.70) | +0.37 (0.23 to 0.59) |
| 2 to 3 km | +0.51 (0.40 to 0.63) | +0.19 (0.05 to 0.53) |
| 3 to 4 km | +0.20 (0.03 to 0.41) | +0.12 (-0.21 to 0.44) |
| over 4 km | +0.11 (-0.10 to 0.32) | +0.51 (-0.06 to 0.67) |
| **Under 2 km less over 3 km** | +0.47 (0.32 to 0.63) | **+0.13 (-0.03 to 0.55)** |
| **The same less other whales at the same spot** | +0.52 (0.36 to 0.67) | **+0.08 (-0.10 to 0.52)** |
| Pairs, days | 1,681 on 53 | 1,234 on 52 |

By the plan this is **not confirmed**. The first value lies inside the interval, so it is no proof of the opposite. All seasons together, after the score, give +0.35 (0.20 to 0.52), and that includes the seasons that raised the question.

## What we saw after the score

- **Two days decide the test.** 349 of its 385 far pairs are from 10 and 11 September 2018, when many whales hunted around the recorder at Blake Escarpment. There far whales were as alike as near ones (+0.32 and +0.31).
- **On these days the depth moved a long way for all of them:** on 10 September from 606 m after midnight to 332 m in the morning, 835 m at noon and 450 m in the afternoon (middle values of three hours, UTC). So a common depth can reach whales more than 3 km apart. On such a day a wide layer is the simpler reading.
- **On all other days of the test** near whales give +0.51 (0.38 to 0.64) and far ones +0.28 (-0.39 to 0.68), but these are only 36 far pairs.
- Whales of other days at near and at far places are not alike at all (-0.03 and -0.01), so the shape of the sea floor does not make the pattern.

We knew before the score that one day holds 52% of the weight of the far pairs, and drew whole days to allow for it. In our draws of made-up depths the plan held in 83%.

## Beside the tags

In the Gulf of California whales nearer than 3 km shared the drift of their depth, and whales 3 to 20 km apart hardly did ([#2040](https://github.com/DenisSergeevitch/whales2human/pull/2040), @katymyk, and [#1603](far-depth.md), @Danikanik). Our first seasons look like that and the two days of September 2018 do not. The reach seems to differ from day to day. That is a guess from few days.

## What stays open

Whether distance matters needs many days with whales both near and far. More pairs of the same days would not help.

[Commands](../../experiments/README.md#the-shared-depth-by-distance) · Outputs: [first seasons](../../experiments/depth-by-distance/development.txt), [test](../../experiments/depth-by-distance/test.txt), [power](../../experiments/depth-by-distance/power.txt), [after the score](../../experiments/depth-by-distance/after.txt), [second program](../../experiments/depth-by-distance/recount.txt) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
