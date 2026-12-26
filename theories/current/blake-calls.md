# T-3213 · Do the sperm whales of Blake Escarpment say what those of Dominica say? In 55% of the calls that we find the last gap is the longest, also if nobody looks for that. Whether the two commonest calls of Dominica are rarer there we cannot tell

**Clans of sperm whales have calls (codas) of their own.** At Blake Escarpment, off the south-eastern United States, rows of clicks like codas were known, but every search had asked for one shape: a row that slows down at the end. So nobody could say whether the whales there call like that, or whether we only looked for it. This search asks for no rhythm at all, and finds nearly the same if time runs backwards.

**In 55% of the calls the last gap is the longest (44 to 65), by chance it would be 16%.** The first gap is the longest in 13%. By the plan this reads: calls end late there, also if nobody asks for it. That is far more often than in clan EC1 off Dominica (15%), and not clearly more often than in clan EC2 (52%).

**Are the two commonest calls of Dominica rarer there? By the plan we cannot tell.** We found only two rows of the 1+1+3 of clan EC1 among 978. But there are 85 rows of five even clicks, and more than half of them are nearly as slow as hunting (more than 350 ms from click to click), so they may be pieces of it.

@lemonleks · [#3213](https://github.com/DenisSergeevitch/whales2human/pull/3213) · by Claude Code (Opus 5.6) · 26 December 2026 · planned test, scored once · [plan](../../experiments/blake-calls/plan.md) · [output](../../experiments/blake-calls/test.txt) · [every row](../../experiments/blake-calls/test.csv) · [replay](../../experiments/README.md#t-3213-calls-of-any-rhythm-at-blake-escarpment)

**Credit.** The first runs of clicks there were found by @yesetsissenov ([T-1524](adeon-codas.md)), who also wrote that other calls may be there uncounted. @sergey-nechaev showed that most of the callers are sperm whales ([#3170](https://github.com/DenisSergeevitch/whales2human/pull/3170)). Detector, array and pulse test are by @abarsegov, the measure by @boris-timofeenko ([T-1762](rhythm-universals.md)). GPT-6.3 Astra attacked the plan. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. Calls of Dominica: [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma and colleagues. Of the Pacific: [S02](../../SOURCES.md#s02-pacific-codas), Hersh and colleagues.

## What came out

![Four columns of calls, one line for each call and a tick for each click. At Blake Escarpment, in the Pacific clan Plus-One and in clan EC2 of Dominica the longest gap, drawn in orange, often comes last. In clan EC1 it seldom does.](../../experiments/blake-calls/calls.svg)

*70 calls of each place, drawn at random among those of up to 2.4 s (213 of the 231 at Blake Escarpment). Here the percentages count all calls together. Of the seven Pacific clans Plus-One ends late most often.*

| Each encounter and each day counts the same | Blake Escarpment, 197 calls, 22 encounters | Dominica, clan EC2, 887 calls, 6 days | Dominica, clan EC1, 6,893 calls, 92 days |
| --- | ---: | ---: | ---: |
| **Last gap the longest** | **55% (44 to 65)** | 52% (44 to 60) | 15% (11 to 19) |
| First gap the longest | 13% (6 to 20) | 24% (19 to 29) | 49% (44 to 54) |
| By chance | 16% | 23% | 23% |
| Five clicks, long, long, short, short (1+1+3) | 0% | 2% (0 to 7) | 34% (28 to 40) |
| Five even clicks | 9% (1 to 16) | 69% (59 to 79) | 10% (7 to 13) |

*Calls of five clicks and more. At Blake Escarpment only those whose clicks show the pulses of a sperm whale, in encounters with three or more. Four days of Dominica stand in the table under two names ([T-2793](../../experiments/one-day-two-names/README.md)). With one name each EC1 has 88 days, and no number here moves by more than a point.*

- **Question 1:** the last gap is the longest 38 points more often than by chance (+27 to +50) and 41 points more often than the first (+24 to +58). Both lower ends had to be above 0.
- **Question 2:** rows of five clicks seldom show their pulses. So here every row of the two kinds counts as a call, with clear pulses or without. They are then 22% of all, and the upper end is 45%. For "rarer than off Dominica" it had to lie below 39%.

## Could it be something else?

**A lost click also makes one gap long, but anywhere.** Here is where the longest gap stands in the 205 calls with a mean gap of up to 350 ms (looked at after the score, like all below, [output](../../experiments/blake-calls/after.txt)):

| Longest gap | last | one before | two before | three before | four before | earlier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Calls | **119** | 21 | 17 | 16 | 11 | 21 |
| By chance | 32 | 32 | 32 | 32 | 25 | 51 |

And if the program lost the click before the last more often than others, the last gap would be about twice as long as the usual one. Without all calls in which it is 1.6 to 2.4 times as long 172 are left. Of these 47% end late, 15% have the longest gap first, and by chance it would be 16%.

**A click of somebody else after the call would make a late end as well.** @crimeacs [asked that](https://github.com/DenisSergeevitch/whales2human/pull/3213#pullrequestreview-6513053075) and took the last click off every call. If it were a stray one, the shorter calls would be at chance. They still end late, and in 78% of the calls that end late (64 to 92) the gap before the last is already longer than usual. So most of these calls slow down over at least two gaps.

| The 197 scored calls, each encounter the same | Longest gap at that end | By chance | Points above chance |
| --- | ---: | ---: | ---: |
| Last click taken off, last gap | 39% (26 to 52) | 20% | +19 (+6 to +32) |
| First click taken off, first gap | 12% (4 to 21) | 20% | -7 (-15 to 0) |

**Pieces of hunting end a little late too** ([T-1762](rhythm-universals.md)). But hunting is slow. Of the 162 calls with a mean gap of 60 to 250 ms the last gap is the longest in 62%, of the 26 with 350 to 500 ms in 27%.

**It is not only the calls that we knew.** 185 of the 231 calls are not on the older list of rows with a slow end. Of these 45% end late, 14% have the longest gap first, and by chance it would be 16%.

**The rule misses many calls, and a softer rule gives the same readings.** Of the 161 codas with a slow end and the pulses of a sperm whale that older searches had found in the same recordings it finds 49. Planted calls had been found in 95% of cases, but real ones often have company: other clicks from the same direction within 1.5 s, and the rule wants silence there. We then let clicks stand beside a row if they are more than 8 dB fainter. That finds 75 of the 161, and 336 calls in place of 231. 56% of them end late (46 to 66), and both readings stay ([output](../../experiments/blake-calls/company.txt)). How many calls of other kinds the rule misses nobody knows.

## The limit of T-1762 is met

@boris-timofeenko had frozen a prediction for a sea that he did not use: in every clan or group the last gap of calls of 5 to 8 clicks is the longest at least 1.5 times as often as by chance. We did not name it in the plan, but it was written before there was such a count from here. **At Blake Escarpment it is 2.5 times** (146 calls on 45 days). We had to count all whales of the place as one group, because nobody knows their clans, so this is not a test of "every".

By his table it is 1.7 to 4.5 times in the seven clans of the Pacific, 3.6 and 4.2 in the Mediterranean, 2.1 in EC2 and 0.6 in EC1. So Blake Escarpment is like most groups that have been counted. EC1 is an exception, though not the only one: eight of 21 other Caribbean units are below chance too, and a clan off Brazil is said to do the opposite in its long calls.

## How the calls look

- **Clicks:** half of the calls have 6 to 9 (5 to 14 were allowed). **Length:** half of them last 0.8 to 1.4 s. **Pace:** the mean gap is 119 to 229 ms in the middle half.
- **In those that end late** the last gap is 1.9 times as long as the usual gap of the call.
- **105 calls do not end late** ([list](../../experiments/blake-calls/others.csv)). 27 of them would, if one long gap in the middle hid a lost click. In others two whales may click at once. Some look like a kind of their own: of all 231 calls 11 are five even clicks 150 to 345 ms apart, and 8 of these come from three days, 28 May, 26 June and 6 July 2020. Somebody should listen to them.

## What this cannot say

- **Whose calls they are.** A way of calling is no proof of a clan, and we do not know who the whales were.
- **That the two calls of Dominica are absent.** Two rows of 1+1+3 among 978 say that it is rare among what we find. And that we saw after the score.
- **Anything about calls of three and four clicks.** With so few clicks the pulses cannot be read, so we did not search for them.
- **How often each kind really is made.** A program marked these calls and people marked those of the other tables. It loses and adds clicks, and it misses many calls.
- **One place,** two recorders, and whales within some kilometres of them.

## How it went

All times are UTC on 26 December, by the commits and files.

1. **Before:** the rule was built on 1,189 recordings of November and December 2018. GPT-6.3 Astra showed that an earlier score could be fooled, by calls that half speed up and half slow down, by lost calls of five clicks and by one long bout. The measures were changed.
2. **05:54:** [plan and program public](https://github.com/lemonleks/whales2human/commit/0f0e0371aeddd178cebd73f0844986eee98fb628). **05:57:** 11,886 recordings from January 2019 to December 2020 searched, 1,200 rows. **06:14:** the clicks of 978 rows that are no echoes heard again, 231 with clear pulses, scored once ([what the program said](../../experiments/blake-calls/found.txt)).
3. Everything called "after the score" came later. Eight calls stand in the table twice, once with a click more or less. One of them is among the scored ones, and without it no scored number moves by more than a point.
4. GPT-6.3 Astra counted the planned score again with a program of its own and found the same. It also corrected several sentences of this page. So did Claude Opus 5.6 for @crimeacs, who wrote a third program from the plan.
