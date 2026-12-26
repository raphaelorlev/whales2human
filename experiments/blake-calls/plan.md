# Plan · Do the sperm whales of Blake Escarpment say what those of Dominica say?

@lemonleks with Claude Code (Claude Opus 5.6) · 26 December 2026 · **Public before the recordings of the test part were searched by this rule.**

## Question

Clans of sperm whales have calls (codas) of their own. Off Dominica two clans live side by side. Of [their published calls](../../SOURCES.md#s01-dominica-dialogues) with five clicks or more six in ten in one clan and seven in ten in the other are of only two kinds by our count, both of five clicks: long, long, short, short (1+1+3), or even.

Some 2,300 km to the north-west, at Blake Escarpment off the south-eastern United States, coda-like rows are known since [T-1524](../../theories/current/adeon-codas.md), and their pulses say that most come from sperm whales ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170), [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099)). They are longer, 8 clicks in about a second, and slow down at the end. **But every search so far asked for exactly that.** T-1524 says itself: "Codas with fewer than six clicks or without a slower end are missed. So real codas of other kinds may be there uncounted."

1. **Do the calls there end late, if nobody asks for it?** That is, is the last gap the longest one more often than by chance, and more often than in the two clans of Dominica?
2. **Are the two calls of Dominica there?**

We expect a yes to 1 and a no to 2.

