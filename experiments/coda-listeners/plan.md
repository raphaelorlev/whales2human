# Plan · Does a hunting sperm whale react when another whale makes a coda? Two frozen rules on a new sea

@lemonleks with Claude Code (Claude Opus 5.6) · 25 December 2026 · **Public before a coda of the test part was compared with another whale.** We had not searched the test part for codas either.

## Question

Whale A makes a coda, a short pattern of clicks that whales make among themselves. Whale B, in another direction, is hunting and clicks about twice a second.

1. **Does B fall silent for a moment** in the next four seconds more often than it does anyway? This is the rule of [T-2256](../../theories/failed/coda-hush.md) by @kateryna-che.
2. **Does B click faster or slower** in the next 15 seconds? This is the rule of [T-1415](../../theories/current/hawaii-coda-effect.md) by @yesetsissenov.

Both rules were frozen by their authors and scored on one survey off Hawaii. T-2256 had 451 cases and could only exclude that one listener in five or more falls silent. T-1415 found 2 of the 60 bouts it had asked for and gave no answer. It wrote what would: "At least 60 bouts with a second whale clicking, in at least 6 independent encounters."

Recorders on the sea floor off the eastern United States can give them. Four hydrophones tell the direction of a click both ways, sideways and up, so caller and listener are told apart by direction alone. In the open part of our recordings a coda has one or two hunting listeners that can be followed.

## Data

Sound of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA. Only recorders with 16,000 samples a second: at 8,000 two thirds of the codas are lost.

Programs: [hear.py](hear.py) hears Blake Escarpment once more, [listeners.py](listeners.py) does everything else.

| Part | Recordings |
| --- | --- |
| **Open**, for building the method | Blake Escarpment (BLE) before 1 May 2019 |
| **Test, Blake Escarpment** | BLE2018-384 from 1 May 2019 and BLE2019-705, all recordings within three hours of hunting clicks or of an hour that JASCO marked for sperm whales: 10,320, listed by `hear.py list` |
| **Test, other places** | the other 16 kHz recorders of [the table of whale minutes](../../tools/whale-minutes.md): the recordings with hunting clicks that were listened to for it |

**What we know of the test part.** [T-1524](../../theories/current/adeon-codas.md) by @yesetsissenov searched a part of BLE for codas with another rule and has 89 coda-like runs there after April 2019. We saw how many of them lie on which day. For the table of whale minutes we made tables of hunting whales from the same recordings, but never set them beside a coda. Which recordings hold a coda by the rule below, and how many, we do not know.

## Rules

Boundaries belong to the window unless we say otherwise. The middle of some directions is the median of each coordinate, made a unit vector again. Logs are natural.

1. **Clicks.** `lander.detect` of @abarsegov: peaks of the energy between 2 and 7.6 kHz, 8 ms apart or more, over 6 times (BLE) or 15 times (elsewhere) the median of their second. The delays between the six pairs of hydrophones come from correlating 6 ms. A click stays if the six fit one direction within half a sample, if every pair correlates above 0.4, and if they are those of a wave from afar at the speed of sound within 12% (`usable` and `directions` in [lander.py](../adeon/lander.py)). A recording with fewer than 60 or more than 40,000 clicks that pass `usable` is left out altogether.
2. **Codas.** Take a click and all clicks within 4.5 degrees of it that are less than 8 dB fainter than it. Louder ones belong to them however loud they are. If none of them came in the half second before it, it begins a group. Time before the beginning or after the end of the recording counts as silent. The next of them joins if it comes more than 25 ms after the last one that joined, otherwise it is a pulse or reflection of that one. The group ends when half a second passes without such a click. It is a coda if
   - it has 5 to 14 clicks, and its first three gaps are 60 to 200 ms on average,
   - its gaps are even: from one gap to the next the log changes by less than 0.15 in the middle case (median of the absolute changes),
   - the median loudness is 15 dB over the background or more and its SD (over all clicks, divided by their number) under 4 dB.

   Its direction is the middle of its clicks. A coda that begins less than 0.8 s after another one from the same bearing, within 10 degrees along the horizon, is its echo off the surface and is left out.
3. **Chance codas.** The same search after the clicks of every 20 s of the recording have swapped direction and loudness among themselves, both together. One shuffle for each recording, numpy's `default_rng(0)` begun anew each time, block after block.
4. **Encounter.** Recordings of one recorder, each beginning less than six hours after the one before. It counts if
   - it has five codas or more, and at least three times as many as chance codas, and
   - at least a quarter of its hunting whales with 60 clicks or more show the clear row of pulses that only sperm whale clicks have (`whales` in [listen.py](../whale-minutes/listen.py), `spacing` in [length.py](../adeon/length.py)). Pilot whales make fast even rows of clicks here that look like codas.
