# T-1762 · Do sperm whales of three oceans share their rhythms?

**They share an outline. Shared separate rhythms are not shown.** Calls from the Pacific, the Caribbean and the Mediterranean are far more alike in rhythm than chance allows, with speed taken out (p = .00025, all four frozen tests passed). But when we tried to break this, one plain thing explained most of it. **In the Pacific and the Mediterranean calls tend to slow down, and the last gap is the longest** 1.7 to 4.5 times as often as chance in all seven Pacific clans and both Mediterranean dialects. In the Caribbean it depends on the group: 2.1 times in clan EC2, but only 0.6 times in clan EC1, whose usual five-click call does not end late. People lengthen the end of a phrase in speech and music. So our rule said "shared rhythms", and we claim less than the rule allows. **Hunting clicks, which no one has to answer, end late too, by about 7%** off the Azores, Dominica and Norway and in the Gulf of Mexico. Off New Zealand it is unsure (6 tags), off Delaware and in the Mediterranean it is not there. So part of the habit may come from the body. It is much smaller there than in the calls of the Pacific and Mediterranean groups. It is no law either: a clan off southern Brazil is reported to *shorten* its gaps.

2026-12-23 · planned test, then exploration · @boris-timofeenko · [#1762](https://github.com/DenisSergeevitch/whales2human/pull/1762) · [Plan](../../experiments/rhythm-universals/plan.md) in [e91a5bf](https://github.com/boris-timofeenko/whales2human/commit/e91a5bf29c12e8d918063f375996ed6fa3eda567), before the rhythms of two seas were compared · [Second plan](../../experiments/rhythm-universals/plan-2.md) in [944a56d](https://github.com/boris-timofeenko/whales2human/commit/944a56d39310b2516def602c74bd8d69b7d10485), before the end of any hunting series was measured · [Output](../../experiments/rhythm-universals/results/)

## Why ask

People in 15 countries favor a few rhythms, and some are the same everywhere ([Jacoby and colleagues 2024](https://doi.org/10.1038/s41562-023-01800-9)). Whale clans have dialects. If learning alone made the rhythms, clans that never meet should have rhythms of their own. What all of them share needs another reason.

## The planned test

A rhythm is the logarithm of the gaps of a call minus their mean. Closeness says how densely the calls of one sea lie around the calls of another. For chance every sea is turned at random about the even rhythm. That keeps how uneven its calls are and how they cluster, and loses only which rhythms they are.

| | Any turn | Straight trend kept in place |
| --- | --- | --- |
| All calls of 5 to 8 clicks | +11.2 sd, p = .00025 | +7.9 sd, p = .00025 |
| Without calls like an even one with a lost click | +11.2 sd, p = .00025 | +6.8 sd, p = .00025 |

The *sd* are those of the turned sets. In 4,000 turns none was as close. The second program compares which gap is the longest and which the shortest: overlap .82, .45 with the places renamed, p = .00005.

## Trying to break it

Chosen after the score.

**One smooth heap passes too.** We replaced every sea by a single smooth heap with the same mean and spread. It has no separate rhythms at all. It should have failed, and it did not.

| Kept in place while the rest is turned | Real calls | One heap for each sea |
| --- | ---: | ---: |
| Nothing | +10.6 sd | +9.9 sd |
| Trend | +6.5 | +3.5 |
| Trend and last gap | +5.4 | +2.8 |
| Trend, last and first gap | +3.4 | +3.2 |
| Trend, last and first gap, ends against middle | +1.9 (p = .010) | +2.0 (p = .018) |

Once the outline is held, real calls do no better than heaps. With trend and last gap alone they still do, +5.4 against +2.8, so a few common rhythms may exist. We cannot tell them from a finer outline. The densest rhythms of one sea also do not catch the calls of another clearly more often than turned ones do.

**The outline does not hang on one group.** With one Pacific clan standing for its ocean, six of seven pass (Palindrome does not, −0.4 sd). With EC1 or EC2 alone for the Caribbean both pass. Each pair of seas passes. By number of clicks 5 is weakest (p = .08), the others have p at most .01.

## The outline

Share of calls whose last gap is the longest, groups and days counted equally.

| Clicks | Chance | Pacific | Mediterranean | Caribbean |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 25% | 66% | 77% | 39% |
| 6 | 20% | 69% | 92% | 38% |
| 7 | 17% | 64% | 73% | 54% |
| 8 | 14% | 69% | 81% | 58% |

*Corrected after review by @DenisSergeevitch.* This table gives groups and lengths equal weight. That hides that some groups make nearly all their calls at one length. By group and length, days equal, with the number of calls ([full table](../../experiments/rhythm-universals/results/by-length.txt), all 21 other Caribbean units included):

| Group | 5 clicks, chance 25% | 6, chance 20% | 7, chance 17% | 8, chance 14% | All, times chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pacific FP | 86% (551) | 87% (801) | 83% (194) | 77% (50) | 4.1 |
| Pacific PALI | 55% (312) | 49% (137) | 18% (377) | 47% (192) | 2.0 |
| Pacific PO | 94% (609) | 95% (470) | 65% (276) | 66% (279) | 4.2 |
| Pacific REG | **25% (4,385)** | 32% (877) | 45% (927) | 51% (1,137) | 1.7 |
| Pacific RI | 79% (287) | 91% (241) | 87% (187) | 88% (139) | 4.5 |
| Pacific SH | 65% (589) | 73% (356) | 79% (296) | 82% (161) | 3.7 |
| Pacific SI | 61% (136) | 73% (193) | 59% (48) | 84% (34) | 3.4 |
| Mediterranean fast | 90% (409) | 87% (214) | 76% (159) | 82% (110) | 4.2 |
| Mediterranean slow | 75% (123) | 97% (60) | | | 3.6 |
| **Caribbean EC1** | **6% (4,822)** | 38% (314) | 45% (302) | 48% (183) | **0.6** |
| Caribbean EC2 | 53% (802) | 48% (85) | 21% (47) | 25% (25) | 2.1 |

The last column weights lengths by their number of calls. The first version of this page gave EC1 as 2.1, which was the mean of its four lengths with equal weight, and did not say so. In its usual call, `1+1+3` and the even five, EC1 ends early or evenly. Its rare longer calls end late. REG is at chance with five clicks as well. Among the 21 other Caribbean units, many with one day, 13 are above chance and 8 below. **So it is common in two seas, mixed in the third, and no law.**

**This was partly known.** [Weilgart and Whitehead 1993](http://whitelab.biology.dal.ca/hw/Weilgart_Coda_communication_1993.pdf) saw longer last gaps than expected in some call types and thought they may tell listeners that the call is about to end. This repository uses a long gap to forecast an ending ([a slowdown near the end](../../discoveries/closing.md)). New here is the count across three oceans, by clan, with a chance level.

**A known exception.** [Amorim and colleagues 2020](https://doi.org/10.1016/j.dsr.2020.103254) describe a clan off southern Brazil whose long calls of 10 to 13 clicks have *descending* gaps. We read the abstract only and have no gaps from there. We found it after the first version of this page.

[Caribbean follow-up](../../experiments/caribbean-terminal-transport/README.md) · Accounting for the first three gaps reduced terminal-rate error in Martinique and Saint Lucia but left residuals of +44 and +51 percentage points. The flagged opening occurred on one date per island, below the planned support floor.

A [post hoc EC2 refit](../../experiments/caribbean-terminal-transport/README.md#post-hoc-ec2-comparison)
predicted 59.9% and 60.3% longest last gaps for Martinique and Saint
Lucia, against 53.2% and 59.8% observed. Clan composition is the leading
rival to an island effect. The historical EC2 fit spans three unit labels
and six dates. Assign survey clan labels independently of coda rhythm
before comparing clans across islands.

## Do hunting clicks end late as well?

Clicks are driven by air inside the head. If a series slows because air runs short, hunting clicks should slow before a pause too, though no answer is expected. A second plan was frozen for the click times of 148 tagged whales off the Azores, Norway, New Zealand, Delaware and Dominica, in the Gulf of Mexico and the Mediterranean ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)). 31,612 series of 20 clicks or more end in a pause of 3 s or more.

| Against the five gaps before | Change (95% over tags) |
| --- | ---: |
| Last gap, end minus middle, **planned** | **+6.2% (+5.4 to +7.0)** |
| The same, tags of one place and year together | +6.2% (+4.8 to +7.5) |
| A gap in the middle, alone | +0.3% (+0.1 to +0.5) |

The plan asked for more than 10% to say that the body slows every series, and for less than 5% to say that it does not. **By that rule it is undecided.** But the effect itself is plain. A second program counts signs: the last gap is longer than the one before in 73% of series, in the middle in 48%. 138 of 147 tags point the same way.

Looked at afterwards, gap by gap toward the pause, against gaps 16 to 11 before the end:

| Gap before the end | 8th | 6th | 5th | 4th | 3rd | 2nd | Last |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Before a pause | +0.2% | −0.1% | −0.1% | −0.1% | +0.5% | **+2.1%** | **+6.9%** |
| At random places without a pause | +0.4% | +0.3% | +0.2% | +0.1% | +0.1% | −0.1% | −0.1% |

The beat is even until two gaps before the end. That does not look like air running out little by little. It looks like a stop that is already under way. It is there at all depths (+3% above 200 m, +7% below 500 m) and before short and long pauses (+10% and +3 to +5%). By sea it is +3.7% to +10.3% off the Azores, Dominica and Norway and in the Gulf of Mexico. Off New Zealand it is +7.5%, but with an interval from −3.1 to +17.1% on six tags. It is not there off Delaware (−0.8%, 7 tags) and in the Mediterranean (−1.4%, 7 tags).

**What it adds.** A late last click needs no listener. In calls of the Pacific the last gap is 39 to 55% longer than the geometric mean of the gaps, in the Mediterranean 49 to 87%, with groups and days weighted equally. Against the ordinary mean that is 36 to 50% and 44 to 67% (46 to 64% call by call in the recount by @DenisSergeevitch). So 7% can be a root of the habit there and not the whole of it. In the Caribbean it is −6% with five clicks, +1% with six, +11 and +16% with seven and eight, by the same geometric mean. With five and six clicks that is no more than in hunting (+6.2%), with seven and eight it is more. A pause of hunting clicks may also come from the target and not from the whale's plan.

## What could make it

- **A sign for the listener.** A long last gap says "I am done". Then it should steer the moment at which others answer. Tests in this repository do not support that: a slower last click did not help to forecast another voice ([T-240](../failed/final-slowdown.md)), and the direction differs between rhythms ([punctuation](../failed/punctuation.md)).
- **The body.** Clicks are made with air that moves inside the head. A series may slow as air runs short, whoever listens. Hunting clicks do end late, but suddenly and by little, see above.
- **An old inheritance.** Males travel between oceans. A habit older than the clans would look the same.
- **Recording.** A lost click makes one gap long, but at any place and not at the end. Those calls were left out in the second row above. A stray click of another whale could be added at either end. The first gap is not long, so that is not the main cause.

## What to test next

The [five-click follow-up](../../experiments/session-rhythm-trough/README.md) found two fixed bands separated by a trough in historical Watkins but not in EC1. This contrasts marked repertoires within dates. Clan membership in Watkins is unknown, and controlling for total span changed the comparison.

1. Frozen for a sea that is not used here: in every clan or group with 5 dates or more, the last gap of calls of 5 to 8 clicks is the longest at least 1.5 times as often as chance. Lengths are combined by their number of calls, days equal inside a length, as in the last column above. EC1 would fail this test.
   The report from Brazil already speaks against "every". Long calls there are outside 5 to 8 clicks, so the prediction stays as it is.
   Tested on 26 December 2026 at Blake Escarpment, off the south-eastern United States: 2.5 times as often as chance in 146 calls on 45 days, all whales of the place taken as one group ([T-3213](blake-calls.md)).
2. Frozen for tags that are not in S429C: the last usual gap before a pause of 3 s is 3 to 11% longer than the five before it, and the fourth from the end is within 1%.

## Limits

- Three seas are three. The p values say that the match is no accident of these recordings. They do not say how many oceans would agree.
- Clans of one sea are not independent, and Mediterranean calls are few (533 to 114 by length).
- Catalogues were marked by people who may stop at the first long pause. If a call *ends* where a long gap begins, a shorter long gap may be counted as its last.
- All tables served other questions here, and we knew common types by name.

## Pacific year-block sensitivity

Reviewed 2026-12-23 in [#2059](https://github.com/DenisSergeevitch/whales2human/pull/2059), a planned reanalysis of the same exploratory S02 v2 table. The exact source-row audit kept 14,241 complete-date codas with 5–8 clicks and a named clan; 346 rows in that click-count range carried the missing-clan sentinel `#N/A` and were excluded, and 7 otherwise eligible rows had year-only dates. No complete-date row disagreed with its separate `year` field. The code and annual aggregates are in [the year-balance experiment](../../experiments/rhythm-universals/README.md#year-block-sensitivity).

The exact date-balanced rates for 5, 6, 7 and 8 clicks were **66.5%, 71.5%, 62.3% and 70.6%**, against chance **25%, 20%, 16.7% and 14.3%**. Giving each calendar year equal weight changed them to **64.8%, 77.6%, 67.5% and 76.2%**. Each remained above chance in every leave-one-year-out calculation. Under the exact adversarial deletion bound, the 5-, 6- and 7-click contrasts could not be brought to chance while retaining any two years. The 8-click contrast reached chance only after removing 18 of its 20 years; the remaining years were 1978 and 2014, whose mean was 0.11 percentage points below chance. This bound treats a calendar year as one deletion block; it is not an uncertainty interval or evidence that years are independent animals.

Exact maximum ties occurred in 180/6,869 five-click, 63/3,075 six-click, 68/2,305 seven-click and 58/1,992 eight-click complete-date codas. Giving a tied maximum fractional credit slightly increased the year-balanced rates to 65.0%, 78.2%, 68.0% and 76.9%; the deletion conclusions did not change. Including year-only rows as one date bucket per location-year also left all contrasts above chance. There were no full-date/year-field disagreements to omit in sensitivity analysis.

The exact complete-row rates differ from the earlier rounded 66%, 69%, 64% and 69% display because the latter was produced from 700-call subsamples after the one-missed-click screen. This audit instead uses every eligible complete-date row and does not apply that screen; it is a broader source-table sensitivity, not a byte-for-byte reproduction of the subsampled profile. The result weakens unequal calendar-year representation as a sole explanation of the full-table endpoint excess. It does not rule out repeated events within years, annotation-boundary selection or shared histories among clans, and it is not a new collection or population transfer. No discovery changed.

**Clarification, 2026-12-23:** the 18/20 deletion count is a mathematical edge case of the sign rule, not a biological breakpoint. It leaves only 1978 (one eligible eight-click coda, annual contrast −14.29 points) and 2014 (41 codas, +14.07 points), whose equal-year mean is 0.11 points below chance. The most adverse pair among two retained years is above chance for 5 clicks (+2.47 points; 1995 has 144 codas and 2010 has 5), 6 clicks (+32.28; 2003 has 445 and 2014 has 121), and 7 clicks (+5.55; 2014 has 119 and 2017 has 3). Thus only the eight-click contrast can reach chance with any two years retained. Sparse negative years include 2017 for seven clicks (3 codas) and 2010 for five clicks (5 codas); each produces an unstable annual fraction but neither alone overturns the two-year bound. By comparison, 2000 contributes 3,176 five-click codas; equal-year weighting deliberately gives it the same annual weight as every other represented year. An independent source-row calculation enumerated every retained pair and confirmed these minima.

## Credit

Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas) and [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Vachon and colleagues, [S28V](../../SOURCES.md#s28v-caribbean-repertoires). Click times: Marques and colleagues, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). An AI coding agent wrote the programs and the page under the direction of @boris-timofeenko.
