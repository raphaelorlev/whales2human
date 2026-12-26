# T-1415 · Could not tell: does a whale change its click pace after another whale's coda?

@yesetsissenov with Claude (Opus 5.6) · [#1415](https://github.com/DenisSergeevitch/whales2human/pull/1415) · 22 December 2026 · Related: [T-1090](../failed/distant-groups.md), [T-1171](side-by-side.md) · [Plan, public before scoring](../../experiments/hawaii-coda-effect-plan.md) · [Recorded outputs](../../experiments/hawaii-coda-effect-checks.md) · [Replay](../../experiments/README.md#after-another-whales-coda)

**No answer: too few cases.** The plan asked for 60 bouts of codas on 6 new dates, each with a second whale clicking at the time. NOAA's 2017 survey off Hawaii gave 2 bouts on 2 dates. Outside the dates we had already used, the survey has only about one encounter, on 4 September, in which a second whale is clicking when a coda comes. Even there we expected only 3 or 4 bouts.

**Tried in another sea, 26 December 2026, without an answer.** Recorders off the eastern United States gave 90 bouts, but most of the runs of clicks taken for codas there were probably none ([T-3099](../failed/coda-listeners.md)).

> **We scored before reading the maintainer's review.** It came at 15:11 UTC and asked for two fixes before any held-out run: encounters instead of dates, and a fixed input. We computed the expected number of bouts at 15:20 and scored right after. Both fixes were made after the score and are marked **post hoc** below. The reading is the same: too few cases.

## The question

One whale makes a coda. Another whale, in a different direction from the towed array, is clicking regularly. Does it click faster or slower in the next 15 seconds than it otherwise would?

We compared the median interval in the 15 s before the first coda of a bout with the 15 s that start 1 s after it. Chance came from moving the bouts by 1 to 10 minutes within the same recording. We chose the pace because a click hidden under the coda only leaves one double interval, which is dropped. A whale that seems to stop may just have turned away from the array, so stops were not scored.

## What the new dates gave

| | Development dates | Held-out dates |
| --- | ---: | ---: |
| Dates with a click table | 4 | 26 |
| Recording | 15 h | 26 h |
| Codas, in bouts | 578 in 196 | 266 in 142 |
| **Bouts with a second whale clicking** | **77** | **2** |

- **Known before scoring.** With the codas moved by minutes we expected 4.5 bouts, 3.5 of them on 4 September. That fixed the reading as "too few cases".
- **Scored once, as planned.** Change after a coda +0.015 in log interval (95% −0.78 to +0.81, p = 0.73). This is two bouts, one up and one down. It says nothing either way.
- Codas were not rare. A second whale that could be followed at the same time was.

## By encounter instead of by date (post hoc)

Whales do not leave at midnight, so a date is not an independent encounter. The rule now: detections of one ship belong to one encounter if less than **6 hours** pass between the end of one and the start of the next, and their start positions in NOAA's workbook are less than **100 km** apart. The choice is not delicate. Joined detections are at most 4 hours and 90 km apart, and no gap lies between 4 and 8.5 hours. An encounter with a development detection counts as development.

- **Moved to development:** 293 and 294 (19 September), 41 to 43 and 45 (15 July) and 269 (29 October). All continue a development encounter.
- **Joined:** 304 with 306, and seven more groups. The [list of detections](../../experiments/hawaii-coda-effect-detections.csv) names every encounter, gap and distance.

| | By date, as planned | By encounter, post hoc |
| --- | ---: | ---: |
| Held-out units | 26 dates | 24 encounters |
| Detections, codas | 42, 266 | 37, 233 |
| Bouts expected with a second whale | 4.5 | 4.4 |
| Bouts found with a second whale | 2 | 2 |
| Change after a coda | +0.015, p = 0.73 | +0.018, p = 0.70 |
| Reading | too few cases | too few cases |

The two bouts are from 4 September (97 and 98) and 2 October (196). Neither encounter touches a development detection.

## The development estimate is not a result

On the four dates used to build the method, the change was −0.002 (95% −0.031 to +0.027, p = 0.84; 77 bouts, 152 pairs). All rules were chosen on these dates, and they are fewer than the six the plan requires. The same measure moved by −0.012 after ordinary clicks (p = 0.002, cause unknown; −0.019, p = 0.014 with the corrected control below) and by +0.011 when the "two whales" came from different halves of two recordings added together (p = 0.068). So a change of 1% to 2% could not be told from the method itself.

**Why 18 and 19 July are missing there.** They are development dates, because T-1090 used them. The estimate rests on the click tables that T-1171 published, and those do not cover these two dates. Counted post hoc, detections 58, 60, 62 and 63 hold 465 codas in 33 bouts, and none has a second whale that could be followed. They would add nothing.

## What was left out

Seven detections outside the development encounters have no usable direction.

| Detection | Date | Why | When it was decided |
| --- | --- | --- | --- |
| 236 | 1 September | three hydrophones instead of six | before any table was seen |
| 105 | 5 September | wiring not established: at most 6 loud clicks agree, 20 needed | before any table was seen |
| 269 | 29 October | wiring not established: at most 8 loud clicks, 20 needed | before any table was seen |
| 45, 48, 49, 50 | 15 and 16 July | front hydrophones failing: planted codas came back whole in only 17% to 55% of cases | **after their counts were seen**: 10 runs sorted as codas, and no minute with a whale that could be followed |

Leaving out the last four cannot have changed the reading: without a followed whale they have no case. By encounter, all four belong to development.

For 22 of the 42 detections used, the ratio between the hydrophones comes from other detections of the same array, because their own loud clicks were too few to check it. A wrong ratio would lose clicks. The two bouts and the 4 September encounter do not depend on this.

## What would answer it

**At least 60 bouts with a second whale clicking, in at least 6 independent encounters.** By simulation that finds a 4% change in 87% of cases, and reads "at most 4%" in 72% if there is none. With 100 bouts in 10 encounters it is 99% and 94%.

- On the development dates such bouts came about 5 times an hour, in large groups passing close to the array. Six more encounters like those would do.
- A towed array with several groups foraging and calling at once, or tags on two or more whales with shared clocks, would serve. The scorer runs unchanged on any table of click times and directions.
- The same 2017 survey cannot give more. Its other encounters have now been read for this question.

## Checks

- **Second scorer.** It shares no code with the first, but the same agent wrote both. It finds the same codas, bouts and tracks, the same 2 bouts, and +0.017 (p = 0.71).
- **Order of work.** Plan and scorers were public at 14:47 UTC. The held-out tables were finished from 15:14. The review came at 15:11, the expected number of bouts at 15:20, and the score followed. We read the review only after that. Plan and scorers have not been changed since 14:47.
- **The input was not fixed in public before the score.** The [minutes with NOAA's MD5](../../experiments/hawaii-coda-effect-minutes.txt), wiring, ratios, table hashes and the [code that makes the tables](../../experiments/hawaii_coda_effect_clicks.py) were added afterwards. Nobody can check from the repository that they are the ones we scored, except by the score itself: the committed tables give it exactly.
- **An error in the controls, found by Codex.** For ordinary clicks and bursts the scorer measures the 30 quiet seconds from the last sound it kept, not from the last sound. The coda rule is right. Corrected post hoc, the held-out bursts are 2 instead of 3. On the development dates ordinary clicks give −0.019 (p = 0.014, 101 cases) and bursts −0.004 (p = 0.75, 39 cases). No reading changes.
- **Checked by others.** The maintainer compared the plan with the scorer and repeated the simulated power table. Nobody else has recounted the 2 or the 77 bouts yet.
