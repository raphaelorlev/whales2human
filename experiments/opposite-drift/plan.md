# Across the recorder, does A tell which way B drifts next?

26 December 2026 · @levdikpavel with OpenAI Codex · exploratory

[Shared course](../../discoveries/shared-course.md) and
[#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195)
compare simultaneous motion on some of these same Blake Escarpment
recordings. If a common course persists, an increasing bearing of A
should help predict a **decreasing** later bearing of B across the
recorder, even given B and the other tracks. A common rotation that
persists would favour the same sign. A shared current, search route,
tilting array or tracking error could mimic an apparent forecast.

[Switches](../../theories/failed/bearing-reversal.md) tested a jump
at zero projected speed. [T-1522](../../discoveries/group-keeps-course.md)
pooled velocity with older estimates. [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331)
predicts speed. Here we test the outlying track on the opposite side,
without estimating range, with two disjoint minutes on each side of
the cutoff. This can settle a fixed sign forecast on reused tables.
It cannot pass a [listener check](../../theories/current/listener-summary.md).

## Inputs and split

Use [these hashes](inputs.sha256) at a2aac97bdf342700b94b5f4587fc325d2dbad2a6.
@lemonleks's [T-2986](../../tools/whale-minutes.md) tables use
@abarsegov's tracking methods. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of
New Hampshire and JASCO Applied Sciences with ADEON and AEON,
NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90)
and [2025](https://doi.org/10.25921/3xxc-dy12).
Archive terms apply. Only derived summaries, no new audio.
All deployments in recorders.csv, day kind from days.csv, seconds
and fit from recordings, clicks and bearing from minutes.

I have seen the above studies, [T-1782](../../theories/failed/shared-course-elsewhere.md),
[T-2613](../../theories/failed/turns-elsewhere.md), [T-2904](../../theories/current/early-bearing.md)
and [related uses](../../tools/whale-minutes.md). All times are spent,
including the overlapping surveys in T-2069 and T-2986. I counted
coverage and eligible angles without reading follow-up directions in
the coverage calculation. One sample minute row for BLE2018-384
was visible with no usable preceding minute. No fit or reserved set.

| Recorder with decisions | Issued | Covered | Scored UTC start dates |
| --- | ---: | ---: | --- |
| 2022 | 66 | 39 | 20220617 20220705 20220708 20220710 20220717 20220721 20220730 20220731 20220810 20220811 20220820 20220903 20220918 20220928 20221017 20221112 20221113 20221130 |
| 2023 | 77 | 47 | 20230725 20230727 20230802 20230803 20230805 20230806 20230807 20230811 20230812 20230813 20230815 20230823 20230824 20230830 20230831 20230910 |
| 2024 | 41 | 24 | 20240612 20240613 20240719 20240725 20240726 20240808 20240811 20240815 20240818 20240831 20240904 |
| BLE2017-501 | 5 | 5 | 20180331 |
| BLE2018-384 | 133 | 97 | 20181125 20181129 20181218 20191003 20191004 20191031 20191101 20191102 20191105 |
| BLE2018-508 | 131 | 90 | 20180909 20180910 20180911 |
| BLE2019-705 | 168 | 134 | 20191030 20191031 20191101 20191102 20200415 20200608 20200609 20200704 20200706 |
| JAX2018-511 | 5 | 5 | 20181108 |
| SAV2018-509 | 5 | 4 | 20190801 |
| SAV2019-679 | 1 | 1 | 20200402 |
| VAC2018-510 | 4 | 4 | 20190417 |
| VAC2019-510 | 6 | 3 | 20200413 20200421 20200430 |
| WIL2017-511 | 2 | 2 | 20180207 |

Treat BLE, CHB, HAT, JAX, SAV, VAC and WIL as ADEON. The others
are AEON. All observations on one date go together across instruments.
Pool consecutive scored UTC file dates into a block including across
midnight. Separate panels do not share scored dates. Stratify results
by archive. Repeated animals may span blocks. The replay lists dates,
files, local IDs, minute numbers, exclusions and every missed prediction.

## Freeze before the next two minutes

The four hydrophones of each instrument share a clock, 8 or 16 kHz.
Use UTC file start plus whole minutes with no added offset.
[Tracking](../whale-minutes/listen.py#L137-L177) uses echo removal,
directions within 3°, at least 12 clicks and 10 steady intervals
per 60 s detection window, 30 s step and at least five linked windows.
[Duplicate rejection](../whale-minutes/tables.py#L66-L73) drops tracks
sharing at least a quarter of clicks by the parent's copy test.
[Minute bearings](../whale-minutes/tables.py#L108-L127) can interpolate,
tracks can be linked using the future, and the species and fit
screens are retrospective. This is a forecast at the table boundary.
No reliable source identities, path delays to B, or order at B.
Do not infer hearing, silence, a U-turn or a response.

1. Keep recordings with printed fit ≥70 and day kind other than
   `other`, including empty. Only use complete four-minute chunks
   starting at 0, 240, 480, … seconds within a recording. Number
   the four minutes 0 to 3 locally. A usable minute has ≥15 clicks.
   At 120 s into the chunk use all file-local IDs with usable
   minutes 0 and 1. Issue at most one main forecast per such B.
2. Use printed bearings in integer tenths of a degree. Drift s is
   the sign of the wrapped difference (later minus earlier) in
   [−180°,180°). A zero drift gives 0. For each B consider every
   other ID A with nonzero drift and circular distance ≥135° from
   B in **both** minutes. Require one. Maximize the smaller of the
   two distances, breaking ties by lowest numeric ID. With up to
   45° away from antipodal, the projection of one sideways axis
   onto the other is at most −0.707. An individual course can
   still have any sign.
3. For all other usable IDs C apart from A and B require ≥15°
   from each of A and B in both minutes to contribute to the
   context. Take h as the average of s(C) times the cosine of
   C's minute 1 bearing minus B's, with angles in degrees.
   Use zero if none. This is a rough shared-motion control.
4. Predict increasing B bearing from minute 2 to minute 3.
   Own = .5 + .10 s(B). Base = Own + .05 h. Across = Base − .05 s(A).
   Rotation = Base + .05 s(A). Also compare Across with the same
   adjustment to Own alone against Own. The fixed 5 percentage
   points give A half the vote of B's own direction. This modest
   step can hurt when the relationship is weak. No tuning.
5. Freeze all choices. Check by removing future rows and planting
   usable rows beginning at the cutoff. Score if both future B
   minutes have ≥15 clicks. Never require future A. Score y as
   1 for increasing, 0 for decreasing, .5 for tied bearing.
   Loss = (y − forecast)². Count ties separately. Report missing
   outcomes by projected sign and agreement with B, and sharp
   bounds assigning all missing y to 0 or 1 to minimize or maximize
   each gain. Regroup all issued rows for those bounds.

## Decision and controls

Gain is Base loss minus Across loss. Average rows equally within
date, dates within block, blocks equally. The sole primary test
is whether Across wins on more blocks than chance. Count block
gain >1e−12 as a win. With n blocks, compute the inclusive upper
tail of Binomial(n,.5) assuming independent fair wins. Require
p≤.05, positive gain in each archive, a lower 95% block bootstrap
endpoint above zero and lower pooled loss than Rotation to call a
candidate. Retire this fixed rule if mean gain is nonpositive
overall or in either archive. Otherwise call it inconclusive.
Bootstrap 20,000 samples of n sorted blocks with replacement using
CPython 3.11 Random(2904).choices and ranks 500 and 19,500 from one.

Report each block, individual wins and misses, largest loss and gain,
equal-row weights, leaving each block out, and results when limiting
to days marked sperm, ≥150° at both times, |A drift| ≥1°, and a
nonempty context separately. Keep the original pairs and represented
blocks in these subsets. Check same-side tracks separately by taking
15° to 45° inclusive in both minutes, nonzero A, minimizing the
larger distance then ID. Add .05 s(A) there. This is descriptive.

As a check for shared persistent motion use only scored main pairs
with both later A minutes usable and ≥135° apart from B in each,
and nonzero later A drift. Compare the same forward gain to a
backward forecast on those exact pairs. Reverse all four minutes,
keep the IDs fixed and omit h in both directions. A similar gain
backwards would weaken a directional reading. Recount selections
and losses independently. Keep any later checks separate.

## What could this study detect?

The coverage count gives 455 scored forecasts from 644 on 72 scored
dates in 53 blocks. Under iid block wins, a useful advantage of
two extra wins per ten over an even contest gives a .914 chance
of reaching 33 wins. The exact chance is .049 at .50 and .426 at
.60. With one block missing, 33 of 52 gives .035, .360 and .880
at .50, .60 and .70 respectively. Compute by summing binomial
probabilities. No failed draws. These powers cover the sign test
alone. The extra guards can only reduce them. We proceed to test
prediction only. Unknown tracking errors, unequal coverage and
recurring whales prevent any limit on a biological response.