5. **Listener.** Taken from the clicks of the 15 s before the first click of the coda, t0, alone. Only clicks over 11.8 dB and centred below 4.6 kHz.
   - Start with the click that has most others within 3 degrees, the earliest of equals. The middle of them, the start included, is the direction of the whale. Its train are the clicks within 3 degrees of that direction. A click that follows another such click within 120 ms is left out, also if that one was left out itself.
   - Then the same again. Clicks within 6 degrees of a direction already looked at can no longer be the start, but they still count as others. It ends when no start has eight others.
   - An interval of a train is regular if it is within 25% of the median of the eleven around it, five on each side and fewer at the ends of the window, and if that median is between 0.3 and 2 s. The pace m is the median of the regular ones.
   - The train is a listener if it has 8 regular intervals, no interval as long as the silence of rule 6, none from the beginning of the 15 s to its first click either, and its last click at most 2 m before t0.
   - Its direction must be at least 15 degrees from the coda, and at least 15 degrees along the horizon from the coda and from every listener found before it. An echo off the surface has the bearing of its whale, so no echo of the caller or of a listener is taken for a listener. A coda or whale more than 70 degrees above or below the horizon is left out, because its bearing says nothing.
6. **Pause (T-2256).** The first silence of the train that begins between its last click before t0 and 4 s after the last click of the coda, and lasts at least 4 s and 3 m. If the next click within the same 3 degrees comes at most 12 s after the last one, it is a pause. Otherwise the whale is lost.
7. **Pace (T-1415).** Only the first coda of a bout counts, one with no other coda from any direction starting in the 30 s before it, by the real times. The change is the log median of the regular intervals from 1 s to 16 s after the last click of the coda, less that of the 15 s before t0. Each window needs 8, found from the clicks inside it alone. Changes beyond ±0.3 are left out as missed clicks. The listeners of one bout are averaged first.
8. **Chance.** 999 times all codas of a recording move together around the circle of the recording, by any amount with equal chance, each recording by its own. Rules 5 to 7 are applied again each time. Codas with less than 15 s before or 16 s after them in the recording are left out, at the real time and at every other.
9. **Before the coda.** For the pause, rules 5 and 6 again as if the coda had ended 16 s before it began, with listeners found anew for that time. So nothing after t0 enters. For the pace, the change from the time 31 to 16 s before t0 to the last 15 s before it, where the recording reaches back that far.
10. **Score, p and interval** are computed by the programs of [T-2256](../coda-hush/score.py) and [T-1415](../hawaii_coda_effect.py), imported unchanged: what is seen less the usual share or change of each encounter under the moves, p from the moves, 95% interval by leaving out one encounter at a time and never narrower than the moves give.

**What differs from the two tests, and why.**

- Directions in space in place of a delay along a cable, and a shorter definition of a coda that anybody can repeat from the text. In the two large encounters of the open part it finds 148 codas. A longer search of ours that allowed for lost clicks and a long last gap found 118 there.
- The look before the coda lies wholly before it. T-2256 looked 10 s earlier, which with its 16 s of waiting reaches past the coda.
- A listener is found from clicks before t0 only. The program of T-2256 was corrected on this point after its review.
- Moves go all the way around the circle. The two tests moved by 1 to 10 minutes in recordings of hours. In ours of nine minutes, leaving out the first minute would make p too small: 9 to 15% false alarms at 5% with made-up slow changes, against 5.0 to 5.6% with the full circle.
- The control with added recordings is missing. The place of "ordinary click runs or bursts" is taken by the chance codas of rule 3. They are few, so this control can only speak against a strong artefact.

## Reading, frozen. The first that applies

**Pause**, as in T-2256:

| Result | Reading |
| --- | --- |
| fewer than 3 encounters with 20 pairs of coda and listener | too few cases |
| p ≤ .05, interval excludes 0, and the same before the coda, rule 9 (same sign, p ≤ .05, at least half the size) | already under way before the coda |
| p ≤ .05, interval excludes 0, and the same after chance codas | after chance codas too |
| p ≤ .05, interval excludes 0 | falls silent after a coda (or: clicks on) |
| p > .05 and the interval lies within ±8 points | no change of more than 8 points |
| anything else | undetermined |

**Pace**, as in T-1415:

