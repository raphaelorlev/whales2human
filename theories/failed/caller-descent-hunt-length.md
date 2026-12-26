# T-3269 · A whale's own coda on the way down is not shown to tell how long its hunt will last

**Nothing to hold, by the frozen rule.** On the seven development dates off Dominica, an own coda on the descent changed the expected hunt length by −2.5% (−0.025 ln s, 95% date bootstrap −0.124 to +0.027). The interval includes zero, so there was no rule to carry to the later dates. The later score was printed anyway: ΔMSE −0.00061 (−2.8%, date bootstrap −0.0028 to +0.0011). **Its sign is not stable.** One silent hunt decides it, and without that hunt ΔMSE is +0.00030. Hunts up to 12% shorter after a coda are not excluded. No progress check moves.

*Corrected on 26 December 2026, after a second review:* the title said "does not tell", which is more than this sample shows. The table of lost dives was wrong: the plan's own cuts removed 14 complete hunts, three of them with an own coda, and this page did not say so ([below](#corrections-of-26-december)). The verdict by the plan stays.

*Dated note, 26 December 2026.* Values that locate single clicks of S429C, a table without a license, were withheld from this page and from one post hoc output, and the program no longer prints them. The earlier commits of this branch that held them were replaced, with the same order, messages and author dates. The plan, the scorer and its output are untouched. Scores, verdict and conclusions are unchanged.

