# T-2672 · Do sperm whales fall silent when killer whales are heard? We cannot tell

**No clear silence, but no safe "no" either.** Killer whales sometimes attack sperm whales. When researchers off Norway played killer whale sounds to sperm whales, those that were hunting clicked less or fell silent. We asked if the same is seen when real killer whales pass a recorder on the sea floor off Alaska. In the hours after their calls began, sperm whales clicked in 36% of the 5-minute pieces of time. On nearby days that began the same way it was 39%. So about **7% of the clicking was missing, with a range from 11% more to 24% missing**.

**The rule fixed before the score printed "no, not by a quarter". We do not stand behind that "no".** The range ends a hair below the limit of 25%. And nearly half of the visits were dated from a drawing too coarse to be sure of the day. When its doubtful days are shifted at random, the answer turns to "undecided" in 30 of 40 tries.

**What we can say:** at this place, a visit of killer whales is no example of how a strong reaction to a known sound looks on one microphone. That was our hope. This does not show that sperm whales ignore killer whales. Most callers there probably eat fish.

*26 December 2026: the same question off Monterey, with certain times of the calls, gives a planned "no", with doubts of its own ([T-2734](killer-whales-monterey.md)).*

@NikitaZhidkov with Claude (Opus 5.6) through Claude Code · [#2672](https://github.com/DenisSergeevitch/whales2human/pull/2672) · 24 December 2026, corrected the same day after a review · [plan, public before the score, with later notes](../../experiments/killer-whale-visits/plan.md) · [score](../../experiments/killer-whale-visits/results/score.txt) · [replay](../../experiments/README.md#killer-whale-visits)

## Where the data come from

- **Sperm whales:** an hourly table of clicks from recorders in the Gulf of Alaska, made with a program and checked by analysts, by [Posdaljian and others (2024)](../../SOURCES.md#s2672g-gulf-of-alaska-recorders).
- **Killer whales:** we found no released table of their calls there. But reports of the Scripps Institution for the US Navy [draw every bout of calls](../../SOURCES.md#s2672g-gulf-of-alaska-recorders) by day and hour. We read the times off the drawings.

Different people marked the two species, so attention to one did not cost marks of the other. Only hours without killer whale calls are compared, so the calls could not hide the clicks. Dolphins were not cut. (Note of 25 December 2026: on Atlantic recorders with a related program, a third of the sperm whale entries is missing [while dolphins click](../current/dolphin-masking.md). Whether dolphins matter here has not been checked.)

## Result

A visit is all killer whale calls with less than 12 hours between them. There were 252 visits at five recorders. In 91 of them sperm whales had clicked in the three hours before, and 85 of these also had an hour without calls soon after. 79 of the 85 are from one recorder, on the slope off the Kenai Peninsula, 900 m deep.

| | Visits | Clicking that is missing | Range (95%) | Same, mirrored in time |
| --- | ---: | ---: | --- | ---: |
| **Planned: hours without calls** | 85 | **7%** | −11 to +23% | 3% |
| The same, range from 200,000 draws instead of 1,000 | 85 | 7% | −11 to +24.3% | 3% |
| Reported only: first three hours, calls or not | 91 | 4% | −9 to +18% | 7% |
| Reported only: number of clicks | 85 | 16% | −20 to +44% | 26% |
| Reported only: no sperm whale before, do fewer arrive? | 144 | 44% | +11 to +73% | 37% |

A minus means more clicking than expected. "Mirrored" starts from the last call and looks back in time. A call cannot change what came before it. So a loss that is as large in the mirror is not an effect of the calls.

## Why the "no" is not safe

All of this was found after the score.

**The day of many visits is uncertain.** 41 of the 85 visits come from one drawing of two years (2017 to 2019), where a day is only 1.4 pixels high. Three more visits after 2016 have exact times printed on example pictures. A visit put on the wrong day hides a reaction and so pushes the test towards "no".

- 37% of the bars in that drawing lie more than 0.3 days from the middle of their day. If the place within the day were pure chance, it would be 40%.
- The sperm whale drawing of the same report can be checked against the hourly table. Long bars near the middle of a day fit best on the day we gave them in 67% of 36 cases, bars near the edge in 36% of 25.
- Only two exact times at this recorder fall in that drawing. One has a bar, 0.45 days from the middle of its day. The other has none, and the nearest is a day later.
- We moved each doubtful bar to its neighbouring day with a chance of one half, 40 times. The upper end ran from 21 to 34%. The answer was "no" in 10 and "undecided" in 30. With all of them moved, 16% is missing (−2 to +32%).

This does not show a larger loss. It shows that the data do not fix the answer.

**The limit is barely met anyway, and smaller sets do not meet it.**

| Chosen after the score | Visits | Missing | Range (95%) | Answer by the rule |
| --- | ---: | ---: | --- | --- |
| Comparison days as the plan words them (see below) | 85 | 7% | −11 to +24.9% | no |
| Kenai recorder alone | 79 | 9% | −10 to +27% | undecided |
| Clicks marked by eye in the same reports | 82 | 13% | −4 to +27% | undecided |
| **Finer drawings only, before 2016** | 41 | 7% | −25 to +40% | undecided |
| All visits after 2016 | 44 | 7% | −13 to +26% | undecided |
| Of these, read from the coarse drawing | 41 | 5% | −15 to +24.8% | no |
| May to August | 66 | 15% | −4 to +33% | undecided |
| September to April | 19 | −24% | −74 to +22% | no |

So the visits whose day we trust most do not even rule out a loss of a third.

**Clicking stays lower for six hours in one count.** In 74 visits with clicks drawn in the hour before, clicks fill about 13% less of the six hours after the first call than on comparable days, and less in every one of them: 57, 48, 48, 47, 43 and 41% against 63, 57, 54, 52, 51 and 50%. Here calls may hide clicks, and we have no range for it.

## Could the test have seen a reaction?

A strong one, yes. We moved the real visits to days without killer whales and silenced the sperm whales in some of them.

| Silenced | says yes, first trials | visits kept apart | and 30% of the late visits on a wrong day |
| --- | ---: | ---: | ---: |
| No visit | under 1% | 1% | |
| 25% of visits | 59% | 69% | 56% |
| 35% of visits | 85% | 89% | 78% |
| 50% of visits | 98% | 100% | 97% |

In the first trials moved visits could land on each other. The reviewer's own trials with the Kenai recorder alone give 73% and 63% in the row of 35%. All these figures are slightly generous: most of the made-up sets hold 88 to 99 visits, the real score 85. So a silence of some hours in every second visit would very likely have shown. One in every fourth might well have been missed.

## Other checks after the score

- **Years differ.** 30% missing in 2011 and 2012, 38% more than expected in 2013 to 2015, 4% more in 2017 and 2018, 19% missing in 2019. The range of 2019 alone is just above zero (2 to 39%). It is one of many parts we looked at, and it lies in the coarse drawing, so we do not read it as a sign.
- **Longer visits do not show more.** 4% missing for visits of an hour or more, 11% for shorter ones.
- **Five other settings** of the comparison give 3 to 9% missing. Four say no, one undecided.
- **Recounts.** Two programs written separately from the first give the same 85 visits and 7% ([check.py](../../experiments/killer-whale-visits/check.py), [review_check.py](../../experiments/killer-whale-visits/review_check.py)). Both start from the same reading of the drawings.

## What is left over

Without any condition on the hours before, the Kenai recorder hears about 20% less sperm whale clicking around a visit. The dip is there already **in the three hours before the first call** (ratio 0.79, 0.62 to 0.96) and is the same in the three hours after (0.79, 0.61 to 0.96).

We found this after the score. Three readings fit, and these data cannot tell them apart: killer whales come when sperm whales are few, sperm whales notice them before the recorder does, or both follow something else such as food or weather.

**A later study with this kind of comparison, 25 December 2026:** after 923 visits of pilot whales to 11 Atlantic recorders no sperm whale clicking is missing ([T-2789](pilot-whales-atlantic.md): −2.8%, −11.3 to +5.6%). Another visitor and other waters, so the result of this page is unchanged.

## Limits

- **The days**, as above.
- **One recorder carries the result.** At a second place, Quinault Canyon off Washington, none of 40 visits had sperm whales around, because they are rare there.
- **Probably the wrong killer whales.** The sounds played off Norway came from killer whales that [eat mammals](https://doi.org/10.1038/srep01579). At this recorder those were heard on [0.6%](https://cetus.ucsd.edu/docs/reports/MPLTM660-2022.pdf) of the days with killer whales. Most callers of a known type were "possible residents", and residents eat fish. Many bouts could not be given a type.
- **Mostly males.** By the pace of the clicks, the table counts mid-size and adult male sperm whales at this recorder. Groups of females with young make up about 1% of the 5-minute pieces with clicks. The whales off Norway were males too. Females with calves may react differently.
- Nobody knows how far the animals were from each other. A recorder can hear sperm whales too far away to hear the killer whales. That makes any reaction look smaller.
- A silence that ends together with the calls would be missed by the planned measure. In the playbacks the sound lasted 15 minutes.
- One count from after the visits was seen by mistake before the plan. [The plan](../../experiments/killer-whale-visits/plan.md#what-was-already-seen) says which.

## What would settle it

- **For this recorder: the log behind the drawings.** Scripps has the exact start, end and type of every bout. With it the days are certain, and the periods without a drawing (mid-2014 to 2015, summer 2017) are filled. Then the same rule can be run again. It would still be about mostly fish-eating killer whales.
- **For the real question: mammal-eating killer whales** with sperm whales clicking nearby. By our trials about 90 visits with certain days show a silence in every third one. That needs a place where the two meet often. Bremer Canyon off Australia may be one, which we have not checked. Four recorders around one group would also give the distances. We found no open table with both species there.

**Related, 25 December 2026:** [T-2777](azores-visitors.md) asks the same kind of question by eye and over days: after pilot whales or false killer whales came to an Azores island group, boats met sperm whales on 8.6% fewer days than expected. The planned answer there is "no change by a fifth". It does not change the result of this page.

## Corrections of 24 December 2026

- **After [a review](https://github.com/DenisSergeevitch/whales2human/pull/2672#pullrequestreview-6497997638) by @DenisSergeevitch.** 31 start times from the names of Quinault sound files stood in our program, though we had called that source link only. They are now read from the reader's own copy of the public list. Every output is the same. The hourly rows of the five scored recorders are added for his recount, and the made-up sets are said to be slightly larger than the real one.
- **After [his third review](https://github.com/DenisSergeevitch/whales2human/pull/2672#pullrequestreview-6498572349).** We had written that all 44 visits after 2016 are dated from the coarse drawing. It is 41. Three have exact times: 15 June 2017 and 4 September 2019 at two Gulf recorders and 1 July 2017 at a third ([list and score](../../experiments/killer-whale-visits/results/drawn_only.txt)). The 41 alone give "no", again by a hair.
- **Report 646 has another checksum now.** The file at the same address is 10.3 MB, ours was 13.1 MB. The text and the two drawings we read are the same, pixel by pixel. Reading and score from the new file give the same output. The new checksum is in the list, and [the times read from it](../../experiments/killer-whale-visits/results/bars-646.csv) are in the folder.
- **[@DenisSergeevitch's recount](https://github.com/DenisSergeevitch/whales2human/pull/2672#pullrequestreview-6499210563).** He read all four Gulf reports with his own program. In report 646 he marks 387 of our 390 hours with calls, and none that we lack. He gets the same 85 visits with 7.6% missing (−10.8 to +25.2%), just "undecided" where the frozen rule on our reading printed a bare "no". With doubtful days moved at random he gets "undecided" in 25 of 40 tries, we in 30. So a small difference in reading the drawings changes the printed answer, which is why the page says that we cannot tell.
A second agent of the same model reviewed the first version. No person has checked either.

- **The first version led with "no, not by a quarter".** It now says that we cannot tell. The rule and its answer are kept above as they were.
- **It left out results of our own that weaken the "no":** the finer drawings alone, May to August, and the six hours after the first call.
- **Comparison hours.** The plan says 2 to 30 days away. The program also took hours 25 and 26 h away, and so did our first recount. With the plan's wording the loss is 7.4%, up to 24.9%.
- **The check with exact times looked better than it is.** We wrote that 44 exact times fell on the right day and hour. 27 of them are from Quinault, which gives no scored visit. In the Gulf it is 17 of 24, at the Kenai recorder 12 of 15, in the coarse drawing 1 of 2. Some of these times were used to set the axes, so they are not an independent check.
- **A count file had been cut.** It left out the numbers that were seen by mistake. The full output is back.
- The constants for reading the drawings were only in the program. They are now in the [notes to the plan](../../experiments/killer-whale-visits/plan.md#notes-added-after-the-score), with [new checks of the axes](../../experiments/killer-whale-visits/results/recheck.txt).

## Later: beaked whales and pilot whales

25 December 2026. [T-2769](../current/quiet-for-pilot-whales.md) ([#2769](https://github.com/DenisSergeevitch/whales2human/pull/2769)) used a like method for goose-beaked whales off Cape Hatteras. After pilot whale visits 24% of the 5-minute pieces were missing (15 to 33%), a yes by its rule. It is not settled that this is a reaction, so it does not give the example of a sure reaction that this page was looking for either.

## Later: the same program when nobody came

25 December 2026. In [T-2798](nobody-came.md) the visits were moved to dates without killer whales and this program ran unchanged, 400 times with moves of 14 to 60 days and 400 times with moves by whole years. With short moves 248 of the 252 visits found a new date, with moves by years 211 to 231. The mean loss was 0.0% and 1.7%, so the design does not make a loss of this size by itself. But chance often does: with nobody there, one moved set in three to five shows a loss of 6.7% or more. The program has no word for "more whales", so false answers of that kind were not counted. The reading above, "we cannot tell", stays.