| Result | Reading |
| --- | --- |
| fewer than 6 encounters or 60 bouts in which the change of pace of a listener can be told | too few cases |
| p ≤ .05, interval excludes 0, and the change that ends where the coda begins has the same sign, p ≤ .05 and at least half the size | already under way |
| p ≤ .05, interval excludes 0, and the same after chance codas | after chance codas too |
| p ≤ .05, interval excludes 0 | changes after a coda |
| p > .05 and the interval lies within ±0.04 | at most 4% |
| anything else | undetermined |

Each question has its own reading. A "yes" to either is a timing link in one more sea. It would not show that B heard A.

## What no result can settle

- **A shared schedule.** Whales that end a hunt together and begin to call would pause "after" a coda without listening. The look before the coda catches this only if it is slow.
- **A listener is a direction.** "Pause" means no clicks from there. The whale may have turned its beam away, and another whale may take its place.
- **Whales that stop for good** count as lost, not as pausing. That is why both are shown together too.
- **A quick reaction in one or two clicks** hardly moves a median of 15 s.
- **Two hunters in one direction whose clicks interleave** can look like a coda. Each would have to click faster than every 0.4 s, as 2 in 100 whales do at BLE. Such false codas make a real effect look smaller.
- **Distance is unknown**, and so is whether B can hear A.

**Reported, no vote:** tracks lost after and before a coda, pauses and losses together, how many listeners there are at the codas and at moved times, each encounter, leaving each out, the test part without BLE, the open and the test part together, and both seas together.

## Order of work

1. This plan and the programs are public.
2. `listeners.py find` on the test part, then `listeners.py gate`: how many encounters, codas and listeners there are and what could be seen, **with moved codas only**. These numbers are published whatever follows.
3. `listeners.py score`, once.
4. A second program, written by another model (GPT-6.3 Astra) from this text alone, counts the test part too. On the open part at one moved time for each recording it already finds the same 188 codas, 233 listeners, 24 pauses, 13 losses and 158 changes of pace as ours, row by row. The same model attacked an earlier version of the plan. Its points changed the moves, the definition of a coda and the look before the coda.

## What the open part shows

**Moved codas only. The real times of the open part have not been scored either.** Of 270 open recordings, those that T-1524 had searched, two encounters count: 29 November 2018 with 68 codas (11 by chance) and 16 April 2019 with 80 (3 by chance), together about 203 pairs of coda and listener and 31 bouts. At moved times 12% of the listeners pause and 6% are lost ([numbers](gate-open.txt)).

**What the test could see** if the test part has more encounters like these two ([program](power.py), [all numbers](power.txt)):

| Encounters, pairs, bouts | 8 in 100 more listeners pause: found | 10 in 100 more: found | None does: "no change of more than 8 points" | All change their pace by 4%: found | None does: "at most 4%" |
| --- | ---: | ---: | ---: | ---: | ---: |
| 4, 407, 63 | 53% | 76% | 68% | 42% | 0% |
| 6, 610, 94 | 86% | 98% | 94% | 82% | 65% |
| 8, 813, 126 | 96% | 100% | 94% | 96% | 92% |
| 10, 1,017, 157 | 100% | 100% | 96% | 98% | 94% |

**These shares are too high** (note of 26 December 2026, after the score). [power.py](power.py) adds pauses at the tested times only and compares with moved times as they were. Some of those would see the answers too, as @abarsegov [found for T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428). In the test part that is roughly 15% of them ([program](swallowed.py), [output](swallowed.txt)). In T-3198 the same mistake turned 72% into 85%. No measure and no reading of the score uses this table.

T-2256 found 10 in 100 more in 69% of its trials of this kind.

**The detector does not make a reaction.** We added the 40 loudest codas of the open part to its sound at moments without a coda, each with a made-up echo, and heard everything again. Of 322 hunting whales just before such a moment 55 paused without the coda and 56 with it. The change of pace of the 182 that could be measured moved by 0.0001 ([output](inject.txt), [program](inject.py)).

## Changed on 25 December 2026, 17:10 UTC, before anything of the test part was searched

**Only the vertical of the recorders.** Rules, limits, readings and the order of work stay as they are.

