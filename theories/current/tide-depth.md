# T-1977 · Does the main tide set how deep whales hunt?

**Open. A planned test passed by its rule, but only with eight dates that the plan had already seen.** At Blake Escarpment whales hunted about 30 m deeper at one phase of the 12.42-hour tide than on average (3 to 57 m), at the phase named beforehand. **Without the eight dates it is +22 m (-6 to 50)**, which does not hold. Bent sound could copy part of it as well.

> **Corrected on 24 December 2026 in [#2558](https://github.com/DenisSergeevitch/whales2human/pull/2558).** Two recorders stood at this site together in autumn 2019. One gave the phase, the other belonged to the test, and neither the plan nor this page said so. @DenisSergeevitch found the same fault in our test of [diving in step](../failed/dive-in-step.md), and so we looked for it here. The first version of this page called the test passed.

> **One lander tilted, noted on 2026-12-25.** The season in which the phase was found rests on a lander that [tilted twice in autumn 2019](../../experiments/adeon/lander-moved.md). With the right verticals its swing is +46 m (8 to 85) and not +54. With the shape and leans that @lemonleks measured it is only +19 m (-19 to 57), and for most of that season we cannot tell which is right. The planned test had other landers and does not change.

Either way the tide is a small part of the [depth that whales share](../../discoveries/shared-depth.md): less than about 7% of its variance.

Owner @abarsegov, with a Claude Code agent. [#1977](https://github.com/DenisSergeevitch/whales2human/pull/1977). [Plan](../../experiments/adeon/tide-depth-plan.md) committed as `e59e87e0b` before any depth of the test seasons was looked at by tide. We expected it to fail.

## Why ask

From one whale's depth another's can be foretold. Something sets the common depth. Tides inside the ocean lift and lower whole layers of water, and food may go with them. If a clock foretells the depth, no whale is needed for that part.

## Result

| Swing of the hunting depth at the foretold phase | m (95%) | Recordings, whales, days |
| --- | --- | --- |
| 2018 to 2019, where the phase was found | +54 (14 to 95) | 356, 967, 55 |
| **2017 to 2018 and 2019 to 2020, planned test** | **+30 (3 to 57)** | 761, 2,372, 127 |
| AMAR501, AMAR508, AMAR705 one by one | +14, +32, +36, none sure alone | |
| **Planned test without eight shared dates**, after the score | **+22 (-6 to 50)** | 660, 2,013, 119 |
| Those eight dates alone | +104 (20 to 188) | 101, 359, 8 |
| Test, only [echoes that fit](https://github.com/DenisSergeevitch/whales2human/pull/2272) | +34 (4 to 64) | 631, 1,767, 93 |

A quarter of a tide later the swing is +9 m, so the phase agrees. A swing of any phase stays below 56 m.

## Tried to break it, after the score

- **Is any period as good?** 222 other periods from 9.5 to 16 hours, each with its own phase from the first season: 1.4% are as strong.
- **Are a few visits enough?** With every visit moved by a random part of a tide, 1.5% of draws are as strong. **Without the visit from 28 October 2019 it is +22 m (-6 to 51).** The shared dates belong to that visit.
- **Does the water bend the sound?** We place whales with straight rays. [Rays in layered water](../../experiments/adeon/rays.txt) make a whale 3 km away look 50 to 120 m too shallow. If the tide moves the layers up and down by 40 m, that error swings by 6 to 21 m, with no whale moving. Within 1 km it swings by 1 to 3 m.
- **So near whales decide, and they are too few.** Within 1.5 km: +12 m (-31 to 56), 423 whales. At 1.5 to 2.5 km +38 m, beyond +46 m. That is the order bent sound would give, but also what chance gives easily.

## What would settle it

Whales within 1.5 km at another season of this site, or recordings with the temperature of the water. It fails if near whales show less than 15 m at the phase of 9.1 hours, with 95% bounds below 30 m. That takes about eight times as many near whales as we have.

[Commands](../../experiments/README.md#a-tide-instead-of-whales) · Outputs: [first look](../../experiments/adeon/tide-depth-development.txt), [test](../../experiments/adeon/tide-depth-test.txt), [checks](../../experiments/adeon/tide-depth-after.txt), [without the shared dates](../../experiments/adeon/tide-depth-dates.txt) · [Source](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

**Tried elsewhere, 24 December 2026:** with pressure sensors in the Gulf of California and the Bahamas, where sound plays no part, a planned test held at 25 m (13 to 37, p .005). Two whales of the Gulf carry it, a third close to one of them shows none, and a half-day habit that slips is not excluded. Its rule cannot check this site ([T-2620](tide-by-pressure.md)).
