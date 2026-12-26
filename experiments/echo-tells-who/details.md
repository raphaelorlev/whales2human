# Details: does the ground tell who called?

What stands behind the [page](../../theories/failed/echo-tells-who.md) and would make it too long: every pair with its reason, why it failed, two faults of our own, every change that we tried, and each day by itself. The pictures are on the page. 26 December 2026, @Tenischev with Claude Code (Claude Opus 5.6), [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247). [Plan](plan.md) · [Replay](../README.md#does-the-ground-tell-who-called)

## The four rules

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Told apart* means: how often a pair of the one kind has a higher value than a pair of the other. .50 is chance, 1.00 is never wrong. In brackets stand two 95% ranges. The first comes from drawing whole encounters by lot, the second from drawing stretches of five minutes.

| Question | What was asked for | Known sound | **The test** | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Is there a fingerprint? | 50 of 100 calls steady, at most 2 of 100 alike by chance | 84, and .4 | **85, and .3** | held | the ground marks nearly every call with its place |
| 2. Does it tell who, judged by the spacing of the head's pulses? | told apart .65 or more, both ranges above .50 | .78 (.71 to .89; .70 to .87), 190 and 68 pairs | **.47** (.26 to .72; .27 to .71), 51 and 17 pairs | **not held** | like a coin, but with 17 pairs of two voices the range is wide |
| 3. Does it tell who, judged by the whole row of pulses? | the same | .72 (.66 to .75; .66 to .77), 533 and 463 pairs | **.71** (.64 to .75; .62 to .78), 245 and 96 pairs | held | calls with one echo also sound more alike, [within one day](#one-day-at-a-time) a little less clearly |
| 4. Does a quick next call come from the same whale? | from one place: both lower ends above 50 of 100. With one spacing: above 37 | 69 (62 to 83; 60 to 78) and 86 (71 to 93; 76 to 94) | **77** (64 to 88; 64 to 89) of 64 next calls, and 9 of 9 | held, but it counts for nothing | by our plan it speaks of whales only if rules 2 and 3 hold. Now we know why: "from one place" is not "from one whale" |

## Every pair, with a reason

68 pairs stand behind rule 2. Each gets the first reason that fits. We set the reasons after the count ([every pair](every-pair-explained.csv), [output](explain.txt)). A second reader that works by other means finds the same two spacings in 63 of the 68.

| The head says | The ground says | Pairs | Reason |
| --- | --- | ---: | --- |
| one voice | one place | 33 | as we had hoped |
| one voice | not one place | 6 | the echo of one of the two calls is not even like itself, it is too faint or disturbed |
| one voice | not one place | 8 | 10 s or more apart: the whale has moved on, or its echo has changed |
| one voice | not one place | 4 | **we do not know** |
| two voices | two places | 6 | as we had hoped |
| two voices | **one place** | **8** | **two whales in one place, or one whale that has turned** |
| two voices | between the lines | 1 | the echoes are half alike |
| two voices | one place, or between | 2 | the spacings differ, but the rows of pulses are alike. The judge may have misread one whale |

**The 8 pairs of two voices in one place come from five moments, each in an encounter of its own.** These are all calls with a clear spacing around them:

| When (UTC) | Spacings one after the other, in ms | What we make of it |
| --- | --- | --- |
| 6 May 2023, 14:05 | **2.40**, 4.08, 4.02, **2.30** within 30 s | two voices in turn. The echoes of the last three are alike (.64 and .42), that of the first is half like the second (.16) |
| 26 May 2024, 09:29 | 4.10, 4.10, **3.16**, 4.04 within 44 s | in turn, alike .36 and .69 |
| 26 June 2024, 22:47 | 3.92, **4.46**, 3.92 within 47 s | in turn, alike .26 |
| 26 June 2024, 21:25 | 3.34, **2.82** within 9 s | two voices, once each, alike .39 |
| 3 June 2023, 03:42 | 2.44, 2.40, 2.40, **2.26**, **2.52** within 34 s | perhaps one whale whose spacing is hard to read. Then the echo is right here (.70 and .59) and the judge wrong |

## Why it failed

1. **Two whales in one place have one echo, and that does happen.** Seventeen times two calls ran at the same moment, 12 times on the known sound and 5 times in the test. There two whales called for sure. Their echoes are not alike in 9 cases, half alike in 5 and alike in 3. Of 2,512 pairs of calls an hour or more apart 9 are alike.
2. **The ground is not blind.** If every place sounded the same, that would explain our result, too. But two calls of one encounter, 3 to 10 minutes apart, are alike in only 6 of 100 cases in the test (127 of 2,034) and in 3 of 100 on the known sound (225 of 7,780). Two voices within 20 s are alike in 9 of 17 cases, and in 16 of 68 on the known sound. So if the judge is right, a whale that calls shortly after another one is often where that one is.
3. **At this spot the echo is mostly one single copy.** At phr_b_15 and phr_b_16 the strongest copy holds about 40 of 100 parts of the whole echo, at phr_a_04 only 17. One copy says little more than the angle at which the sound arrives. By our estimate two callers have the same echo if their angles differ by less than about .3 degrees, some 5 to 10 m for whales 1 to 2 km away.
4. **The judge may err.** The pulses of a head look different from the side ([Zimmer and others 2005](../../SOURCES.md#s-oax-off-axis-pulse-structure)). One whale that turns between two calls could count as two. The voices in turn speak against it in three of the five moments, but they do not rule it out.
5. **It is not only the small number.** The known sound did better than the test by .31 (.07 to .54, whole encounters drawn by lot).

All of this was asked after the count ([output](after.txt)). It explains, it does not prove.

## Two faults of our own

**The witness heard a little of the voice.** The pulses of a head come again at twice and three times the spacing. If twice the spacing is later than 6.6 ms, the third pulse stands in our fingerprint. The plan had overlooked that, and the check that should have found it could not. So we counted again with a fingerprint that begins at 10.4 ms: rule 2 fails as before, .48 (.26 to .74; .27 to .72). Rule 3 holds, .66 (.58 to .72; .59 to .73). The first half of rule 4 no longer holds, 69 of 100 (48 to 88; 53 to 84). A weak fourth pulse may still be in it.

**The list of calls comes from our older finder,** which adds up energy in too few digits after a loud moment. @GusevV1987 [had found that](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069). Two calls of the test are not found again without the fault. Leaving them out changes no verdict: .47 and .70.

## How we tried to break it, or to save it

| Change | Rule 2, the spacing | Rule 3, the row |
| --- | --- | --- |
| **as planned** | **.47** (.26 to .72; .27 to .71) | **.71** (.64 to .75; .62 to .78) |
| *evened out*, so that faint calls are not at a loss. Asked: .60 | .54 (.34 to .71; .34 to .74) | .71 (.65 to .75; .64 to .77) |
| only spacings that show a second hump at twice the time, as a head does. Asked: .60 | .44, only 18 and 6 pairs | |
| lines drawn elsewhere | .00 to .53 | .67 to .80 |
| only pairs of the same encounter against each other | .54, 7 encounters | |
| only pairs of the same recorder and day against each other, every day counts the same | .43 (.10 to .79) | .64 (.48 to .78) |
| the same, a day counts as its pairs | .50 (.20 to .77) | .67 (.56 to .72) |
| without the encounter with the most pairs | .44 | .70 |
| without each encounter in turn | .44 to .53 | .69 to .72 |
| a second reader that works by other means | .47 (.27 to .76; .26 to .74) | .73 (.56 to .82; .61 to .82) |
| the spacing from the cepstrum, the common way | .55 (.43 to .77; .41 to .75) | |
| calls .5 to 5, 5 to 10 and 10 to 20 s apart | .21, .79, .35 (1, 4 and 12 pairs with two voices) | .75, .73, .67 |

The .00 comes from lines that leave only 14 and 4 pairs or fewer. Under the second reader rule 1 is not held, by one point: 49 of 100 calls are steady where we had asked for 50. It is the stricter one, on the known sound it found 53.

**Each recorder by itself,** rule 2: .42 at phr_b_15 (22 pairs with one spacing, 6 with two) and .48 at phr_b_16 (26 and 10). So it fails at both. phr_b_09 has 3 and 0 pairs, phr_a_01 has 0 and 1, and the other three have none, so nothing can be said there ([output](test.txt)).

**Rule 4 with the line for "one place" drawn elsewhere** ([output](test-around.txt)). As planned, a likeness of .25 or more is one place, and 77 of 100 next calls come from there. All 9 next calls with two clear spacings have the same one. By chance it is 13 of 100: that many of 3,604 pairs of calls more than five minutes apart.

| One place means a likeness of at least | Next calls from one place |
| --- | ---: |
| .2 | 78 of 100 |
| **.25, as planned** | **77 of 100** |
| .3 | 69 of 100 |
| .4 | 55 of 100 |
| .5 | 41 of 100 |

*How to read it:* the stricter the line, the fewer next calls pass it, and with .5 most of them fail. Without the encounter with the most of them it is 75 of 100, without each encounter in turn 73 to 80.

**What else tells the voices apart?** The echo competes with ears that know much less:

| An ear that knows only | Known sound | Known sound, within one day | The test | The test, within one day |
| --- | --- | --- | --- | --- |
| the echo off the ground | .78 | .83 (.75 to .91) | .47 (.26 to .72; .27 to .71) | .43 (.10 to .79) |
| how loud the two calls are | .54 | .58 (.46 to .72) | **.71** (.54 to .84; .54 to .86) | **.71** (.40 to .93) |
| how long ago the first call was, within each class of age | .52 | .55 (.41 to .69) | .59 | .57 (.33 to .82) |
| how steady the two echoes are | .59 | .50 (.32 to .65) | .40 | .63 (.33 to .90) |

*Within one day* means: only pairs of the same recorder and day against each other, and every day counts the same ([One day at a time](#one-day-at-a-time)).

In the test loudness did better than the echo, by .24 (.00 to .45). On the known sound it was the other way round. Within one day the picture is the same, but there the test has only 24 comparisons on six days, and none of the four can be told from chance. We make no rule of it. But who builds on this should take loudness along. @rskvazh had found for hunting clicks that loudness and tone tell whales apart for some seconds ([T-2110](../../theories/current/s09-wideband-hear.md)).

## One day at a time

Our plan holds pairs of equal age against each other. It does not ask for the same day. If on one day all calls come from one whale in one place, all pairs of that day have one echo and one voice. Such a day lifts the score, although within it nothing goes together. @alitsvin saw this and counted again in [#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265): only pairs of the same recorder, the same day and the same class of age, no two pairs that share a call, and every day counts the same. We did it once more with a program of our own, written from the words there ([days.py](days.py), [the test](test-days.txt), [the known sound](known-days.txt)). The numbers are the same, .43 for rule 2 and .64 for rule 3.

**How to read the first table.** Each row is one way to put the days together. In brackets: 95 of 100 draws of whole days by lot. With only six and eight days these ranges are rough.

| How much a day counts | Rule 2, the spacing | Rule 3, the row | Rule 3 on the known sound |
| --- | --- | --- | --- |
| as planned, the days mixed | .47 | .71 | .72 |
| every day the same | .43 (.10 to .79) | **.64** (.48 to .78) | .74 (.66 to .82) |
| as its pairs | .50 (.20 to .77) | **.67** (.56 to .72) | .69 (.67 to .73) |
| as its comparisons | .62 (.24 to .89) | **.69** (.62 to .71) | .69 (.68 to .73) |

**How to read the second table.** Each row is a day of the test on which there are pairs of both kinds. A *comparison* is one pair with one echo against one pair with two. .50 is chance.

| Day and recorder | Pairs with one echo, with two | Comparisons | Rule 3 | In plain words |
| --- | ---: | ---: | ---: | --- |
| 26 April 2016, phr_b_09 | 31, 6 | 93 | .69 | as in the whole count |
| 15 September 2022, phr_b_15 | 5, 3 | 7 | .57 | too few pairs to say |
| 6 March 2023, phr_b_15 | 34, 9 | 100 | .77 | holds |
| 6 May 2023, phr_b_15 | 4, 5 | 14 | .50 | two voices in turn from one place. It is the first of the five moments above |
| 3 June 2023, phr_b_15 | 11, 4 | 20 | .20 | nearly all from one minute, the last of the five moments above. The pairs with one echo are faint calls with unsteady pulses. The pairs with two echoes have nearly one spacing, so perhaps one whale whose echo had changed |
| 9 March 2024, phr_b_16 | 2, 3 | 6 | 1.00 | too few pairs to say |
| 15 March 2024, phr_b_16 | 45, 26 | 384 | .68 | as in the whole count |
| 26 June 2024, phr_b_16 | 50, 32 | 519 | .70 | as in the whole count |

**What follows.** Rule 2 fails in every way of counting. Rule 3 held as planned. But whether it reaches the .65 that we had asked for depends on how the days are put together, and if every day counts the same, chance is not ruled out. Two days of 2024 bring 903 of the 1,143 comparisons. A new test should hold pairs only against pairs of the same day.

## Which places

- **Many places.** 64 of the 68 pairs behind rule 2 come from two recorders at one spot, phr_b_15 and phr_b_16, from March 2023 to June 2024. All 68 come from 16 encounters on 12 days at 4 recorders. The 245 and 96 pairs of rule 3 come from 22 encounters on 16 days at 5 recorders, and only eight days have pairs of both kinds.
- **Other seas.** At 12 recorders off Hawaii, Saipan and Cross Seamount we looked without a vote ([output](other.txt)). There is a fingerprint, too, in 66 of 100 of the 219 calls. But only 2 and 2 pairs have two clear spacings, so nothing can be said about who. At the Kona recorder hawaii_k_33 none of 40 calls is steady. #3086 had already said that too many calls in its list are no calls. In the Gulf of Mexico the echo often comes so early that it falls among the whale's own pulses.
- **Whales that we do not hear.** If the second whale is too faint for our list, the next call in the list is again one of the first.

## How it was checked

- **A second program** written from the words of the plan, in plain Python without libraries, counts the same: .47, .71, 77 and 100 ([recount.py](recount.py), [output](test-recount.txt)).
- **Two other readers** of the sound are in the table above ([second](test-second.txt), [cepstrum](test-cepstrum.txt)).
- **What the test could see.** Drawn by lot from the known sound, rule 2 holds in 84 of 100 tries and is undecided in 12. If the echo knows nothing of the caller, it holds in 4 ([output](power.txt)). The test had fewer pairs than these tries, 51 and 17 instead of 93 and 36, because the calls there stand further apart.
- **When what was public.** The [plan](https://github.com/Tenischev/whales2human/blob/9dbfe8d29/experiments/echo-tells-who/plan.md) with all programs was online at 23:57:52 UTC on 25 December. The test sound was read from 23:57:53 and counted from 23:59:12.
- **The recordings are not new to us, the question is.** We had used them before: the first 7 ms of these calls in #3086, their echo off the waves in [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994), the ground's echo of hunting clicks in [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) and of 14 calls in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975). Nobody had held the ground's echoes of two calls against each other.
- **What needs no sound.** All counts of the test run from tables in [this folder](../../experiments/README.md#does-the-ground-tell-who-called). The [302 recordings](recordings.csv) are listed with size, MD5 and SHA-256.