When this plan was written, the table of whale minutes had one lean for each recorder, measured on 25 to 40 recordings. Since then @abarsegov found that BLE2018-384 tilted in autumn 2019 ([#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)), and we measured all leans again on all recordings, for each time in which a recorder leaned the same way ([how](../whale-minutes/place.py), [all numbers](../whale-minutes/lean.txt)). This lander leaned by 3 degrees at first, by 11 from 3 October 2019, by 18 from 28 October and by 24 from 5 November. A second recorder confirms the last two within 4 degrees.

**Why it matters here.** Rule 5 takes nobody from the bearing of the caller, because an echo off the surface has the bearing of its whale. With a vertical that is wrong by 15 degrees it has not. Then the echo of the caller itself could pass for a listener, and it falls silent when the caller stops hunting to make a coda: a reaction that nobody made.

So [listeners.py](listeners.py) now asks for the vertical of the day, one line. The tables with the pulses of the hunting whales, rule 4, were made with the vertical of before. It decides there only which clicks are taken for echoes.

**The open part hardly changes:** 189 codas in place of 188, 51 by chance, the same two encounters with 68 and 80 codas, 201 pairs in place of 203, 30 bouts in place of 31, and at moved times 12% of the listeners pause and 6% are lost, as before. The second program gets the same verticals.

## Changed on 25 December 2026, 21:49 UTC, before anything that the search found was seen

**Only which recordings and encounters count, at Blake Escarpment and for 19 days.** Limits, readings and the order of work stay as they are. The search of the test part was still running, and nobody had seen what it found. @DenisSergeevitch noticed the gap in his [review](https://github.com/DenisSergeevitch/whales2human/pull/3099).

BLE2018-384 and BLE2019-705 lay 90 m apart. Both recorded from 28 October 2019, 14:39:56 UTC, until BLE2018-384 ended on 16 November. Rule 4 builds encounters of one recorder, so the same whales would have made two. Such twins could fill the least numbers of encounters. And p and the interval would come out too small, because the twin stays in when one encounter is left out.

- **From 28 October 2019, 14:39:56 UTC on, recordings of BLE2018-384 are left out.** BLE2019-705 stays, because it stood nearly upright: it leaned by 2 degrees, the other one by 18 and later 24. The choice looks at no coda and at no listener.
- **"Recordings of one recorder" in rule 4 now reads "recordings of one place".** An encounter that began on the first recorder can go on on the second.

No other recorders of the test part need this. Those that recorded at the same time are more than 80 km apart ([positions](../whale-minutes/recorders.csv), WIL2020-371 has none there but overlaps only with other places). And no other recorder of the test part begins within six hours after another one ended at its place.

In [listeners.py](listeners.py) this is `encounters()` alone. The open part has one recorder and stays as it was: the same two encounters with 68 and 80 codas, 201 pairs, 30 bouts ([numbers](gate-open-2.txt)). The second program got the new rule as text, not as code, and gives the same two encounters.

**One number of another search is known to us.** [#3112](https://github.com/DenisSergeevitch/whales2human/pull/3112) by @sergey-nechaev says that 71 recordings of the 31 recorders tested there hold a coda-like run by the rule of [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090). We have not opened the results of #3090.

**The output behind two numbers of the plan,** which the review asked for:

- **"At 8,000 two thirds of the codas are lost".** The two encounters of the open part, thinned to 8,000 samples a second and heard with the settings for the 8 kHz recorders: of 148 codas 51 are found again, 34%, and 49 with the lower threshold of hear.py ([output](eight.txt), [program](eight.py)).
- **"9 to 15% false alarms" without the first minute.** The program of that night was not kept, so we wrote a [new one](circle.py) with made-up whales of its own. Without the first minute it gives 5.2 to 10.4% false alarms at a limit of 5%, the more the slower and stronger a habit changes. With the full circle it gives 4.2 to 5.3% ([output](circle.txt)). The reason for the full circle stays, but the numbers above are too high for these made-up whales.

## Scored on 26 December 2026, 00:08 UTC

Once, after [the numbers of the gate](gate-test.txt) were public at 00:07. The output was public at 00:09. Pause: "no change of more than 8 points". Pace: "at most 4%" ([output](score-test.txt), [result](../../theories/failed/coda-listeners.md)). Nothing above was changed after that.

**After the score, 26 December, 01:49 UTC.** @sergey-nechaev found that most of the runs of clicks that rule 2 takes for codas do not come from sperm whales. We checked it and agree ([numbers](callers.txt)). So the readings above hold for fast even rows of clicks and not for codas. Rule 4 asked for the pulses of the hunting whales, and should have asked for those of the callers.

## Once more with codas that are probably real, 26 December 2026, 03:25 UTC

**Explorative, planned after the score and before anybody here has seen a number of it.** The idea is @sergey-nechaev's ([#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8082245085)). In [#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170) he lists 186 rows of clicks at Blake Escarpment that look like codas. 111 show the pulses of a sperm whale, and 15 stand beside such a row, from the same direction and with the same spacing.

- **Codas:** these 126, less 3 with no sperm whale followed within two hours, as @crimeacs asked, and less those that `BLE2018-384` heard while `BLE2019-705` lay beside it. That leaves 101 in 38 recordings on 14 days ([known.csv](known.csv)). Rules 1 to 3 for codas and encounters fall away. Rule 4 stays: clear pulses in a quarter of the hunting whales of an encounter.
- **Listeners, moves, pause, pace, intervals and limits** are those above, unchanged, at all distances. A bout for the pace begins with a coda if none of the 186 rows came in the 30 s before it.
- **Program:** [known.py](known.py). First `moved`: how many pairs there are and how often whales pause, at moved times only. We write these numbers here before `real` runs, once.
- **Readings,** the same limits: "a change" if p is at most .05 and the interval leaves out zero. "No change larger than the limit" if the whole interval lies within 8 points (pause) or 4% (pace). Otherwise open.
- **What it cannot be:** a planned test. 70 of the pairs scored before came from Blake Escarpment, some at the same codas, and we know their result: 9 pauses in 70 pairs, +1.3 points.

**Not run.** At 03:34 UTC, before the real times, @sergey-nechaev [showed](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8083596586) that this could not decide anything. By the first table of T-2256 a pause needs three encounters with 20 pairs, and there are two. T-1415 needs 60 bouts, and there are 22. He had also seen 76 of these 101 codas at real times, while he made the rules of #3090. So the real times stay closed here.

**A longer list, callers only** (26 December, 05:00 UTC, [longer.py](longer.py)). All 13,798 recordings of the two recorders within three hours of hunting clicks or of hours marked for sperm whales are heard at the lower threshold now. In them we searched with his rule of #3090 and with that of [T-1524](../../theories/current/adeon-codas.md), and added the 139 runs that T-1524 had found itself. Of the 186 rows of #3170 the search finds 184 again, and both pulse tests agree on all 184. The two rules find 475 rows, 220 with clear pulses. In reversed time, where there are no codas, they find 120, and 5 of these pass for clear.
All together 243 of 490 rows are probably a sperm whale's ([blake-codas.csv](blake-codas.csv)).

**193 can be used:** a sperm whale within two hours, one recorder at a time. The whales are those of T-2986 and those that `hear.py` followed by the same rule ([blake-whales.csv](blake-whales.csv)). That brings in the evening of 16 April 2019, which T-2986 does not have, with 32 codas. At moved times 176 of the 193 have enough of their clicks in what we kept. **They have 193 pairs with a hunting whale in 20 encounters, three of them with 20 or more (59, 36 and 28), and 36 bouts.** Before the 3,161 recordings of the winter it had been 150 pairs and two encounters.
All clicks of the 250 recordings are in [this release](https://github.com/lemonleks/whales2human/releases/tag/coda-clicks), in the form of the click tables of T-2986.

**A proposal for the next plan: does the listener turn its head?** A sperm whale clicks in a narrow beam, so its clicks would become louder or fainter at once. At moved times half of the listeners change by less than 1.6 dB within some seconds, and 4% by more than 6 dB. If 10 in 100 changed by 10 dB more, 97 in 100 tries would see it ([program](loudness.py), [output](loudness.txt)). Moved times only.

**Does the choice of rows make the others silent, and what does a coda do to the detector?** Asked by [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) of @sergey-nechaev, 26 December, 06:14 UTC ([program](chosen.py), [output](chosen.txt)). A coda is easier to find when the whales around it are quiet. So we cut 191 of the codas asked there out of the sound, click by click, and added them at 17,539 random moments, 25 s and more from every row like a coda. Then everything was heard and searched again. Over 37% of them lies a row from the same direction with clear pulses.

| At these 37%, less what the whales usually do at all added codas | the choice alone | with what the coda does to the detector |
| --- | ---: | ---: |
| falls silent, points | +0.4 (−0.5 to +1.3) | +0.6 (−0.3 to +1.6) |
| loudness, dB | −0.03 (−0.07 to +0.03) | −0.03 (−0.07 to +0.03) |
| pace | −0.06% (−0.29 to +0.24) | −0.08% (−0.31 to +0.23) |
| score of the course | −0.003 (−0.018 to +0.013) | not measured |

- **Both are small beside the limits of T-3198** (10 points, 0.7 dB, 6%, a quarter of the whales turning).
- **The detector alone:** of 18,938 listeners 34 fall silent only in the sound with the coda and 5 only without it, +0.15 points.
- **What this cannot tell:** all added codas had been found once. Of a coda that no rule finds, however quiet it is, we know nothing. Listeners were chosen in the sound without added codas. Each listener weighs the same, also for the pace, and the two recorders at 8,000 samples a second are not in it.
- GPT-6.3 Astra counted it again from the table with its own program and found the same.
