# Does a change of pace help locate the end within the same hunt?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

On all eight reused dates of [#3348](https://github.com/DenisSergeevitch/whales2human/pull/3348),
a timely warning should reduce error **within the same pair of click runs** and beat
rotating A's speedups among those very minutes, whereas getting the average risk
right for particular hunts could save error without either advantage.

I read the [parent plan](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/plan.md)
and [reported results](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/theories/failed/paired-hunt-pace.md)
including the Gulf false alarm, clock and ascent checks, before writing this plan.
I have not run or inspected their code. Reconstruct their nominal forecasts from
the source, then separate two explanations for the small gain. The [movement guide](../../theories/current/listener-summary.md),
[own clock](../../theories/current/own-clock.md), [companion stop](../../theories/current/companion-stop.md)
and [failed silence forecast](../../theories/failed/partner-silence.md) explain why elapsed time matters.
I checked the log, open work including #3357 (climb), and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fresh encounters, reservations, animal contact or training on held dates.

## Reconstruction from #3348

Use only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the
original field and annotation teams including SWSS, DSWP and Azores. Supplement f35af43, clall.txt
SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
Licence unclear. Keep rows and detailed predictions local. The following clocks and
screens reproduce the parent plan including [#1229](../companion-stop/plan.md),
[#429](../../theories/failed/next-click.md), [#996](../../theories/failed/gulf-tag-depth-clock.md)
and [#1632](../behaviour-labels/deployments.csv) (shorter limits retained despite #2572).

| Date | Tag prefix | Suffix and seconds added to sss, inclusive local wear window if available | Related views |
| --- | --- | --- | --- |
| 2002-09-11 | sw02_254 | a +40164, b +37731, c +38055. Keep common time ≥55200 after air guns | [S174G](../../SOURCES.md#s174g-gulf-trio) |
| 2014-04-29 | sw14_119 | a +0 [697,33363], b +1870.17 [0,31572] | [S06](../../SOURCES.md#s06-depth-and-posture), S01, S19A |
| 2015-03-02 | sw15_061 | b +0 [0,26738], c +3833.84 [0,21743] | same |
| 2015-03-19 | sw15_078 | a +0 [0,35538], b +1224.22 [642,18930]. Omit c/d with clock uncertainty | same |
| 2015-03-31 | sw15_090 | a +0 [0,36851], b +1449.72 [0,32423] | same |
| 2015-04-01 | sw15_091 | a +0 [0,31504], b +2011.47 [5373,29500] | same |
| 2018-05-20 | sw18_140 | a +0, b +2093.46 | S04 |
| 2021-08-03 | sw21_215 | a +0, b +13570.05 | #429 |

Use full listed spans unless trimmed above. Group complete deployments and every
view by date, join March 31 and April 1 even across midnight. No other files or
partial dates. Seven blocks can still share whales. Attachment is uncertain
outside the wear screens. Clocks partly use shared clicks. Listed times alone
lack sample rate, drift bounds, processing delay, waveform, competing peaks and direct
travel paths. A 20 s depth lag allows for 091a's reported 11.23 s discrepancy.
A's last window ends 90 s before B's forecast. Even a 60 s error leaves 30 s
before unknown travel and processing. Never assign hearing, silence or physical
order. Echoes, fading, third whales, joint ascent and common prey remain rivals.

1. Round binary64 sss to nearest microsecond, ties even. Trim, shift by integer
   microseconds and sort each tag, first depth at ties, retain missing values.
   Split at gaps ≥480 s. Number runs from one, exclude first on each tag.
   For each ordered A,B pair take each whole minute 10 through 60 after B run
   start up to its last mark. Trigger t at first B mark in [tick,tick+5 s] or skip.
2. Reference r=t for B and t−90 s for A. Use only the run of the last mark
   strictly before r. B's trigger must belong to it. Require ≥302 earlier marks
   in that run, last ≤15 s old, age r minus start in [600,3605] s.
   For j=0…5 sample d(j) at last mark ≤r−20−60j s, in run, finite and ≤30 s stale.
   D is maximum finite depth through r−20 in that run. Require d(0) ≥200 m on
   both, B d(0) ≥0.8D and d(2)−d(0) <50 m on B. Require A d(0) and B sampled
   at t−110 s by the same rule to differ by ≥25 m.
3. In each of four consecutive half-open minutes [r−240,r), oldest first,
   take adjacent within-bin intervals in [0.25,2.50] s, ≥10 per bin. L1…L4 are
   natural logs of median seconds. Reject copies if any five consecutive A marks
   entirely in this window with four such intervals have five consecutive B marks
   in B's run before t starting within ±2.5 s, each corresponding gap within ±2 ms.
4. Only for grading require B's last trimmed mark ≥t+1080 s. Count losses by
   A speedup sign (>0 versus rest). y=1 for B run end in [t,t+600 s], else 0.
   A later mark brackets the list gap but cannot prove recording continuity.
5. For each held block fit on the other six. Each block weighs one, each distinct
   B tag/run/minute within it equally, split equally over qualifying A tags.
   Standardize by weighted training mean and population SD floored at 1e−9.
   Minimize summed weighted logistic negative log likelihood plus 0.05 times
   sum of squared slopes, free intercept. Abort unsupported fits or absent training class.
   B features are age m in minutes, positive parts of m−k for k=10,20,…,60,
   d(0), D, d(0)/D, d(j)−d(0) for j=1…5, mean duration in seconds of completed
   earlier runs except first with ≥302 marks (last minus first, zero if none,
   plus missing indicator), L1…L4. Rival adds same A features replacing its
   four Ls by their mean. Recent adds A's L3−L4 to rival, older adds L1−L2 instead.
   Report Brier loss, mistakes at probability ≥0.5 and date counts. Require 777 pairs,
   708 issues, 194 positives and rival/recent losses within 0.000001 of
   0.108139/0.107229. Investigate discrepancies explicitly before attribution.

## Where the gain comes from

For each model residual e=y−p, group by ordered pair of tag **and run** IDs.
Keep the above weights. Between = weighted average of squared group means of e
(weight by group mass). Within = weighted mean squared departure from the group's
mean residual. These sum to total loss. Grouping and centering happen **only**
after forecasting. Constant-label groups can gain by smoothing alone, so also
report groups containing both outcomes. Count singleton groups and account for
every pair. Positive savings = rival minus recent. Compare older the same way.

For each group ordered by B tick, hold the trained recent model, all other
features, weights and outcomes fixed. Average total loss over all circular rotations
of A's recent contrast within that group, including identity. This preserves the
group's cue inventory and sequence up to a wrap, ignoring real gaps between ticks.
Singletons contribute zero difference. Report rotated minus actual loss. This is
a timing diagnostic using later values, never a deployable forecast or a randomization p-value.

### What could this study detect?

This audit can decide whether most of the reported small saving locates minutes
within the same hunts. It cannot exclude a biological response or pass a progress check.
Require at least five blocks and ten mixed-label groups. Otherwise inconclusive.
A majority timing explanation requires within saving above half the positive
total saving, positive within saving on mixed groups, and lower actual loss
than rotations. Failure of any retires that explanation here. For a robust lead
also require positive margins on all three after dropping each block in turn
(fixed predictions) and a greater within saving than older. Otherwise fragile.
Report a 95% composition interval for within and rotation savings from 10,000
equal resamples of seven chronological blocks with replacement using NumPy
default_rng(20261226), linear percentiles, no refit. This omits fit uncertainty.
Check within saving independently by pairwise residual differences, and verify
history invariance to editing marks at and after each reference. Retain all
misses locally. Only aggregate outputs enter Git.

Python 3.14 and NumPy 2.5.5 from the root, with both paths outside Git:

```sh
python3 -I experiments/within-hunt-warning/check.py "$D/clall.txt" "$D/issues.csv"
```

## 26 December, after the nominal audit

The original calculation and recount gave 37.178% within and a rotation cost
of 0.000605342. Keep that decision unchanged. There are two different operations
here. Rotation holds fitted coefficients fixed, whereas recent versus rival
also changes other coefficients. Diagnose this by removing the **variation**
in the cue alone. With the nominal recent model fixed, replace its held cue
by the weighted average of that cue in its ordered pair of runs. Split the
difference in within losses at this intermediate forecast. This retrospective
comparison uses the whole group, so it cannot be used to predict. It does
not isolate refitting alone.

Also apply three previously reported #3348 checks to the new decomposition.
Refit from scratch after shifting A only, after trimming, by −60 s in the Gulf
and −3 s elsewhere, then +60/+3. Separately refit nominal clocks requiring
B d(j)−d(j−1) <20 m for all j=1…5. Retain the same weights and group definitions.
Report all signs even when trial counts are too small for the primary decision.
These are sensitivities selected after seeing the decomposition and knowing the
parent's total gains. Compare changed forecast membership by B tag/run/minute
and A tag, hard decisions on common rows and lost follow-up by cue sign.
