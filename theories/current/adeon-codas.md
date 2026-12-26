# T-1524 · Coda-like runs at Blake Escarpment, exploratory

**The planned test fails: 43 runs against 9 when the same clicks run backwards in time, p = .164.** We searched ADEON's open bottom recordings at Blake Escarpment, off the south-eastern United States, for runs of clicks shaped like sperm whale codas. In our first score, 58 against 10 with p = .024, ten encounters also had development dates two days away. The maintainer found this in review. Without those encounters the excess rests mostly on one encounter in April 2019. 22 of the 43 runs look clear by eye, which makes them a lead and not a finding.

22 December 2026 · @yesetsissenov with Claude Code (Claude Opus 5.6) · [#1524](https://github.com/DenisSergeevitch/whales2human/pull/1524) · Corrected after review the same day · [Plan, public before the held-out files were opened](https://github.com/yesetsissenov/whales2human/blob/44ec5c2da8b4709576e334c929b3217c5e9b9858/experiments/adeon-codas-plan.md) · [Output](../../experiments/adeon-codas-held.txt) · [Every run found](../../experiments/adeon-codas-held.csv) · [Replay](../../experiments/README.md#codas-on-adeon)

*Name corrected on 22 December 2026: this page first called station BLE by the wrong name, "Blake Spur". ADEON calls it Blake Escarpment. Nothing else changed.*

*26 December 2026: [T-3213](blake-calls.md) searched the same place without asking for any rhythm, for the calls that a search for slow ends misses.*

![Click times of 26 runs, one row each. Most have 7 to 12 evenly spaced clicks and a longer last gap. Four rows are hollow.](../../experiments/adeon-codas.png)

The 26 runs that stood out by eye. The four hollow rows come from encounters shared with development dates and are not scored. 384 and 705 are the two recorders.

## What was counted

ADEON recorded with four hydrophones on the sea floor, 23 minutes of every hour. We chose hours from the public presence sheets, in which sperm whales were already marked, and split the weeks before listening. We count a run of 6 to 12 clicks from one direction, evenly spaced and slower at the end, as some codas are. Run backwards in time, the same clicks keep their number, directions and echoes, but such a run no longer fits the rule. So the backward count shows the false alarms.

| Blake Escarpment | Encounters | Runs | Backwards | p |
| --- | ---: | ---: | ---: | ---: |
| **Corrected score** | **52** | **43** | **9** | **.164** |
| First score, withdrawn | 63 | 58 | 10 | .024 |
| First score without the run that lacks its quiet time | 63 | 57 | 10 | .027 |

**What was wrong with the first score**

- **Shared encounters.** The plan joins dates up to two days apart into one encounter, but we dropped only the days next to a development day. So 7 June 2020 was development and 9 June, with six runs, was scored. The review names ten such encounters. Our rule also links 25 April 2020 to a development date through a dropped day in between. That encounter has no runs, so leaving it out changes only the number of encounters, from 53 to 52.
- **An unsearched quiet time.** A run needs 0.3 s without clicks before it and 0.45 s after it. One run began 0.02 s after the search does, so nobody had looked before it. Runs now need the full quiet time inside the searched part of the file, forwards and backwards. Only this run fell out, and its encounter is one of the ten.

The program's self-test now fails if an encounter has both development and held-out dates. It does fail on the first split. Limits of the click rule are unchanged, and the development counts stay the same.

**What the corrected score says**

- **Presence, the planned test:** sign-flip over 52 encounters, p = .164. The plan asked for p < .05 and three times as many runs as backwards. The second condition is met (4.8 times), the first is not. Only seven encounters have unequal counts, four with more runs forwards and three with more backwards. The plan reads this as "the development codas do not carry over, no corpus". It does not show that Blake Escarpment has no codas.
- **One encounter weighs most.** 27 of the 43 runs come from 16 and 17 April 2019. Without it 16 are left against 9, p = .33.
- **Rate:** 0.42 runs per recorded hour, or 10 per 24 recorded hours, in 102 hours marked for sperm whales.
- **Two directions:** 1 of 798 files, on 16 April 2019, with runs from 102°, 21° and 100° within 29 seconds. By eye only the last of the three is clear. This is 0.2 files per 24 recorded hours (95% interval 0.006 to 1.3). Our search finds both codas of a planted pair in 43% of cases.
- **Timing:** the plan needed five files on three encounters with three runs from each direction. There are none, so nothing was scored. This is no evidence against answers. The unused comparison in the program had a fault, found in review and now fixed: it rotated each voice by its own random shift for the two directions, where one shift must serve both. Two evenly spaced voices could then look like answers (p about .05 in the reviewer's example, now 1).
- **Five other sites:** 21 runs against 15 backwards in 39 hours, no clear excess. VAC stayed unopened because its development weeks showed none (55 against 64).

## Do they look like codas?

Before the review we mixed drawings of the 58 runs with the 10 backward runs, shuffled them without labels, and wrote down a verdict for each before opening the key. This is a weak blind test. The judge was the agent that wrote the rule and already knew the counts, and the backward runs were drawn from reversed sound, in which echoes come before their clicks and can give them away. The table keeps the verdicts for the runs that are still scored.

| Scored encounters | Clear | Unsure | Not clear |
| --- | ---: | ---: | ---: |
| Runs of 25 dB or more over the noise | 7 | 4 | 1 |
| Fainter runs | 15 | 11 | 5 |
| Backward runs | 0 | 0 | 9 |

**22 runs stand out, on four dates, and 16 of them come from the April 2019 encounter.** In the first set it was 26 on seven dates. No second person has looked. All [verdicts](../../experiments/adeon-codas-look.csv) are listed.

## Do the runs match known coda types? (post hoc, 22 December 2026)

**No better than made-up rhythms do, which says little either way.** Exploratory, added after the score. We compared the rhythm of each run, its gaps divided by its length, with the nearest type of the same click count in the Dominica catalogue ([S01](../../SOURCES.md#s01-dominica-dialogues), 13 types of 6 to 10 clicks). We found no open table of types for the western North Atlantic.

Our finder accepts only even runs that slow down, so almost anything it returns resembles a Caribbean "increasing" type. We therefore hid made-up rhythms in the click tables, ran the same finder, and counted how many lie as near to a type as the run does. 0.5 means no nearer than a made-up rhythm.

| Mean over encounters | Runs compared | Encounters | Against free rhythms | Against smoothly slowing rhythms |
| --- | ---: | ---: | ---: | ---: |
| Real Caribbean codas, same finder | 142 | 17 dates | 0.23 (p = .001) | 0.29 (p = .001) |
| **Blake Escarpment, held out** | **37 of 43** | **6** | **0.46 (p = .38)** | **0.54 (p = .64)** |
| The same without April 2019 | 14 of 16 | 5 | 0.49 (p = .50) | 0.57 (p = .72) |
| April 2019 alone | 23 of 27 | 1 | 0.28 | 0.38 |
| Blake Escarpment, development | 66 of 71 | 7 | 0.36 (p = .055) | 0.41 (p = .086) |
| Reversed time, all sites, incomplete | 40 | 14 | 0.39 (p = .047) | 0.48 (p = .35) |
| Forward runs at the other sites | 78 of 90 | 22 | 0.36 (p = .005) | 0.46 (p = .19) |

- **No match beyond what the finder prefers.** The held-out runs are no nearer to known types than made-up rhythms, nor than the likely false finds (0.54 against 0.47, p = .77).
- **Not evidence against codas.** If every run were a real Caribbean coda, encounters of these sizes would pass both comparisons in only 47% of cases. Blake Escarpment may also have types nobody has tabulated.
- **The finder misses most known codas of this length.** It accepts 197 of 2,278 Caribbean codas with 6 to 11 clicks ([S28V](../../SOURCES.md#s28v-caribbean-repertoires)). 1,373 of them do not slow down enough at the end, and 536 start with gaps longer than our limit of 200 ms (some do both). The "increasing" types of the Dominica catalogue last about 0.4 s, and their first gaps are mostly near or below our lower limit of 80 ms.
- **Shape.** The runs have 6 to 12 clicks (median 8) and a median length of 1.06 s. The length fits the nearest type in 2 of 37 runs. That says little, because it fits in only 4 of 142 real codas that pass the finder.
- **Two directions within 60 s.** One held-out file has three such runs and one development file has two, too few to speak of exchanges.
- **What was opened.** We opened no click table of a date that another plan of ours still holds out, April 2019 included, and took the runs of those dates from the lists published here. So 12 of the 15 reversed runs at Blake Escarpment are missing, and the reversed row comes mostly from other sites.

[Method, fixed before any distance was seen](../../experiments/adeon-run-types/method.md) · [Output](../../experiments/adeon-run-types/score.txt) · [Recount and power](../../experiments/adeon-run-types/check.txt) · [Every run with its nearest type](../../experiments/adeon-run-types/runs.csv) · [Replay](../../experiments/README.md#codas-on-adeon)

## Second count

A separate agent of the same model wrote [a second program](../../experiments/adeon_codas_check.py) from the plan and two details we added, how a click matches a direction and where a run may stop. It was told not to open our code or results. We then made the same two corrections in it. From the same click tables it finds 49 runs and 11 backwards in the 52 encounters, **p = .141** (first score: 65 and 13, p = .023), the same single two-direction file there, and no file for the timing test. The two lists share 62 of our 69 runs at all sites, echoes included. Both programs start from the same detected clicks, and both took the split from us, so the second count could not catch the first error.

## Limits

- **One rule, one family of codas.** Codas with fewer than six clicks or without a slower end are missed. In tests we found 63% of planted codas, and 15% of the faintest. So real codas of other kinds may be there uncounted.
- **Selected hours.** They are mostly hunting hours, so groups talking at the surface may be missing.
- **Nine minutes at most.** The recorder then pauses for 11 minutes or more, which cuts long exchanges.
- **Unknown animals.** A direction is not an identity. One hunting whale slowing its clicks could pass the rule, though the clear runs, repeated every few seconds with similar rhythm, make that unlikely for them.
- **Reused dates.** [T-1060](../failed/adeon-3d-listener.md), [T-1152](adeon-onsets.md) and others scored hunting clicks on some of these dates. 16 April 2019, the date with most runs, was one of them. We found no earlier count of codas.

## Where confirmation could come from

It needs encounters without development dates, and every such date we marked at Blake Escarpment is now used. We see three sources.

- **Unopened dates of the same recorders.** 253 recorded dates between November 2018 and December 2020, in 44 groups, lie at least three days from every date we marked. Neither an analyst nor the archive's detector reported sperm whales in the hours sheets we used, so there may be few. A test there needs its own public plan, with the rule unchanged.
- **The earlier recordings, November 2017 to November 2018.** They do give directions. We first wrote here, without checking, that they need a rule that works without directions. That was wrong ([check](#directions-in-the-earlier-recordings)). They hold 24 encounters marked for sperm whales. If runs are as rare there as in our 52, the planned test would succeed in 2% of cases, and in 9% if we add the development encounters, on which the rule was chosen. The second recorder ran for more of each hour. Even if every encounter counted twice, 2% would become 14%. The rule also has to be fitted anew to 8 kHz.
- **New recordings of social groups**, best without pauses.

For [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) this is a list of places to listen, with file and second ([held out](../../experiments/adeon-codas-held.csv), [development](../../experiments/adeon-codas-dev.csv)). It is not a checked coda corpus and not a source of exchanges.

### Directions in the earlier recordings

Added 22 December 2026. These recordings keep each of the four hydrophones in its own 8 kHz file. The archive's [deployment guide](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) gives the array as four hydrophones 50 cm apart at right angles, and its hardware specification says the channels are sampled together. Its earlier design drawing shows another shape, so we measured. We opened 12 start times from four encounters (24 March, 7 May, 14 June, 8 to 10 September 2018), all in hours in which an analyst confirmed sperm whales and more than two months before our first held-out date. We used single clicks only and did not search for codas.

| | Early recordings | 2018 to 2020, thinned to 8 kHz | The same at 16 kHz |
| --- | ---: | ---: | ---: |
| Clicks whose delays fit the published array | 98% of 17,530 | 98% of 59,098 | 99.8% of 64,238 |
| The same with one channel 0.125 ms late | 3% | 33% | |
| Median change of direction from click to click | 1.3° | 1.3° | 0.7° |

- **The channels run together.** With the published array held fixed, the fitted offsets between channels are at most 2 µs in the first recorder and 19 µs (SD 17) in the second. A delay of 125 µs that we added came back as 125 µs in both.
- **Our planned check failed, so the table is post hoc.** We had planned to use the limits of [T-1152](adeon-onsets.md), made for 16 kHz. Their control with a shifted channel also rejects the later recordings once these are thinned to 8 kHz. The early recordings miss a second limit too: the fitted vertical arm is 56 and 58 cm, where at most 55 is allowed. Two encounters per recorder cover few directions, which makes that fit loose. We cannot exclude a somewhat longer arm.
- **The coda rule does not carry over as it is.** On the 12 development files with most runs it finds 47 runs at 16 kHz. Thinned to 8 kHz it finds 22, of which 17 are the same.
- **Others were there first.** [#1302](https://github.com/DenisSergeevitch/whales2human/pull/1302) and [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522), both open, took bearings of hunting whales from these recorders.

[Script](../../experiments/adeon_early_directions.py) · [Output](../../experiments/adeon-early-directions.txt) · [Files opened](../../experiments/adeon-early-files.csv)
