# When one whale stops clicking, does the other soon stop too?

[#1274](https://github.com/DenisSergeevitch/whales2human/pull/1274) · @solucas1, prepared with Claude Code (Claude Opus 5.6) ·
[Plan](../../experiments/partner-silence-plan.md) · [Replay](../../experiments/README.md#partner-silence) · 2026-12-21

**The gap did not improve the average forecast beyond the listener’s own clock.** A foraging sperm
whale clicks for about 40 minutes, then goes quiet and climbs to breathe. After
one tagged whale had been quiet for three minutes, the other’s last click
was no later than ten minutes after that point in **42 of 110** cases.
[Four of those clicks had already occurred](#which-endings-were-still-ahead). Matching on elapsed time in its
other clicking bouts gave **40.42** expected endings. We set the test and its failure
conditions [before counting](../../experiments/partner-silence-plan.md) any ending after a cue.

*Corrected 24 December 2026:* four of the ten dates include whales exposed to sonar. On the six other dates the excess is larger, +.082, but not
clearly above zero (95% −.014 to +.179). We looked at this after the score. The verdict of the test stands, but the answer is less clear than it
first read. [Details](#trying-to-break-the-result).

**This question was asked first in [T-180](https://github.com/DenisSergeevitch/whales2human/pull/180) by @vezmenov.** That test read
clicking periods from a published chart of three Gulf of Mexico whales on one date in 2002,
and none of its 3 cues was followed by an ending. We found it only after scoring,
because our plan could not search PR descriptions below #463. Ours is a larger test of nearly the
same idea on other dates, and it reaches the same answer. The exact rules differ.

**[T-1229](../current/companion-stop.md) by @gulldan was merged while this was being prepared.** It used the same click
table and asks nearly the same thing. It scored how many minutes remain, from the companion's last click at depth.
Four of our ten counted dates are also among its seven deciding dates (2015 days 078 and 091, 2018 day 140,
2021 day 215), so on those the two studies are not independent. The other six are 2003 day 253, 2005 day 199, 2015 day 090,
2017 days 182 and 186 and 2019 day 241. Both studies find a strong effect unlikely.

## Why it can look like an answer

When the two bouts had begun within ten minutes of each other, the second whale
followed the first into silence in **24 of 31** cases, 77%. When they had begun
further apart it did so in 18 of 79, 23%. That contrast looks like coordination.
It is what two clocks started together would do. Matched on the time the second
whale had already been clicking, the expected counts are **25.19** and **15.23**.

| Test | Ended | Expected | Mean excess, equal dates | *p* | Needed |
| --- | ---: | ---: | ---: | ---: | --- |
| All cues, 10 dates | 42/110 | 40.42 | +.038 | .143 | ≥ +.10 and ≤ .025 |
| Without 1 July 2017, the largest date | 34/85 | 31.36 | +.047 | .113 | ≤ .05 |
| Bouts begun ≥ 10 min apart, 9 dates | 18/79 | 15.23 | +.033 | .172 | above 0 and ≤ .05 |

*p* is a one-sided sign flip of whole dates. Counts in the third row cover all ten dates,
the mean only those with three such cues. Forecasting each date from the others, B's elapsed time, depth and
depth change gave a Brier error of **.08949**. Adding the cue gave **.09041**, better on
5 of 10 dates. Every condition failed.

| Date (tag day) | Cues | Ended | Expected | Excess |
| --- | ---: | ---: | ---: | ---: |
| 2003, day 253 | 14 | 5 | 4.42 | +.042 |
| 2005, day 199 | 4 | 0 | .34 | −.086 |
| 2015, day 078 | 19 | 9 | 8.49 | +.027 |
| 2015, day 090 | 3 | 3 | 2.40 | +.200 |
| 2015, day 091 | 8 | 5 | 4.80 | +.025 |
| 2017, day 182 | 25 | 8 | 9.06 | −.042 |
| 2017, day 186 | 15 | 6 | 6.22 | −.015 |
| 2018, day 140 | 5 | 2 | 1.00 | +.200 |
| 2019, day 241 | 10 | 3 | 2.70 | +.030 |
| 2021, day 215 | 7 | 1 | 1.00 | .000 |

Days 119 (2014) and 259 (2019) had two cues each and day 061 (2015) none, so they do not count.

**Cases both ways.** On day 186 (tag b to a, 48,619 s) the listener stopped 11.5
minutes into a bout, which it did in none of 13 others at that age. On day 182 (a to b,
8,665 s) it kept clicking past a point where all 14 other bouts had ended within
ten minutes. `--details` lists every case.

## Trying to break the result

- **Second count.** A [separate program](../../experiments/partner_silence_check.py)
  written from the plan got 40/108 vs 38.75, +.036, *p* = .154, and forecast errors of
  .08978 and .09082. It dropped four more cues, two of them on days that do not count.
  Its search took feeding buzzes, with gaps under
  .08 s, for clicks heard on both tags. All 110 cues it scored have the same
  outcomes and matches in both programs. We kept the frozen version.
- **Slid cues.** Sliding A's cues round the shared record reached the real
  score in 14.9% of 161 shifts.
- **No shared-click screen.** 66/153 vs 61.11, +.063 on 11 dates, *p* = .0625. It still fails.
- **Sonar.** Some whales off Norway met experimental sonar, which could silence
  both. Without 182, 186 and 241 the second program gives 23/58 vs 20.78, +.055, *p* = .141.
  *Corrected 24 December 2026:* that list was too short. Whales tagged on day 199 of 2005 were exposed too
  ([list](../../experiments/sonar-recheck/exposed.txt), from [#1953](https://github.com/DenisSergeevitch/whales2human/pull/1953) by
  @boris-timofeenko, after a review by @siriusfreak). Without every date with an exposed whale the frozen count is
  **25/56 vs 22.10, +.082 on six dates (95% −.014 to +.179), *p* = .031**. This is now the most favourable version on this page.
  It is no support: the plan gave this check no vote, we chose the longer list after the score, and it is one of several versions. It also
  misses both limits (+.10 and .025). Five of the six dates are above zero and one is at zero. Four of the six dates are among T-1229's.
  ([Program](../../experiments/partner_silence_exposed.py))
- **Whales far apart.** *Added 24 December 2026.* [T-401](norway-pair-separation.md) by @antonakulov puts the pairs of days 182 and 186 about
  5 to 23 and 40 to 54 km apart before the sonar and 51 to 65 km during it, from modelled tracks. Without these two dates: 28/70 vs 25.14, +.055, *p* = .102.
- **Leaving out any date.** The mean stays between +.020 and +.052.

## T-1229's lead on other dates

T-1229 found that a listener stopped almost 6 minutes sooner when the two dives had begun 3 to 15 minutes apart, and asked
for that split on new dates. We applied its borders to our cues **after** our own score, so this checks
its lead but is not a frozen test. All 114 scored cues are included.

| Bouts begun | Dates T-1229 did not score | Dates it scored |
| --- | ---: | ---: |
| under 3 min apart | 5/5 vs 5.00 | 6/6 vs 5.47 |
| **3 to 15 min apart** | **13/24 vs 14.41** | 10/14 vs 8.17 |
| 15 min apart or more | 9/44 vs 6.73 | 2/21 vs 1.65 |

**The lead does not show in the count on the other dates.** The two Norwegian days of 2017 lean against it (7/17 vs 10.39)
and the four other dates lean for it (6/7 vs 4.02). With dates weighted equally the excess is +.122
(*p* = .188). This does not refute the lead. Our cue comes three minutes after the last click and our outcome stops at
ten minutes. T-1229 also notes that whales on the Norwegian pairs of 2019 click almost to the surface.
[T-1328](../current/silence-or-schedule.md) scored the lead on day 241 with its own rules: 3 vs 4.04. It also found that some dives in this table begin with
clicks that both tags list, so a start may belong to the other whale. Our screen covers only the thirteen minutes before a cue, not the starts.

## What this rules out, and what it does not

The first condition would have passed in 90% of trials if a further 30% of listeners that
would have gone on had stopped instead, but in only 63% at 20% and 15% at 10%. A 95% *t*
interval over dates, added afterwards, runs from −.029 to +.105 (second program: −.031 to +.103). **A small effect remains possible.**

- Of 453 directed cues we scored 114, four of them on dates that do not count. The
  second program's reasons for the rest: in 155 a record could not cover the
  moment, in 116 the listener was already quiet, in 49 the two lists seemed to share
  clicks (four of these we did score), in 15 there were too few matches and in 8 the
  listener's bout was too young. A whale whose last click was more than 60 seconds before the cue
  fails the recency rule. [Four earlier endings](#which-endings-were-still-ahead)
  inside that minute passed.
- For most pairs we do not know the distance between the whales, and for none whether B could hear A.
- All recordings have been used before. The 2003 clock rests on few shared
  runs that agree with each other to .4 s. The 2005 clock is a published one.

**Next test.** Predict the ending at A's last click, not three minutes later, for
pairs whose bouts began apart, on new synchronized tags with measured distance.
[Marques and colleagues](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and
the field teams supplied the click records.

## Which endings were still ahead?

26 December 2026 · [#3154](https://github.com/DenisSergeevitch/whales2human/pull/3154) · @ivan-magda with OpenAI Codex · [Plan before scoring](https://github.com/ivan-magda/whales2human/blob/9299aa0658dde771462a3a17d1a4caa1374443d9/experiments/matched-silence-screen/plan.md) · [Replay](../../experiments/README.md#partner-silence) · [Every case](../../experiments/matched-silence-screen/output.txt)

**Only 38 of the 42 final clicks were still ahead** when A's three-minute gap became known. The matched expectation for future endings was 39.51. Giving each of the ten dates equal weight puts the excess at +2.41 percentage points. The sign differs because the pooled count gives dates with many cases more weight.

We kept all 110 cues and scored a past ending as no future ending. [Excluding already-ended bouts at both cues and controls](https://github.com/DenisSergeevitch/whales2human/pull/3154#issuecomment-8081321417) also gives a positive excess (+3.71 points, 38/106 vs 37.12), but that exclusion requires knowing at decision time which clicks will prove final. Neither comparison establishes a response.

The scorer accepts B's latest click up to a minute ago. When that proves to be the final click of its bout, the scorer counts a hit even though the last click preceded the decision. The gap that confirms the end is still unfolding. On day 186 the example highlighted above had zero endings in 13 controls. B’s final click was already **53.0 seconds past**. A reaction to a shorter pause remains possible.

| Deployment, direction and case number within date | Seconds from B's last click to decision | Original matched endings |
| --- | ---: | ---: |
| 03_253 b to c, 11 | 27.48 | 3/3 |
| 15_078 c to d, 10 | 15.60 | 3/3 |
| 17_182 b to a, 19 | 53.09 | 10/10 |
| 17_186 b to a, 11 | 53.02 | 0/13 |

As [@crimeacs pointed out](https://github.com/DenisSergeevitch/whales2human/pull/3154#issuecomment-8081082185), every matched bout also ended by the original deadline in three of these four cases. Only day 186 contributed a positive difference among the four under that scoring rule.

The order survives shifting A's clock one second either way on those cases. That is a sensitivity check only. The true uncertainty in the clocks and travel time is unknown. [T-1799](known-stop.md) asked a related question with an eight-minute gap and a different deadline.

### Does uneven screening explain the excess?

We suspected that a train heard on both tags might prolong B's apparent clicking at comparison times. [The original code](../../experiments/partner_silence.py) rejects shared trains at real cues only. We applied its identical check to B's other bouts at the same elapsed time, keeping at least two controls per cue and three cues per date. The prediction was that this would remove at least half the excess on the same cases. **It failed.** The excess rose by 0.09 percentage points. Randomly removing the same number per case would leave it unchanged in expectation.

| Ten reused dates, original definition | Endings | Expected | Equal-date excess | One-sided date sign flip |
| --- | ---: | ---: | ---: | ---: |
| Full replay | 42/110 | 40.42 | +3.81 points | .143 |
| Keep only cases with enough screened controls, still use all their controls | 40/104 | 36.92 | +5.42 points | .082 |
| Same cases, remove shared controls | 40/104 | 36.78 | +5.51 points | .080 |

Dropping six cases explains most of the apparent increase. Dropping any one date in turn puts the screen's change between −0.11 and +0.31 points, including +0.16 without the largest date (17_182). It reduced the excess on 19_241 and increased it on 03_253. On the six dates without listed sonar exposure the fixed-case contrast moved from +10.90 to +11.45 points (23/50 vs 18.15 screened, *p* = .031). This selected comparison remains exploratory.

The [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) replay used all 30 tags on the same 13 deployment dates. Of 453 directed opportunities, 155 lacked record span, 116 lacked a recent B click, eight had young bouts, 45 failed the shared screen and 15 lacked matches. Four more fell below the date minimum. Among the resulting 110 cases, 198 of 913 control uses failed the added screen, leaving 709 controls after the six cases dropped. Controls can recur. Only one of those 198 flags needed a click after the decision. Requiring both fifth clicks by the decision gave +5.55 points on 104 cases.

### Could the gap improve a forecast?

B's elapsed clicking time, depth and recent depth change formed the baseline. We trained on other dates and measured squared probability error at real cues, averaging dates equally. Lower is better. We split past and future endings as planned. **Refitting for future endings alone was [added after scoring](../../experiments/matched-silence-screen/plan.md#follow-up-after-the-primary-score-26-december-2026).** We kept all opportunities and changed the target at both cues and controls.

| Target and controls | Hits vs expected | B alone | With A's gap | Dates improved |
| --- | ---: | ---: | ---: | ---: |
| Original, original | 42/110 vs 40.42 | .08949 | .09041 | 5/10 |
| Original, screened | 40/104 vs 36.78 | .08403 | .08460 | 7/10 |
| Future only, original | 38/110 vs 39.51 | .10129 | .10253 | 4/10 |
| Future only, screened | 36/104 vs 35.67 | .09748 | .09812 | 5/10 |

The future-only forecast with original controls lost on average whichever single test date we omitted. With screening, omitting 05_199 from the average reversed that loss to a .00104 gain. Four cases on that date matter. The screen alone cannot establish that the records came from distinct whales. A shared schedule, missed clicks, or one sound reaching both tags could still shape both records.

Codex reused @solucas1's scorer and independently checked the shared-train decisions and last clicks by scanning the time lists at all 114 cues and 928 control uses before the date filter. All agreed. This checks the calculation on the same marks. A decisive test needs new synchronized recordings with independent caller assignments, continuous coverage, distance and movement histories. Issue the prediction before B's final click and compare against B's prior activity during similar dives.