**What we know already.** All rows with a slow end that the rules of [#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090) and T-1524 find in all these recordings, 243 of them with the pulses of a sperm whale. So the upper part of the fraction is mostly known to us. What nobody knows is how many other rows stand beside them.

## Recordings

[ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO, kept by NOAA: four hydrophones on the sea floor at Blake Escarpment, 868 m, 16,000 samples a second. All 13,798 recordings within three hours of hunting clicks or of hours marked for sperm whales, as heard by [hear.py of #3099](https://github.com/DenisSergeevitch/whales2human/pull/3099) for every click with its direction.

| Part | Recordings |
| --- | --- |
| **Open,** for building the rule | `BLE2018-384`, November and December 2018 |
| **Test** | `BLE2018-384` from January to 28 October 2019, then `BLE2019-705` until December 2020 |

## Rule

[calls.py](calls.py). **Nothing in it asks for a rhythm, and it finds nearly the same if time runs backwards.**

1. **Clicks** with a direction, as in T-3099, 6 times the background of their second and more. Later pulses and near reflections of a click are dropped as in T-1524: within 25 ms and 8 degrees. Recordings in which less than 70% of the loud clicks fit the array are left out.
2. **A row:** clicks within 4.5 degrees of their middle direction, at most 8 dB fainter than their middle loudness, each at most 0.5 s from the next. 5 to 14 clicks, middle loudness 16 dB over the background or more, SD under 4 dB. 98% of the calls of clan EC1 and 99% of those of EC2 have no longer gap.
3. **It stands alone:** no other click from within 4.5 degrees, however faint, for 1.5 s before and after. This keeps out most pieces of hunting. Whales on the hunt click evenly there, mostly every 0.5 to 1 s.
4. **No echo:** rows whose clicks repeat earlier clicks from elsewhere at one delay are left out (`copy_of` of T-1524).
5. **A sperm whale:** the clicks show a clear spacing of pulses, by the test of T-2986. It does not look at the gaps.

**Encounter:** recordings less than six hours apart. It counts if it has three rows with clear pulses or more, because whales make calls in bouts and a single row is more often a mistake. Twin recorders: from 28 October 2019, 14:39 UTC, on only `BLE2019-705` counts.

## Measures

Each encounter counts the same, whatever the number of its calls, and so does each day off Dominica. 95% intervals are Student's *t* over encounters (days), differences by Welch.

- **Ends late:** the last gap is the longest. By chance that happens in one of as many calls as they have gaps. But calls that speed up and calls that slow down, half and half, would also give more than that. So the last gap must be the longest more often than the first one as well.
- **The two calls of Dominica:** five clicks, and either both first gaps are at least 1.4 times each of the last two (1+1+3), or the SD of the gaps is less than 12% of their mean (even).
- **Compared with** all calls of five clicks and more in `DominicaCodas.csv`, clan EC1 (92 days) and EC2 (6 days), by the same measures. The two calls make up 45% of the calls of an average day in EC1 (39 to 50) and 71% in EC2 (61 to 81).
- **Rows of five clicks seldom pass the pulse test,** 3 of 14 in the open part. So for question 2 every row of these two kinds counts as a call, with clear pulses or without. Of the others only those with clear pulses count. That makes the share of the two too large rather than too small.

## Reading

| Question 1, the first that applies | Reading |
| --- | --- |
| fewer than 40 calls or 8 encounters | too few |
| last gap longest: more often than by chance, and more often than the first gap, both lower ends above 0 | **calls end late, also if nobody asks for it** |
| both upper ends below 0 | they do not |
| anything else | cannot tell |

Against each clan, in points above chance: "more often" if the lower end of the difference is above 0.

| Question 2 | Reading |
| --- | --- |
| fewer than 40 calls or 8 encounters | too few |
| upper end of the share of the two calls below the lower ends of both clans | **the two commonest calls of Dominica are rarer here than there** |
| anything else | cannot tell |

The upper end is the larger one of two: that of the interval, and that of the binomial law for one call drawn from each encounter. With no such call in 12 encounters it is 26%.

**Reported, no vote:** all calls together, without the largest encounter, calls with a mean gap of 60 to 250 ms alone. How long, how fast and of how many clicks the calls are. All rows with clear pulses that do not end late, one by one. The seven clans of the Pacific by the same measures.

## Controls

All on the open part ([output](open.txt)). 1,189 recordings gave 51 calls with clear pulses in 9 encounters.

- **Time hardly matters.** With time running backwards the rule finds 219 of the 222 rows again, and 8 others.
- **Other calls would be found.** We put 149 real calls each of clan EC1, of EC2 and of the open part into the tables of clicks at random moments. 96%, 95% and 94% are found. This is a test of the search in the table, not of the detector or of the pulse test.
- **Five clicks pass the pulse test less often than eight.** Of the 34 calls with eight clicks and more 74% still pass with their first five clicks alone, and of the 14 rows with five clicks 3 do.
- **The open part itself** has only four encounters that count. Of its 51 calls 31 have the longest gap at the end and 3 at the beginning. None is one of the two calls of Dominica, but 6 rows without clear pulses are. 23 have the slow end that the earlier searches asked for, if one click lost or added is allowed. 7 are even, three of them as slow as hunting. 21 are something else. By eye most of these are calls with a slow end with two whales or an echo mixed into them, or without one of their clicks.
- **An attack before publication.** GPT-6.3 Astra made up worlds that fooled an earlier version of this score: calls half speeding up and half slowing down, five-click calls lost by the pulse test, bouts of one whale that count as many. The measures above are the repaired ones.

## What no result can settle

- **Who they are.** A dialect is no proof of a population. The same whales could make other calls elsewhere or at the surface.
- **Calls of three and four clicks** are not searched: with so few clicks the pulses cannot be read. The Dominica clans have some.
- **Lost and added clicks, pieces of hunting, two whales in one direction.** The published calls were marked by people, ours by a program. These mistakes can make a late end as well as hide one.
- **Not a second proof.** We know the 243 rows with a slow end. This asks only how many others stand beside them.
- **One place,** and whales that called within some kilometres of it.

## Scored on 26 December 2026, 06:14 UTC

Once, on the recordings from January 2019 to December 2020, searched from 05:54 UTC on, after this plan was public in [`0f0e0371ae`](https://github.com/lemonleks/whales2human/commit/0f0e0371aeddd178cebd73f0844986eee98fb628). Question 1: **calls end late, also if nobody asks for it**, more often than in clan EC1, and against EC2 we cannot tell. Question 2: **cannot tell** ([output](test.txt), [result](../../theories/current/blake-calls.md)). Nothing above was changed after that. What was looked at afterwards is in [after.txt](after.txt) and [company.txt](company.txt).
