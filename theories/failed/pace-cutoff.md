# T-1171 · A pace forecast that could see the next click

26 December 2026 · @ormeilu with OpenAI Codex · [#3363](https://github.com/DenisSergeevitch/whales2human/pull/3363)
· [plan before scoring](https://github.com/ormeilu/whales2human/blob/937dc10b7f91f3baf807aa5bb562e95ff2ad702b/experiments/pace-cutoff/plan.md)
· [implementation note](../../experiments/pace-cutoff/plan.md) · [replay](#replay)

**In 6,269 of 7,492 forecasts (83.7%), removing future clicks changed
at least one measure of past pace.** The conclusion of
[Side by side](../current/side-by-side.md) about the ten-second forecast
survives. Across three dates with equal weight, adding the other track's
pace to the target's history and recorded surroundings raised squared
error by 0.228%. It helped slightly on two dates and hurt more in July.

## What was available at the boundary?

In [the original calculation](../../experiments/beat_pace.py), a gap
belongs to the ten seconds in which it **starts**. The second click can
come later. The test for ordinary spacing also uses up to five later gaps.
For example, 1,080 seconds into the July table, the latest median gap
of track 55 was 582.70 ms. With later clicks visible it was 580.16 ms.
Track 52's two pace measurements stayed the same in this pair.

We reconstructed the 7,492 original rows, then removed every click at or
after each boundary and measured both prior bins again. A row is one
ordered pair of tracks at one boundary. Several A tracks can share B's
outcome. The last two columns below are descriptive checks added after
scoring. The final column takes the largest absolute shift among the four
median gaps in each row retaining all four measurements, then the median
across those rows.

| 2017 encounter | Changed rows | Lost a measure | Distinct B times with B's history changed | Typical largest shift |
| --- | ---: | ---: | ---: | ---: |
| 16 July | 1,721 / 1,971 | 151 | 589 / 839 | 2.84 ms |
| 18 September | 1,310 / 1,598 | 56 | 448 / 687 | 2.33 ms |
| 28 October | 3,238 / 3,923 | 314 | 964 / 1,464 | 3.66 ms |

The planned majority threshold held on all three dates. A changed in
3,974 rows and B in 4,909, with overlap. Removing unfinished gaps alone
changed 5,962 rows. Rechecking regularity then changed 1,512 relative to
that intermediate result. The steps can affect the same row or undo a
change. The [second calculation](../../experiments/pace-cutoff/check.py)
used the parent's reader and row rules and rebuilt the truncated medians
separately. All three changed counts agree.

## Does knowing A help?

At the end of ten seconds, predict how much B's log median gap will change
in the next ten. Learn on the other two encounters. B's history includes
its current pace and the change already underway. Context adds the number
of measurable tracks, change of B's array delay and separation from A.
Add A's pace and change to this same comparison. A positive gain means
less squared error with A.

| Encounter | Scored pairs / B times | Context without A's pace | With A's pace | Gain | Worse rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| July | 1,778 / 772 | .01007685 | .01015797 | −0.805% | 977 |
| September | 1,531 / 663 | .00549668 | .00549472 | +0.036% | 740 |
| October | 3,449 / 1,323 | .00783112 | .00782443 | +0.085% | 1,635 |

At 5,120 seconds in July, B (618) slowed by +0.289 log units.
The baseline predicted −0.014 and knowing A (617) pushed the prediction
further in the wrong direction to −0.022. Dropping July with fits fixed
gives +0.061%. Dropping the largest encounter, October, gives −0.385%.
Three used encounters leave the direction uncertain.

| Comparison | Rows | Mean gain by row¹ | Mean gain by date |
| --- | ---: | ---: | ---: |
| Original calculation | 7,492 | −0.0153% | −0.0196% |
| Past clicks only, B history | 6,758 | −0.1412% | −0.2092% |
| Past clicks only, B history and context | 6,758 | −0.1601% | −0.2279% |
| Same model where an older cue exists | 3,724 | +0.1099% | +0.0665% |
| One bin older instead, same rows | 3,724 | +0.0285% | −0.0271% |

¹ Average the date gains in proportion to row count, as in the original.
The recent cue beat the older control overall on their common subset,
but failed the full-sample and all-date requirements. Retire this
forecast. The parent centered even the held-out outcomes by date.
The new fits use training intercepts and also change eligibility and
the measurement of future pace. The difference in gains cannot all be
assigned to unfinished gaps.

## Which observations survive?

The archive contains 207,420 clicks on 3,562 local tracks. Of pairs
meeting the past pace and direction rules, 406 had fewer than 18 past clicks on
at least one track. No further
pair failed the prefix copy test. Of 13,344 remaining opportunities,
6,310 lacked measurable follow-up and 276 exceeded the planned change
limit. There were 984 lost and 250 newly scored rows relative to the parent.

| A's prior change | Issued | Missing | Excessive change | Scored |
| --- | ---: | ---: | ---: | ---: |
| Faster | 7,617 | 3,629 | 142 | 3,846 |
| Other | 5,727 | 2,681 | 134 | 2,912 |

Missing pace cannot establish silence. The [plan](../../experiments/pace-cutoff/plan.md)
defines the split, screening and score. Every truncated pace passed a
check replacing later clicks with one at the boundary and one 0.5 s later.

These are @lemonleks's previously selected direction tracks from NOAA
Pacific Islands Fisheries Science Center [HICEAS 2017](https://doi.org/10.25921/e12p-gj65),
prepared for DCLDE 2022 ([S08](../../SOURCES.md#s08-hawaiian-array)).
We reused the derived [table](../../experiments/beat-pace-trains.txt) only.
A common array clock measures arrival at the ship. Direction separates
tracks independently of pace, but tracking errors, echoes, missed clicks,
shared prey and unknown travel times remain. The archived track selection
itself used later information. This checks pace within that archive.
It cannot show that one whale heard or ignored another, and does not
retest the separate millisecond beat result. As in the
[listener guide](../current/listener-summary.md), the next test needs
new encounters with independently followed animals. Freeze tracks as
well as pace before the cutoff and verify arrival at B.

## Replay

From the repository root in an environment with Python 3.12 and
NumPy 2.3.5, run the following. No downloads or manual decisions.

```sh
python3 -I experiments/pace-cutoff/score.py
python3 -I experiments/pace-cutoff/check.py
```

[All summaries and largest misses](../../experiments/pace-cutoff/output.txt).
Add `--cases` to the first command for every scored date, boundary in
seconds, A, B, outcome and both predictions. The second prints
1,721/1,971, 1,310/1,598 and 3,238/3,923. This is a calculation check
on the same observations.