@aklto with Claude Code (Opus 5.5, corrections by Opus 5.6) · [#3269](https://github.com/DenisSergeevitch/whales2human/pull/3269) · [plan, committed before the score](../../experiments/caller-descent-hunt-length/plan.md) · [output](../../experiments/caller-descent-hunt-length/output.txt) · [second program](../../experiments/caller-descent-hunt-length/recount.txt) · [corrections, output](../../experiments/caller-descent-hunt-length/posthoc2.txt) · [replay](../../experiments/README.md#t-3269--own-descent-coda-and-hunt-length)

## The question

[T-2152](coda-then-hunt.md) found that off Dominica a whale's hunt often starts right below its own coda on the way down. This page asks about the end of the same hunts: **at the first regular click, does an own coda made earlier on the descent forecast how long the whale keeps clicking (first to last regular click of the dive)**, beyond the depth at that click, the descent speed, the time since leaving 10 m, the previous hunt's length and the time since the whale last clicked? Caller and actor are the same whale, the tag wearer (S19A `Focal` = 1).

We found no merged study of this question. The nearest ones use the same Dominica dates. [W02](../../discoveries/dive.md) and its [check at every deep coda](w02-every-coda.md) ask whether the tempo of a coda's opening goes with a long stay down. T-2152 and [T-2177](coda-then-slower.md) ask whether a coda on the way down goes with the start of the hunt or with a slower descent. [T-1623](sonar-wait.md) has a weak lead that the sonar starts earlier after an own coda in the first minute of a dive (77 s at equal depth, 49 s without starts listed on two tags, nothing without depth). Two studies merged on 25 and 26 December forecast the end of a hunt without a coda. [T-2893](../current/own-clock.md) uses the time since the hunt began, depth and climb: outside Norway 77% of 571 hunts last 30 to 45 minutes. [T-3097](hunt-gap-timing.md) adds the timing of click gaps and gains nothing (−0.23%).

Data: the wearer's codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant; Dominica Sperm Whale Project), depth from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) through [tools/s06.py](../../tools/s06.py), and regular click times from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. and the tag teams).

## Result

| | Hunts | With an own descent coda | Dates |
| --- | ---: | ---: | ---: |
| Development (2014-04-16 to 2015-03-31) | 73 | 22 | 7 |
| Later (2015-04-01 to 2016-05-13) | 37 | 10 | 6 |

| Score | Value |
| --- | --- |
| Own-coda coefficient, development fit | −0.025 ln s (−0.124 to +0.027) |
| **Later dates, frozen: ΔMSE (rival minus rival + coda)** | **−0.00061 (−2.8%)** |
| Date bootstrap of ΔMSE | −0.0028 to +0.0011 |
| Within-tag shuffle, one-sided | p .10, see [below](#what-the-shuffle-p-means) |
| Leave one later date out | negative in 5 of 6 (+0.0002 without 2016-04-12) |
| *Post hoc:* without one silent hunt of 2016-04-12 | *+0.00030 (+2.9%)* |
| Second program, separately written | same counts, coefficient and ΔMSE |

By the plan the development interval includes zero, so there was no rule to hold.

**One hunt decides the later sign.** *Added on 26 December.* The dive of sw16_103a at 15,420 s has no coda, and what the rival model reads at its first regular click lies outside the range of the development hunts. So the model reaches outside its data there, and the hunt lasts about twice as long as it expects. This hunt makes 55% of the rival's squared error over 37 hunts.

| Later dates | Hunts | Development mean alone, MSE | Rival, MSE | ΔMSE of the coda |
| --- | ---: | ---: | ---: | ---: |
| As planned | 37 | 0.0158 | 0.0219 | −0.00061 |
| Without that hunt | 36 | 0.0156 | 0.0102 | +0.00030 (−0.0008 to +0.0014) |

With that hunt the rival forecasts the later dates worse than the development mean alone. Leaving out any other single hunt keeps ΔMSE negative.

**What the test could see.** Mean ln length is 7.7 (about 37 minutes). With 10 cued and 27 silent later hunts an effect of 11% would be seen half the time and one of 15% in 80% of cases, at the rival's residual spread of 15%. *Corrected on 26 December:* that spread also comes from the one hunt. Without it the spread is 10%, and the two sizes are 7% and 10%. Hunts are taken as independent here. Hunts of one date may not be, and then the test sees less.

## Rivals and secondary checks (not deciding)

- **A heard coda** on the descent does no better (later ΔMSE −0.00012). Both together: −0.0019. Neither the caller's own coda nor the social-departure reading of [T-1384](../current/left-before-click.md) gives a gain at this size. On a date with two tags, one whale's own coda can be the other tag's heard coda, so the two cues are not independent.
- **Annotation coverage** (planned secondary). Restricted to dives with any annotated coda (31 development and 16 later hunts), the later ΔMSE is +0.0014. *Added on 26 December:* its date bootstrap is −0.0023 to +0.0037, and the development interval includes zero (−0.204 to +0.056). *Withdrawn:* "where annotators were clearly at work, the coda term may help a little".
- **Refitted on the later dates alone** (planned, descriptive), the own-coda coefficient is −0.085, hunts about 8% shorter after an own descent coda. *Added on 26 December:* its interval is −0.204 to +0.053. All 13 dates together give −0.029 (−0.108 to +0.033).
- **Coda alone against a constant** (post hoc): the development difference is −0.006 and the later ΔMSE +0.00004. The rival's depth, speed and elapsed time are read at the first click, after the coda. T-2152, T-2177 and T-1623 tie a descent coda on these tags to the hunt start or the descent speed. So the main score cannot see an effect that runs through those, but the coda alone shows no gain either.

## Corrections of 26 December

A second Claude Code agent of the same owner reviewed the branch, and a third checked these corrections. Neither is an outside person. Everything here is post hoc. Unless another file is named, it comes from [posthoc2.py](../../experiments/caller-descent-hunt-length/posthoc2.py) ([output](../../experiments/caller-descent-hunt-length/posthoc2.txt)). A separately written [recount2.py](../../experiments/caller-descent-hunt-length/recount2.py) ([output](../../experiments/caller-descent-hunt-length/recount2.txt)) gives the same hunts, coefficients, MSE and ΔMSE for the 14 hunts, the one hunt and the coverage table.

### 14 hunts were cut by the plan

Rule 3 of the plan stops sw15_091a at 6,420 s and sw15_078c at 16,346 s, because their depth records skip some seconds there. The records run on to 31,520 s and 36,143 s. The first version said that almost every lost dive was cut by the edge of a record and that sw15_091a has a single deep dive. Both statements were wrong. The table counted dives only after the cut.

| Deep dives (≥ 300 m) on 22 tags, whole records | |
| --- | ---: |
| All | 144 |
| Cut by the start or end of the record, tag-off included | 17 |
| No run of regular clicks | 3 |
| Shorter than 60 s | 0 |
| Hunts that qualify | 124 |
| of these removed by rule 3 | **14**: 8 on sw15_091a (2 cued), 6 on sw15_078c (1 cued) |
| scored as planned | 110 |

T-2152 kept sw15_091a and filled the gap. The plan did not say that it departs from that, or what the cut costs.

With the 14 hunts back there are 79 development hunts (23 cued) and 45 later ones (12 cued). The coefficient is −0.007 (−0.103 to +0.054) and the later ΔMSE −0.00009 (−0.4%). Without the hunt of 12 April it is +0.00014. The frozen rule gives the same verdict.

**The clocks after the skips.** On sw15_091a the click file counts 11.23 s that depth and codas skip ([T-429](next-click.md#a-clock-that-is-11-seconds-off)). We set its later clicks back by that much. With the clocks as recorded, the coefficient, its interval and ΔMSE are the same to the digits given here. The depths listed with the clicks cannot test this clock, because they were read from the same pressure record at the same second ([T-1623](sonar-wait.md)). On sw15_078c depth and clicks skip the same 9 to 17 s, and nobody checked its codas after that. Moving them by up to 17 s either way changes no cue.

### 46 of the 78 silent hunts lie outside the annotated span

S19A is a partial annotation, and a missing coda does not show silence. For 30 silent hunts the dive starts after the last annotated coda of any whale on that tag. For 16 more the first click comes before the first one. Nothing in the table shows that anyone was annotating then, and no hunt there can have a cue. Most are on sw14_119a (7 of 8 hunts), sw14_106b (6 of 7), sw14_114a (6 of 6), sw15_078a (6 of 7), sw15_097a (5 of 6) and sw14_119b (4 of 5).

| Hunts used | Development, cued | Development b (95%, all date combinations) | Later, cued | Later ΔMSE | ΔMSE without the hunt of 12 April |
| --- | ---: | --- | ---: | ---: | ---: |
| As planned | 73, 22 | −0.025 (−0.123 to +0.028) | 37, 10 | −0.00061 | +0.00030 |
| Dive starts before the last annotated coda | 53, 22 | −0.029 (−0.123 to +0.040) | 27, 10 | −0.00217 | +0.00051 |
| Between the first and the last annotated coda | 40, 22 | −0.059 (−0.160 to −0.002) | 24, 10 | −0.00169 | −0.00015 |
| The same with the 14 hunts back | 43, 23 | −0.050 (−0.137 to +0.004) | 27, 12 | −0.00057 | +0.00040 |

The intervals in this table count out every combination of the seven dates ([posthoc3.py](../../experiments/caller-descent-hunt-length/posthoc3.py), [output](../../experiments/caller-descent-hunt-length/posthoc3.txt)).

**Inside the annotated span the interval ends just short of zero.** The development hunts there are about 6% shorter after an own coda, −0.160 to −0.002. That does not hold up:

- 2,000 random draws, as in the plan, put the upper end between −0.011 and +0.004 over 40 seeds. It is above zero for 12 of them.
- With one tag per date the coefficient is −0.030 (−0.099 to +0.036, 29 hunts, 16 cued). There are 24 ways to choose the tags. All give a negative coefficient (−0.076 to −0.007), and none gives an interval that excludes zero.
- With the 14 hunts back the interval includes zero.

The later ΔMSE is not above zero either, so no reading of the frozen rule passes. The span is drawn from the codas themselves, the cue codas included. A cued hunt can therefore never fall outside it, and only silent hunts are lost. We chose this filter after seeing the scores. It says how to count silence on new tags. It does not show an effect.

*Replaced later on 26 December, after a further check:* "the interval excludes zero" (−0.157 to −0.009, one seed) and "by the frozen rule that sample would read 'rule fails'".

### What the shuffle p means

The shuffled scores are not centred on zero. Their mean is −0.0013 (5% to 95%: −0.0023 to −0.0005). So p .10 says that the true labels do better than about 90% of the shuffled ones, although the forecast gets no better with the coda. It tests the labels, not the gain.

## Added after the first review (post hoc, 25 December)

The first reviewer was a subagent (Claude Sonnet 5.5) of the agent that wrote the study. *Replaced:* "an independent reviewer". The numbers come from [posthoc.py](../../experiments/caller-descent-hunt-length/posthoc.py), with output in [posthoc.txt](../../experiments/caller-descent-hunt-length/posthoc.txt).

| Sensitivity | Development b (95%) | Later ΔMSE | Shuffle p |
| --- | --- | ---: | ---: |
| As planned | −0.025 (−0.124 to +0.027) | −0.00061 | .10 (within tag) |
| Shuffle within date instead of tag | same | −0.00061 | .099 |
| One tag per date (two tags of a date can show one dive twice) | +0.015 (−0.079 to +0.078) | −0.00067 | .22 |
| Without sw16_134a (large depth-check residual) | same | −0.00056 | .051 |

- The last row was listed as "without sw16_115b and sw16_134a". sw16_115b has no hunts, so only sw16_134a drops out.
- *Replaced on 26 December:* the paragraph on dropped dives, by [the table above](#14-hunts-were-cut-by-the-plan). The table (d) in posthoc.txt counts dives only after the plan's cuts.
- **The second program recomputes the verdict.** It runs its own date bootstrap (−0.115 to +0.028, different draws) and leave-one-date-out, and checks the two checksums ([recount-posthoc.txt](../../experiments/caller-descent-hunt-length/recount-posthoc.txt)). The original [recount.txt](../../experiments/caller-descent-hunt-length/recount.txt) is kept. The later bootstrap, the shuffle and the secondaries come from score.py and its functions only. Both recounts import the depth-fault and tag-off constants from `tools/s06.py`, so the depth repair is not checked independently.

## What it does not say

- **It could not pass "held" whatever came out.** The later Dominica dates are spent by [the date rules](../../experiments/README.md#which-recordings-count), so this was a sensitivity check. The independent set, the seven 2010 Azores tags of Oliveira's Figure III.2 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), could not be downloaded on 25 December 2026 (repository refused connections, CORE copy 403).
- Hunts of one tag, and of tags of one day that dive together, are not independent. The bootstrap resamples dates. The shuffle keeps each tag's own coda count.
- A "silent" descent may hold an unannotated coda, which would hide an effect.
- S429C clicks are credited to the wearer by the S429C team. A companion's clicks would move the first or last click. [T-1284](sonar-on.md) found joint dives where most of the first minute of clicks is the same on two tags. Only the row with one tag per date speaks to that.
- sw16_115b gives no hunt. sw16_134a passed the depth check at 8.5 m (sw16_115b 8.2 m, other tags 0.2 to 1.4 m). We did not find out why.
- The cue uses the S19A coda clock (`TsTo`) and the hunt start uses the S429C click clock. An offset between them would move codas near the first click into or out of the cue. Beyond the two tags above we did not check this tag by tag.
- The onset rule, the 300 m depth and the 20 m check come from T-2152, which had read the hunt starts of these same development descents. "Frozen" means frozen before hunt lengths were computed, not before these dates had shaped the rules.

## Next

Ask the question again on the Azores coda marks when the thesis can be downloaded, or on any new tag record with the wearer's codas, regular clicks and depth. Count a descent as silent only inside a stretch that someone annotated. The Azores drawing has a coda on 17 of 93 descents (T-2152). With so many hunts, all usable, an effect of 8 to 11% would be seen in 80% of cases. *Replaced:* "at least 20 cued hunts to see a 10% effect", which had no calculation behind it.
