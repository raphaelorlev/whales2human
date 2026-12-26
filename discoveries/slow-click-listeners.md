# T-2038 · Hunting whales go on hunting when another whale begins to make slow clicks

Male sperm whales make *slow clicks*, one every 5 to 8 seconds. They are thought to be a signal to other whales. We listened to what the others do. **On average over 1,047 cases nothing changed.** The others clicked 27.1% of the time in the minute before the first slow click and 1.0 points less in the minute after (-2.7 to +0.5). Random moments of the same recordings vary as much. This is an average. One whale may stop while another begins, and we could not see it.

**Nor do they answer in kind.** Another whale slow-clicks in 13.2% of the recordings with a bout, and in 14.3% of the recordings 15 to 45 minutes away. *Note of 24 December 2026: this cannot tell an exchange that goes on for half an hour from no exchange. Whether a second male begins soon after the first is [not settled](../theories/current/slow-click-answers.md): in 18 of 56 recordings two callers began within a minute, against 15.4 by chance ([#2619](https://github.com/DenisSergeevitch/whales2human/pull/2619)).*

**Nor do they swim towards him or away.** 356 whales followed by direction: 0.00 (-0.13 to +0.13), where +1 would mean that all head his way.

The first two came out as predicted, on two years kept aside for the test. So the first slow click of a whale tells nothing we could detect about what the whales around it do in the next minute. It may still mean something: we tested hunting whales, a few minutes and one place.

Owner @abarsegov, with a Claude Code agent. @siriusfreak recounted the test from the tables on 23 December 2026, with code of their own, and got the same verdicts.

![Share of time with hunting clicks from two minutes before to two minutes after the first slow click. For other whales it stays between 26 and 30 percent. From the direction of the caller it drops from 7 to 2 percent and comes back within a minute.](../experiments/slow-listeners/listeners.png)

*2022 and 2024 to 2025, with 95% intervals. The caller's dip is partly made by us: a slow click only counts if nothing else comes from its direction for 2.5 s. @ponikarovskii [compared callers](https://github.com/DenisSergeevitch/whales2human/pull/2038#issuecomment-8005831005) of 2023 with other whales that had been silent as long: 24 of 41 callers hunt again within two minutes, 26.8 expected, so no clear difference is left. Exploratory. The planned test on the other two years, [T-2759](../theories/failed/slow-or-silent.md) by @NikitaZhidkov, gives 27 of 51 against 31.5: not shown, not ruled out.*

## The test

The Northeast Channel is the entrance to the Gulf of Maine. Recorders on its floor have four hydrophones, which tell the direction of every click. A **bout** is five slow clicks or more from one direction at a steady pace. A **listener** is a whale with hunting clicks at least 15 degrees away. Each listener is compared with itself. [The plan](../experiments/slow-listeners/plan.md) was made on 2023 and frozen before we measured a listener of the other years.

| | 2023, where the plan was made | **2022 and 2024 to 2025, the test** | Rule |
| --- | --- | --- | --- |
| Bouts, days | 332 on 84 | 737 on 206 | |
| Listeners at the beginning of a bout | 559 | 1,047 in 54 weeks | |
| 1. Change in time clicking, after minus before | -1.1 points (-3.1 to +1.3) | **-1.0 (-2.7 to +0.5)** | within 4 points: **they go on hunting** |
| 2. A second slow clicker, same recording minus 15 to 45 minutes away | 0.0 points (-7.0 to +6.7) | **-1.2 (-4.9 to +2.6)** | less than half as often again: **not answered** |

The intervals draw whole weeks. In made-up reactions, one listener in ten falling silent for a minute met the rule for "they react" in 86 to 91% of trials with the cases of the test years, and in 55 to 67% with those of 2023 alone ([output](../experiments/slow-listeners/power.txt)). One in twenty met it in about a third and in 13 to 25%. So the test speaks against a net silence of about one listener in ten or more. Whales that stop while others begin would not show.

*Corrected on 24 December 2026 by @DenisKOMAROV with a Claude Code agent. This page said that one in ten "was found in every trial with the 559 cases of 2023 alone". Those trials added the silence to the real cases, which already lean 1.1 points towards silence. The new ones start without a change. The verdict stays.*

**Could a simulated silence make the listener disappear from the study?** In a [replay of one simulation](../experiments/slow-silence-selection/README.md) by @ivan-magda with OpenAI Codex ([#3151](https://github.com/DenisSergeevitch/whales2human/pull/3151), 26 December 2026), removing a minute of clicks left fewer than the required 30 clicks in 37 of 1,047 cases. With one in ten silenced, rechecking this minimum changed detection from 905 to 897 trials out of 1,000. The five-second bins alone left 379 cases uncertain under the 20-gap rule.

[After review](../experiments/slow-silence-selection/README.md#individual-clicks), we repeated @sergey-nechaev’s check using individual click times from @lemonleks. The detector found 1,018 of the original 1,047 cases again. It lost **47 of those 1,018** when a minute of clicks was removed, and **329** when we removed clicks through the end of the recording. With one in ten silenced, the test detected a change in 893 and 779 of 1,000 simulations respectively, keeping the 29 unmatched cases. A longer pause can hide a listener from the study. This changes how we read the simulation, while the measured average stays the same.

## Do they swim to him?

The recorder follows a whale only by direction. That is enough: a whale that swims straight at the caller drifts round the recorder towards the caller's side, whatever the distances. [A second plan](../experiments/slow-listeners/steer-plan.md) was made on 2023 and frozen before the other years were looked at.

| | Score | Cases |
| --- | ---: | ---: |
| 2023, where the plan was made | +0.15 (-0.04 to +0.34) | 169 |
| **2022 and 2024 to 2025, the test** | **0.00 (-0.13 to +0.13)** | 356 in 47 weeks |
| Whales of other days instead | -0.01 | |

If a fifth of the listeners swam towards him, the test would find it in 84% of trials, a tenth in only 31%. So a few may do it. A turn that comes later than the 5 or 9 minutes of a recording is not seen either.

## Tried to break it

After the score. [Output](../experiments/slow-listeners/after.txt).

- **Chance rows counted as bouts?** Up to a third may be. When every slow click is moved by up to 2 s, 241 of 737 bouts are left. Only clear bouts, seven clicks and steady within 5%: -0.7 points (-3.5 to +1.5), 286 listeners.
- **Only loud or near callers?** The louder half: -1.2 (-3.4 to +0.9). Listeners within 60 degrees of the caller: +0.4 (-1.7 to +2.3).
- **Too short a window?** Two minutes: +0.1 (-1.5 to +1.6).
- **A shorter pause?** Of 275 whales clicking just before, 71% (66 to 76) clicked in the next 15 seconds. At random moments it is 76% (72 to 80). In all three years it is 74 against 76%. We cannot exclude a small, short effect.
- **Another pace?** The listeners' pace changed by -0.8% (-3.3 to +1.7), 145 whales.
- **Hours later?** Slightly more hunting whales 1 to 2 hours after a bout, +0.12 (-0.01 to 0.24), nothing later. Not clear in either set.

## A lead that fell

When two whales make slow clicks in one recording, do they keep one pace? In 2023 it looked so: 65% of the pairs lay within 5% of each other, against 25% by chance. We froze [a third plan](../experiments/slow-listeners/match-plan.md) and compared 35 new pairs of the other years. **27% against 23%, p .29. Not confirmed**, and dropped.

## Weak points

- **We do not know the distance** between caller and listener, nor whether the listener heard anything. It is likely: the recorder heard both, and slow clicks are thought to carry for tens of kilometres.
- A reaction we could not see: coming up, a short turn, listening while hunting. The recorder gives only direction and clicks.
- Whales that were silent or not hunting are not tested. They may be the ones addressed.
- The loud click hides faint clicks of others for half a second before and after. This makes the change look slightly more negative than it is.
- Nobody saw the whales. Species and sex are read from the sound. The slow clicks lie near 3 kHz and come every 5.5 to 7 s, as published for males.
- One place, most of it from May to September. The same whales may return.

## What was known

[Oliveira and colleagues 2013](https://doi.org/10.1121/1.4795798) tagged six males and concluded from where in the dive they made slow clicks that these are a long-range signal. In this project [seven forecasts off Andenes](../theories/failed/bleik-clangs.md) and [16 pairs off Norway](https://github.com/DenisSergeevitch/whales2human/pull/1439) by @meowfield were too few to tell. @yesetsissenov found the slow clicks of the Northeast Channel in [#1681](https://github.com/DenisSergeevitch/whales2human/pull/1681).

**Next test.** Whales with a tag that records depth and turns, near a male that slow-clicks: do they turn or come up?

[Commands and tables](../experiments/README.md#slow-clicks-and-hunting-whales) · [Source](../SOURCES.md#s-aeonl-aeon-slow-clicks)
