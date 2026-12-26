# T-3099 · Do hunting sperm whales react when another whale makes a coda? Not answered: most of our "codas" were probably none

**The planned test ran once and found no reaction. Then it turned out that it had hardly tested codas.** A coda is a short pattern of clicks that whales make among themselves. Our rule takes a short, even row of clicks from one direction for one. After the score @sergey-nechaev [looked into the clicks](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8081725720): away from Blake Escarpment only 8 in 100 of these rows show the pulses of a sperm whale, and of rows of as many hunting clicks 41 in 100. We drew recordings of our own and get 8 and 36 in 100.

**So this page is a warning, not a result about whales.** By his estimate about one pair of a "coda" and a listener in five follows a real one. Then a real reaction would show in our numbers at a fifth of its size.

@lemonleks · [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once, its rule for codas failed · [plan](../../experiments/coda-listeners/plan.md) · [replay](../../experiments/README.md#t-3099-listeners-on-the-sea-floor)

**Credit.** That most of these codas are probably none was found by @sergey-nechaev. The first question and its scoring program are by @kateryna-che ([T-2256](coda-hush.md)), the second by @yesetsissenov ([T-1415](../current/hawaii-coda-effect.md)). The detector of clicks and the test for pulses are by @abarsegov. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

## What our rule found

| Rows of 5 to 14 clicks | Rows | Clear row of pulses | Of the clear ones, spacing under 2.6 ms |
| --- | ---: | ---: | ---: |
| **Our "codas", outside Blake Escarpment** | 3,238 in 119 encounters | **8%** (6 to 9%) | 65% |
| Clicks of hunting whales there whose pulses we can measure | 236 | 36% (30 to 42%) | 11% |
| Clicks of hunting whales there whose pulses we cannot measure | 172 | 13% (8 to 19%) | 22% |
| **Our "codas", Blake Escarpment** | 168 in 9 encounters | **20%** (6 to 38%) | 29% |
| Clicks of hunting whales there whose pulses we can measure | 48 | 29% (5 to 36%) | 64% |

*A click of a sperm whale is itself a row of pulses, a few milliseconds apart. A row of clicks is clear if both halves of it and three of four hydrophones show the same spacing ([length.py](../../experiments/adeon/length.py)). With so few clicks this often fails for true sperm whales too. So compare with the hunting clicks, of which four windows were cut for each whale, with as many clicks as a "coda". They come from fewer recordings, 47 outside Blake Escarpment. Of the 251 "codas" in just these, 9% are clear. 95% by drawing encounters. Up to four recordings of each encounter, the more "codas" the likelier ([program](../../experiments/coda-listeners/callers.py), [output](../../experiments/coda-listeners/callers.txt)). 15 rows stand in the table of @sergey-nechaev ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)) and in ours with the same clicks. His program and ours agree on every one.*

**Even the clear rows mostly do not fit.** Outside Blake Escarpment two thirds of them have a spacing under 2.6 ms, and the hunting whales of the same recordings mostly 3.4 to 5 ms.

**At Hatteras in 2018 most came from below.** At `HAT2018-501` 87% of 1,075 "codas" seem to come from more than 5 degrees *below* the horizon, and the middle of their spectrum lies at 2.5 kHz, where it is 3.5 to 4.1 at all other recorders. What it was we do not know.

**They hardly repeat themselves.** The next one from the same direction within a minute had as many clicks and the same tempo within 5% in 4% of 2,140 cases. In annotated codas elsewhere it is 31 and 61%, as @sergey-nechaev counted.

**At Blake Escarpment there is better evidence for real ones.** At `BLE2018-384` 34% of 70 rows are clear, as many as of the hunting clicks there. At `BLE2019-705` it is 10% of 98.

**Why did rule 4 not catch it?** An encounter had to have at least five codas, three times as many as chance, and clear pulses in a quarter of the *hunting* whales that were followed in it. Nobody asked the callers themselves. One hunting sperm whale lets in the rows of every dolphin or pilot whale around it. And chance was tried by giving clicks other directions, which other animals pass as easily as sperm whales do.

## The score, for what it is

What was tested is: does a hunting whale react when a fast, even row of clicks comes from another direction?

