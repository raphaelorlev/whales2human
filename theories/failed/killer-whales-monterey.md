# T-2734 · Off Monterey sperm whales click as much as expected when a detector hears killer whales

**When a detector hears killer whales off Monterey, sperm whales do not lose 30% or more of the expected clicking, neither in the hour after the call nor in the two hours around it.** That is the planned answer, scored once. We had expected the opposite, at least for the two hours around the call.

**In the hour after 32 calls a sperm whale was heard in 15.2% of the minutes, and 14.8% were expected.** That is 1.03 times as much (95% 0.75 to 1.30). In the two hours around the call it is 1.06 times (0.74 to 1.38).

**The answer is weaker than it looks, because not every alarm was surely a killer whale.** Two blind readers of pictures, both AI models, agreed on killer whales in 21 of the 38 encounters. The 19 of these that count for the hour after the call speak against a loss of half the clicking there (1.21 times, 0.60 to 1.81), but not against one of 30%. The 18 that count for the two hours around it do not even speak against a loss of half (0.87 times, 0.31 to 1.44).

@lemonleks · [#3289](https://github.com/DenisSergeevitch/whales2human/pull/3289) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once · [plan](../../experiments/killer-whales-monterey/plan.md), public on 24 December in [#2734](https://github.com/DenisSergeevitch/whales2human/pull/2734) before any month that counts was opened · [score](../../experiments/killer-whales-monterey/score.txt) · [second program](../../experiments/killer-whales-monterey/second/score.txt) · [replay](../../experiments/README.md#killer-whales-and-sperm-whales-off-monterey)

**Credit.** Sound: the MARS hydrophone of MBARI ([S470M](../../SOURCES.md#s470m-monterey-recordings)), CC BY 4.0. The detector for killer whales is [orca_v10](https://doi.org/10.5281/zenodo.22574816) by Duane Edgington and John Ryan, MBARI ([S2734K](../../SOURCES.md#s2734k-killer-whale-detector-of-mbari)), on Google's Perch. @NikitaZhidkov asked the question first, off Alaska ([T-2672](killer-whale-visits.md)). @DenisSergeevitch rebuilt the rule and found mistakes in it before the score. GPT-6.3 Astra wrote the second program and checked this page.

## Why ask

Killer whales hunt sperm whales. Off Norway people played killer whale calls to five tagged males. Four broke off their dives, and all four that had been hunting clicked less or fell silent ([Curé and colleagues 2013](https://doi.org/10.1038/srep01579)). What happens when real killer whales call and nobody plays anything? Off Alaska [T-2672](killer-whale-visits.md) found 7% of the clicking missing in the hours after the first calls, with a range from 11% more to 24% missing, and could not tell.

## What was done

We listened to every whole day of a hydrophone 891 m deep in Monterey Canyon from July 2015 to December 2026, 3,725 days that count.

- **A call** is an alarm of MBARI's detector. We believe it once there are five within an hour, and count from the next full minute. Below that is "the call".
- **An encounter** begins with such a call after twelve hours without one. There are 189.
- **A sperm whale** is heard in a minute if there is a steady train of 25 clicks or more.
- **Expected** is what followed at 200 other moments or more, more than twelve hours away from any such call, for which the clicking of the last three hours and the background let us expect the same.

In 140 of the 189 encounters no sperm whale was heard in the three hours before the call, and in 17 the background changed too much. **32 are left.** For the two hours around the call, counted from one hour before it, there are 32 as well, 26 of them the same.

## Result

![Whale minutes heard over expected in each hour from six hours before to six hours after the call. All thirteen lie between 0.89 and 1.21, and all intervals hold 1.](../../experiments/killer-whales-monterey/result.svg)

| | After the call, 1 hour | Around the call, 2 hours |
| --- | ---: | ---: |
| Encounters | 32 | 32 |
| Minutes with a sperm whale | 15.2% | 13.9% |
| Expected | 14.8% | 13.1% |
| **Heard, over expected** | **1.03 (0.75 to 1.30)** | **1.06 (0.74 to 1.38)** |
| So low or lower by chance | 57% | 66% |
| All encounters moved by days: so low or lower | 56% of 4,138 moves | 66% |
| Whales that we laid into the sound: found, and before the stretch | 49%, 43% | 42%, 39% |
| **By the rule** | **no** | **no** |
| Only encounters in which both readers saw killer whales | 1.21 (0.60 to 1.81), 19, undecided | 0.87 (0.31 to 1.44), 18, undecided |

*The rule says "no" with 12 encounters or more, if the lower end of the interval lies above 0.70 and laid whales are found about as often as before.*

**Eight encounters hold 85% of what was expected** in the hour after the call. In all of them sperm whales were heard in at least 15 minutes of that hour, with pauses of up to 23 minutes (picked afterwards, [all 38](../../experiments/killer-whales-monterey/encounters.csv)):

| Call, UTC | Whale minutes in the 3 hours before | Expected in the hour after | Heard in the hour after | Killer whales seen by |
| --- | ---: | ---: | ---: | --- |
| 16 April 2016, 23:58 | 73 | 29.4 | 29 | neither, could not tell |
| 14 March 2017, 14:22 | 176 | 51.6 | 49 | neither, could not tell |
| 26 March 2019, 18:28 | 49 | 12.0 | 21 | both |
| 13 April 2020, 08:14 | 94 | 21.7 | 26 | neither, could not tell |
| 7 June 2023, 15:07 | 97 | 24.9 | 24 | both |
| 14 June 2026, 06:11 | 109 | 21.3 | 15 | both |
| 16 June 2026, 02:15 | 116 | 40.8 | 29 | one |
| 5 July 2026, 01:17 | 75 | 39.3 | 44 | one |

- **In 16 of the 32 hours no sperm whale was heard at all.** Little had been expected there, 22 minutes in all 16 together.
- **Six hours before to six hours after the call** the ratio lies between 0.89 and 1.21, and each interval holds 1. Each hour has its own encounters, 21 to 35.
- **Other ways to ask** ([all in the output](../../experiments/killer-whales-monterey/score.txt)): from the first of the five alarms on 1.15 (0.83 to 1.46), whatever the background does 1.12 (0.84 to 1.39, 49 encounters), by the first version of the rule 1.07 (0.87 to 1.28, 77 encounters).
- **The two noes are narrow.** Without the encounters on the days that [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) has reserved the hour after the call is undecided (27 encounters, 0.92, 0.63 to 1.20). Without those that may have begun in the middle of humpback song the two hours around it are undecided (30 encounters, 0.97, 0.64 to 1.31).
- **Dolphins,** asked the same way: 0.89 (0.69 to 1.08) in the hour after 161 encounters, 0.88 (0.67 to 1.08) around 158. Undecided, so whether sperm whales react to dolphins could not be told.

## Were they killer whales?

Two readers, AI models of two makers, got pictures of the sound and [these instructions](../../experiments/killer-whales-monterey/look.txt), nothing else. No person has listened. The rows were mixed with controls ([answers and key](../../experiments/killer-whales-monterey/pictures)).

| Rows | | Both saw killer whales |
| --- | ---: | ---: |
| Calls confirmed by ear by the authors of the detector | 20 | 20 |
| Windows in which they heard none | 13 | 0 |
| Some hours before an encounter | 20 | 0 |
| Nearly as much humpback song | 20 | 4 |
| **Encounters of the test** | **38** | **21** |

One reader saw them in 23 of the 38, the other in 28. Only one encounter was called "no killer whales", by both. In the other 16 at least one of them could not tell. The plan would have called the answer open if both had seen them in fewer than half.

**But most of the clicking sits in the doubtful ones.** The plan says that a no excludes a loss of half the clicking only if killer whales make up six tenths of the clicking expected. In the hour after the call the encounters that both readers saw hold 31% of it, those that at least one saw 62%. So the full 32 cannot exclude such a loss, and we have to ask those that both saw alone, which is the last line of the first table ([output](../../experiments/killer-whales-monterey/pictures/readers.txt)).

**And those that both saw are a selection.** In four encounters sperm whales clicked in the very minutes of the pictured alarms. In none of these four did both readers see killer whales, and they hold 57% of the clicking expected after the call. So clicks may make the pictures hard to read. Or they set off the detector. Of all its minutes with an alarm 349 hold a sperm whale, and by the share of such minutes on the same days it would be 345. But of the stricter alarms that count it is 191 against 156. So we cannot tell. With the key open we looked at these four pictures ourselves and thought that we saw faint calls between the clicks.

## Would we have seen it?

[Made-up worlds](../../experiments/killer-whales-monterey/worlds.txt), run before the score, 400 of each kind, in which 30 to 34 encounters count (medians). In these worlds every encounter is one with killer whales.

| If sperm whales, from the first call on, were | "no" after the call | "no" around it | "yes" to at least one |
| --- | ---: | ---: | ---: |
| silent until half an hour after the last call | 0 of 400 | 0 | 398 |
| silent for one hour | 0 | 0 | 310 |
| the same, but we believe the call only 48 minutes after the first one | 364 | 0 | 347 |
| heard in half as many minutes until half an hour after the last call | 0 | 0 | 185 |
| silent in half of the encounters, drawn by chance | 7 | 7 | 173 |
| heard in half as many minutes in half of the encounters, drawn by chance | 29 | 48 | 36 |
| **silent for 15 minutes** | **133** | **81** | 17 |

So two noes speak against an hour of silence and against a loss of half the clicking, if the callers were killer whales. A silence of a quarter of an hour could have passed for a "no", and so could, now and then, a weaker reaction in half of the encounters.

## What this cannot say

- **That no whale reacts.** We hear if any sperm whale clicks steadily. If one near the killer whales falls silent and one far away clicks on, the minute still counts.
- **What a silent whale does.** It may have left, or have changed from hunting clicks to codas.
- **Who hears whom.** We do not know the distances, and the two species may be heard here from different ones.
- **What silent hunters do.** Killer whales are often silent when they hunt. We only see the encounters in which they call.
- **Which kind of killer whale called.** The detector was tested mostly on those that eat mammals, and it does not tell the kinds apart.
- **One place,** and 27 of the 38 encounters are from March to June. Times rich in humpback song are left out, because song sets off the detector.

**What would tell more:** both species at known distances, so an array of hydrophones, or tags on sperm whales while killer whales call. The [minutes](../../experiments/killer-whales-monterey/minutes) and the [38 encounters](../../experiments/killer-whales-monterey/encounters.csv) are open for finer questions.

## How it went

All times are UTC.

1. **24 December:** plan public, the scan started at 20:19. The rule was changed at 22:21 and 22:59, before we had looked at one line ([what and why](../../experiments/killer-whales-monterey/plan.md#changed-before-the-score)).
2. **26 December, 07:01:** all 240 parts of [the scan](https://github.com/lemonleks/whales2human/actions/runs/51660303246) complete, 15.8 TB of sound, none kept. **07:11:** [scored once](https://github.com/lemonleks/whales2human/actions/runs/51912853854). The second program, written from the plan alone, finds the same encounters and the same numbers. So does our own from the [minutes in this repository](../../experiments/killer-whales-monterey/minutes), without any sound.
3. **One control did not come out as we had written it.** The open months, scanned again with all other days, are not digit for digit those of the plan. The plan itself names the two settings behind it, but not that the open months had been scanned without them: the detector calculates in 32 bits on every machine, and a laid whale counts only if half of the clicks found are its own. Not one of their 4,923 whale minutes differs, all 732 alarms of killer whales are there again with 11 more, and they make the same seven encounters. But dolphins have 3,951 alarms, not 3,318, and laid whales are found in 5% fewer minutes ([the open months again](../../experiments/killer-whales-monterey/development-again.txt)). The score had already been printed when that control stopped the run, and [a second run](https://github.com/lemonleks/whales2human/actions/runs/51914154396) did what was left.
4. **07:44:** both readers had answered, and after that we fetched the key. For that there is only our word. What the plan asks of the readers is [here](../../experiments/killer-whales-monterey/pictures/tell.txt). What stands here about the encounters that both saw around the call, the shares of the clicking, the table of the eight and the clicks in the pictures came later and has no vote.
5. **07:46:** the second program made 24 stretches of ten minutes again from the sound, those with the last minute before twelve of the calls and those two hours earlier, picked as the plan says. All 240 minutes, 2,009 clicks (to 1 ms and 0.1 dB), 202 laid whales and 8,640 decisions of the detector are the same, and 14,396 of its 14,400 values ([output](../../experiments/killer-whales-monterey/second/sound.txt)).