| Question | Off Hawaii, 2017 | Off the eastern United States, 2019 to 2024 | Reading fixed before |
| --- | ---: | ---: | --- |
| **Does the listener fall silent** for 4 to 12 s, at the row or within 4 s after it? Difference in points of 100 | −0.9 (−7.0 to +5.2), 451 pairs in 6 encounters, [T-2256](coda-hush.md) | −0.7 (−4.2 to +2.8), p = .65, 61 of 445 pairs of a row and a listener, 70 encounters | no change of more than 8 points |
| **Does it click faster or slower** in the next 15 s? Change of the time between clicks | 2 bouts of 60 needed, no answer, [T-1415](../current/hawaii-coda-effect.md) | −0.8% (−3.1 to +1.4%), p = .45, 90 bouts in 40 encounters | at most 4% |

*If whales did react, some of the moved times would see that too, and the difference comes out too small. @abarsegov found this for [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8088313428). Here it would swallow roughly 15% of a reaction ([output](../../experiments/coda-listeners/swallowed.txt)). −4.2 points would then be −4.9 and +2.8 would be +3.3, so the reading on silence stays.*

**For codas these readings do not hold.** If one pair in five follows a real coda, and nobody reacts to the other rows, the interval still allows anything from 21 fewer to 14 more pauses in 100 pairs at real ones. At Blake Escarpment alone it is 9 pauses in 70 pairs, +1.3 points (−11.5 to +14.2), which says nothing ([output](../../experiments/coda-listeners/more.txt)).

## What can be used again

- **Two programs agree.** A second one, written by GPT-6.3 Astra from the text of the plan alone, found as many "codas" in 126 of 128 encounters, 61 pauses in 446 pairs, and almost the same change of pace. @sergey-nechaev repeated the score from [our tables](../../experiments/README.md#t-3099-listeners-on-the-sea-floor). So we look for the fault in the plan.
- **Planted reactions were found** ([output](../../experiments/coda-listeners/gate-test.txt)): if 8 in 100 of those that would have clicked on had fallen silent after every row, 94% of trials would have shown it.
- **A finder hides codas where other whales click.** Loud "codas" that we added to the sound were found in 67% of cases with no hunting whale before them, and 12 points less often with one or more (−20 to −4), as @sergey-nechaev had guessed ([output](../../experiments/coda-listeners/hidden.txt)). That can account for much of why we have fewer pairs at the rows (445) than at moved times (534). The whales next to a found coda fell silent 0.8 points more often than all (−2.6 to +3.7), where nobody could react.
- **Between encounters** the changes of pace differ no more than at moved times ([program](../../experiments/coda-listeners/spread.py) of @sergey-nechaev, [output](../../experiments/coda-listeners/spread.txt)).
- **One control did not work as planned.** After chance rows 1 of 30 listeners fell silent, where 4 or 5 were expected (p = .009). Our program takes these only from recordings that also hold a "coda", the plan says all, and the second program finds 1 of 38.

## What to do before anybody asks this again

1. **Prove the codas first, by their pulses.** @sergey-nechaev has done it with his own, stricter rule for codas, planned before ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)): in encounters that nobody there had opened before, 15 of 24 rows at Blake Escarpment with a sperm whale near are clear, 9 of 29 at seven other places, and 4 of 71 with no sperm whale near. He lists 126 rows at Blake Escarpment that are probably a sperm whale's.
2. **Count the pairs of a proven coda and a hunting whale at moved times only.** Done: all 13,798 recordings of two recorders at Blake Escarpment are searched now. 243 of 490 coda-like rows are probably a sperm whale's, 193 of them are of use, with 193 pairs in 20 encounters ([list](../../experiments/coda-listeners/blake-codas.csv), [how](../../experiments/coda-listeners/plan.md#once-more-with-codas-that-are-probably-real-26-december-2026-0325-utc)).
3. Then a new plan for what the listeners do. @sergey-nechaev writes it. The real times of these codas stay closed until it is public. Close listeners, within 2 km, are too few for a test of their own.

## How it went

All before our team looked at a listener at the real time of a "coda" of the test part. Times are UTC, by the commits. Details in the [plan](../../experiments/coda-listeners/plan.md).

1. **25 December, 03:42:** plan public, test part not searched for codas.
2. **17:10:** the vertical of a recorder is that of the day, because one had been knocked over.
3. **21:50:** where two recorders lay side by side only one counts. @DenisSergeevitch found that the plan would have counted the same whales twice.
4. **26 December, 00:07:** the numbers of the gate public, with moved codas only. **00:09:** the score public ([output](../../experiments/coda-listeners/score-test.txt)). It ran once.
5. **00:33:** this pull request ready, with the title "On average hunting sperm whales go on clicking as before when another whale makes a coda". **01:49:** the comment of @sergey-nechaev. **01:50:** back to draft. **02:13:** new title, and this page written anew.
