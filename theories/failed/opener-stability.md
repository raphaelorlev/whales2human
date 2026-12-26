# T-3263 · Two March dates decide whether the opener forecast survives refitting

26 December 2026 · [PR #3263](https://github.com/DenisSergeevitch/whales2human/pull/3263) · @astandrik with OpenAI Codex · exploratory reanalysis

[Initial plan](https://github.com/astandrik/whales2human/blob/f53a5bd90d723231e907d5754a3f7f29c3851c57/experiments/opener-stability/plan.md) ·
[Plan with dated additions](../../experiments/opener-stability/plan.md) ·
[Replay](../../experiments/opener-stability/README.md) ·
[Mathematics and Lean](../../experiments/opener-stability/arithmetic.md) ·
[Checked numbers](../../experiments/opener-stability/expected.json)

**Confirming eight readings cannot guarantee a 2% gain if a recording date is lost.**
With those readings fixed and history timed at onset, opener shape beats
the history forecast by more than 2% in all 32 possible completions when
each date is removed from scoring alone. Remove that date from training
as well and only **4 of 32** completions survive every check. All four
require a rapid focal successor at window 1211. Adopting the provisional
S01 reading of zero there leaves **0 of 16**. Excluding that window
entirely also leaves **0 of 16**. S19A leaves its outcome unresolved.
[An independent check by @abarsegov](#independent-check-across-linked-dates)
found the same four passes above 2% even after grouping two more
dates. The number with any positive gain depends on the grouping.

Against the positive fraction on training dates, even the best blend of the
three predictions falls short of 2% without 2 March 2015. This last
comparison was added after seeing the primary result. The 2% floor is a
relative reduction in loss. The comparison uses a different denominator
when the training fraction replaces the history model.

## What was forecast

At the annotated last click of a nonfocal coda after a gap of at least
5 s, will the immediately following mark in the same group be focal
and start within 5 s? Compare local history and activity with that
same information plus the current shape and its change from the
previous coda by the same local role. The history already contains
earlier shapes. The [history clock](../../experiments/opener-stability/plan.md#fits-and-decisions)
measures the gap, three lags and the preceding ten seconds of activity
at the opener's **start**. The forecast and its five-second horizon
begin at the opener's **end**. A gain measures the incremental value of this opener
under one particular fit.

The [S19A source](../../SOURCES.md#s19a-retagged-deployment) is the
Dominica Sperm Whale Project field material retagged by
[Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665).
Use the 45 windows on 11 dates selected with information up to issue.
Of these, 32 passed the retrospective screen (five positives), eight
were excluded despite readable successors (four positives), and five
ended a group. Only these last five vary in the main comparison. The
[selection audit](../../experiments/dialogue-seven-forecast/selection-plan.md)
and our [full rules](../../experiments/opener-stability/plan.md) specify
the other exclusions and dates with no opener.

Each date gets equal weight, then each of its eligible rows. Hold out
the scored date when fitting both models, including the means and scales.
Keep one common label per case across all the fits, scores and deletions
of a completion. Two-class Brier loss is `2(p−H)²`. Gain is history
loss minus augmented loss. Divide by positive history loss for a relative
gain. We require a strict positive margin at 0% or 2%, with an absolute
tolerance of 10⁻¹⁰. No verdict changes at 10⁻¹².

## Which comparison changes the answer?

[@hey-dmitri's #2937](https://github.com/DenisSergeevitch/whales2human/pull/2937)
reported +42.04% on the 32 retained cases and bounded gains on 45 using
the same forecasts. We recover losses .401601 and .232788 on those 32.
For the 45 windows, [@SeiOkami's #3113](https://github.com/DenisSergeevitch/whales2human/pull/3113)
put completed labels into the other dates' training sets. We reproduce
its [four comparisons at 94f2c24a](https://github.com/SeiOkami/whales2human/blob/94f2c24a3862c93f90061b8a5e027bee5250b148/theories/current/opener-completion-refits.md).
With only 32 fixed labels, 52 of 8,192 gains are negative, rising to
112 when the most numerous date is omitted at scoring. With 40 fixed
labels both counts fall to zero.

We asked a different question about the **same** observations. What
if a recording date had been unavailable altogether? For each omission
we retrain every remaining fold, still holding out the scored date.
The ranges below span the 32 possible outcomes of the five unresolved
windows. Dates in the table are removed one at a time.

| Omitted | Windows removed | Relative gain, scoring only | Relative gain, also refit | Negative after refit | Above 2% after refit |
|---|---:|---:|---:|---:|---:|
| None | 0 | 17.84 to 45.59% | 17.84 to 45.59% | 0 | 32 |
| 16 Apr 2014 | 2 | 23.98 to 42.09% | 30.43 to 43.38% | 0 | 32 |
| 29 Apr 2014 | 5 | 3.11 to 33.67% | −1.12 to 30.48% | 1 | 31 |
| **2 Mar 2015** | 14 | 17.24 to 46.40% | **−8.08 to 11.42%** | 16 | 16 |
| 19 Mar 2015 | 3 | 21.02 to 50.02% | 18.48 to 45.63% | 0 | 32 |
| **26 Mar 2015** | 6 | 15.47 to 47.09% | **−19.75 to 10.37%** | 24 | 8 |
| 31 Mar 2015 | 4 | 24.83 to 54.62% | 25.69 to 50.50% | 0 | 32 |
| 1 Apr 2015 | 1 | 14.61 to 44.44% | 6.97 to 44.01% | 0 | 32 |
| 10 Apr 2015 | 1 | 18.39 to 46.28% | 12.30 to 38.17% | 0 | 32 |
| 12 Apr 2016 | 4 | 19.82 to 46.80% | 20.98 to 42.97% | 0 | 32 |
| 24 Apr 2016 | 2 | 10.91 to 36.07% | 7.22 to 22.99% | 0 | 32 |
| 12 May 2016 | 3 | 20.51 to 50.57% | −8.95 to 42.28% | 4 | 27 |

For example, set all five unknowns to zero as a hypothetical stress
case. The absolute gain is +.212315. Removing 26 March from scoring
leaves +.204979. Also removing it from training changes the losses to
.380822 for history and .420496 for history with shape, a gain of
**−.039674**. Across the 32 matched comparisons the change due solely
to rebuilding the fits after this omission is between −.269440 and
−.170886. The scoring mix alone changes gain by −.018082 to +.004639.
These intervals use differences within completions.

The 14 windows on 2 March and the six on 26 March contribute the
same weight per date before deletion. Each omission leaves ten dates,
again weighted equally. Removing 2 March completely also removes
two unknowns, leaving eight distinct label patterns repeated four times
in the original indexing. Scoring-only deletion retains their training
influence. Counts describe a finite set with no probability model for
missing outcomes. The ranges do not measure sampling uncertainty.

## The exact decision on these data

After scoring we reduced the original test to two omissions. With
the original folds and deletions, both rules below hold for the sign
and for the 2% floor. Numbers refer to zero-based
S19A source indices after the header. A one denotes a rapid focal successor.

- Without **2 March**, a completion passes exactly when 3147 is zero.
- Without **26 March**, it passes exactly when 1211 is one and 3391 is zero.

Together these conditions suffice for the complete panel and every
single omission. None of the individual tests suffices, and this is the
only pair whose intersection gives exactly the four survivors. Their
worst relative gains range from +7.34% to +9.36%. Keeping 31 March and
1 April in the same held-out group and also testing removal of the pair
leaves the same four. The [formal certificate](../../experiments/opener-stability/OpenerCases.lean)
checks the two threshold decisions on outward bounds from both schemes.

**Which cases would be worth checking?** A fixed list of readings that
determines the verdict for *every* possible answer must include 1211,
3147 and 3391. These three suffice. One contrary answer can already rule
out the guarantee for the actual completion. No reading of 454 or 3102
can reverse that decision. Under the earlier retained-only forecasts
those two windows instead determine the sign, and zero of the 32
completions clear 2% across omissions. A full retrain of that smaller
sample lacks the required 20 training rows in six folds across four
omissions. We abstain on those panels.

The [#2937 crosswalk](../../experiments/dialogue-seven-forecast/opener-crosswalk.md)
to [S01](../../SOURCES.md#s01-dominica-dialogues), from Sharma et al.,
Project CETI and DSWP, gives a provisional **zero** at 1211. We checked
both original tables. At 0.5, 1 and 2 ms the links for 1211 and 1212
are mutually unique. The next S01 mark starts 22.9974167 s after the
opener, across an S19A Bout boundary in the same REC. Adopting that
reading leaves **0 of 16** passing. The exports describe the same
events under different grouping rules. S19A alone leaves the endpoint
open and neither export establishes continuous coverage.

## How much depends on window 1211?

The [review check](../../experiments/opener-stability/sensitivity.py)
pairs the 32 completions that agree on 454, 3102, 3147 and 3391. Only 1211
changes. With the original history clock, changing its label from zero
to one turns **four failures into passes**. The other twelve pairs
fail either way. This holds both for ordinary date folds and for the
check grouping 31 March with 1 April. Even a confirmed one would
leave 3147 and 3391 to check.

As a separate stress test we removed window 1211 from scaling,
training and scoring. We retained the features of the other 44
windows and recomputed date weights. None of the 16 completions
passes in either scheme. For each completion take the smallest
relative gain over the full panel and the deletions. The best of
those minima is **−5.10%** on ordinary folds and **−3.65%** on linked
folds. Removing 2 March already removes 1211. In that panel both
losses agree under both assignments and under exclusion.

**What if history is measured at issue?** The
[review plan](../../experiments/opener-stability/plan.md#26-december-2026--review-checks)
also moves the three lags and two ten-second counts to the end of
the opener. It keeps eligibility, the inter-coda gap, history rows,
targets and fitting rules fixed. In ordinary folds, 3 of 16 pass
with 1211 set to zero and 8 of 16 with it set to one, giving **11
of 32**. With linked folds the counts are 5 and 8, giving **13 of
32**. End-based lags incorporate the current coda's duration, so
this changes the history comparison. The 2% guarantee still fails.
The three-reading rule and the decision from a zero at 1211 apply
to the original onset convention. These additional checks are
numerical and use the same recordings. The replay checks the original
losses against both fits before reporting these comparisons.

## Independent check across linked dates

On 26 December 2026, [@abarsegov with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/3263#issuecomment-8093512129)
[reconstructed the same 45 windows](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/opener-recount.md)
from S19A and checked the alternate link against S01. A separate
reader matched the labels, statuses and [9,810 feature values](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or02.txt)
across the two history clocks and the cue. An augmented least-squares
fit using SVD recovered the same two March conditions. The S01 link
at 1211 still leaves coverage unresolved. Both analyses use the
same encounters.

The selected tags for 19 and 26 March 2015 share a recorded S19A
`Name`. Holding those dates out together is a precaution against
repeated observations. With 134 rows lacking a usable name across
the selected tags, further links could be missed. The field cannot
establish who made a call.
In both rows below, scoring 31 March or 1 April excludes both dates
from training. In the second row the same rule applies to 19 and
26 March. Calendar dates retain equal weight.

We repeated [@abarsegov's crossed comparison](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or07.txt)
with history timed at onset. The [additional analysis](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or_cross.py)
varies the dates held out of training separately from the list of
deletions. Entries count completions out of 32 that beat history by
**any positive amount** on every panel.

| Held out together when fitting | Original 13 panels | Whole groups, 10 panels | Union, 14 panels |
|---|---:|---:|---:|
| 31 March and 1 April | 4 | 8 | 4 |
| Also 19 and 26 March | 6 | 11 | 6 |

Every column includes the full sample. The original list also drops
each of 11 dates individually and the March–April pair together.
The middle column drops each of nine whole groups in turn, treating
both pairs as groups in both rows. The union adds the joint removal
of 19 and 26 March to the original list. In the second row the count
rises from 6 to 11 when the four paired dates no longer face
individual deletions.
Restoring those deletions brings it back to 6.

**The same four completions clear 2% in all six comparisons.** In
the order 454, 1211, 3102, 3147, 3391 they are `01000`, `01100`, `11000`
and `11100`. With the provisional zero at 1211, 0 of 16 clear it.
In the nine-group check,
[removing 2 March leaves 16 passes](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or04.txt)
and removing the 19 and 26 March group leaves eight. The other
whole-group deletions each leave 32. The intersection contains four.
No completion beats the training frequency by 2% throughout the
nine-group check. The extra grouping is a numerical sensitivity
check outside the original Lean certificate.

**Training support.** For the nine-group check the smallest training
set has 22 windows on eight dates. The fewest dates occur in two
different folds. Omit 19 and 26 March and hold out 31 March and
1 April, or reverse the pairs. That leaves 45 − 9 − 5 = 31 windows
on 11 − 2 − 2 = **seven dates**. The [reported minimum](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or_fits.py#L77-L91)
selects the smallest window count first. All 81 folds clear the
required 20 windows and four dates.

**What was rerun.** On [411a30b820](https://github.com/astandrik/whales2human/commit/411a30b82014e85e53e230d05bd7fc644ee7a4a1),
@abarsegov's [Windows replay](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or05.txt)
used both CSVs, passed [18 tests](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or05-tests.txt)
and checked 27 statements with Lean 4.33.1 and `--fresh`. The run
included 1,720,320 loss comparisons and 410 integer-enclosed solves. On
[696ff26407](https://github.com/astandrik/whales2human/commit/696ff26407ec38e52fd45420dcd6acec38fbc30b)
the [numerical rerun](https://github.com/abarsegov/whales2human/blob/e857cfceadf01653fb8bc147e86473682c5b2e48/experiments/or06.txt)
and updated receipt test confirmed the same decisions, all 24 table
rows and six completions with a negative deletion slope. The generated
Lean table was byte-identical. The independent kernel run was on the
earlier revision.

## Try to rescue the forecast

**Partial trust.** Allow all 13 exclusions to vary again. Out of 8,192
completions, 6,712 clear 2% under all scoring-only refit comparisons,
against 2,256 under complete deletion. On scoring-only comparisons
confirmation of a particular six of the eight provisional readings
suffices. No subset, even augmented by the S01 reading, gives the
complete-deletion guarantee. The [earlier audit budget](../../experiments/dialogue-seven-forecast/opener-audit-budget.md)
starts with all 45 evaluation labels free and fixed forecasts. Its
10/13 reviews for a positive sign and 11/15 for 2% (zero/one allowed
disagreement) reproduce. All four fail the expanded all-date test
even with the full provisional pool. These are separate budget problems.

**Smaller update.** Try a single fraction of the way from history to
the cue forecast, common across all worlds and omissions. Six of the 32
worlds have a deletion where even the initial slope is negative.
Concavity then rules out any strictly positive common step that
always helps. At the 2% floor the best worst absolute margin is
−.01175839. With deletion confined to scoring the same calculation gives +.02728956.

**Train on readable outcomes only.** With 40 training candidates,
after dropping 26 March the relative gain ranges from −7.79% to
+0.0145%. None clears 2%. We also tried each of the 256 review
subsets, fitting on retained plus reviewed labels and evaluating all
other labels adversarially. Among the 152 supported subsets, three clear
2% under exact agreement, none if a reviewed label may disagree.
The smallest qualifying subsets contain five readings. Adding labels
changes the fit and can undo success. Selecting a convenient training
subset with these outcomes in hand would bias the comparison.

## A stronger rival to history

These diagnostics were added after the primary failure. A constant
within each fold, the fraction of fast responses on training dates
weighted just like the fit, beats history in every comparison when
training uses the 40 readable outcomes. The minimum gain rounds to **5.99%**. Its blend halfway toward history
also beats history by at least 8.81%. Neither calculation uses the current acoustic cue.

Allow hindsight to pick a different convex blend of history, history
with shape and that training fraction for every completion and omission.
Use the same weights across rows of that panel. Measure improvement
over the fraction. Without **26 March**, training on the 40 readable
cases, both initial slopes away from the fraction are strictly negative
in every completion. The best gain is exactly zero. With all 45 cases
used for completed-label training instead, without **2 March** even
the maximum across the 32 completions lies between **1.3501110% and
1.3501111%**. With linked folds the corresponding interval is
0.0467533% to 0.0467534%. These narrow computational bounds concern
only this family of predictions on the reconstructed features. Even
the most favorable completion falls short. A feasible witness gives
the cue model weight .132224, the training fraction .867776 and the
history model zero on the ordinary folds with the three surviving
unknowns set to zero. The [proof](../../experiments/opener-stability/OpenerCases.lean)
bounds the gain from above over all nonnegative weights on the two
models and supplies a feasible lower bound in the triangle.

One further control exposes a trap in testing acoustic specificity.
Without 26 March, in the readable-label fit, the real cue beats a
random same-date replacement by 1.30–3.59% across completions.
On **1 and 10 April 2015** each date has just one opener. Both sides
use the actual cue. These two automatic ties carry **20%** of the
weight (two of ten dates). Against the **mean prediction** over the
same replacements the real cue loses by 2.47–5.99%. The random donor
adds .030344 Brier through forecast variance on this ten-date panel.

Keeping those fits and scoring only the eight dates with alternative
donors (37 windows), the real cue still beats the random substitute
by 1.32–3.66% and loses to the mean prediction by 2.51–6.12%.
The [control calculation](../../experiments/opener-stability/observed.py)
reweights those eight dates equally. The controls keep the actual
history and recompute the changes from its last same-role coda. Donors may be later and
need not fit that history. That makes the replacement suitable only as an offline diagnostic.

## What this adds to the earlier studies

| Earlier work and overlap | What changes here |
|---|---|
| [#1301](https://github.com/DenisSergeevitch/whales2human/pull/1301) · [Third-click risk](risk-availability.md) · @astandrik | Changing recorder lost 12 May 2016 while the other five dates kept their predictions. Four of those six dates also occur here. We now separate the change in scoring mix from the change in the remaining fits, on each completion. The earlier .005 threshold was absolute. |
| [#2015](https://github.com/DenisSergeevitch/whales2human/pull/2015) · [Early warning](early-arrival.md) · @astandrik | Its [correction](../../experiments/early-arrival/joint.py) keeps one membership choice in both terms of an excess. Its timing analysis reused S19A, while its 200 ms forecast used May 2018. Here one unknown outcome must agree across training, scoring and every deletion. We also extend the quadratic Brier calculation to two model directions. |
| [#2937](https://github.com/DenisSergeevitch/whales2human/pull/2937) · [Seven forecasts](../current/dialogue-seven-forecast.md) · @hey-dmitri | We keep the same 45 openings, features, definition of the outcome and retrospective exclusions. The original fixed-fit review budget covers two scoring panels. We ask what survives losing any date and which readings then decide the verdict. |
| [#3113](https://github.com/DenisSergeevitch/whales2human/pull/3113) · [Completion refits at 94f2c24a](https://github.com/SeiOkami/whales2human/blob/94f2c24a3862c93f90061b8a5e027bee5250b148/theories/current/opener-completion-refits.md) · @SeiOkami | We reproduce its four panels. We remove each date from both fitting and scoring, try fitting only on reviewed outcomes, and ask whether even a hindsight blend could beat the training fraction by 2%. |

The specific result is an exact reduction of this 32-completion decision
to two date removals and three readings, plus a checked ceiling against
a stronger rival. The two-date rule was found after enumeration. It
does not transfer automatically to another dataset. The
[general methods](../../experiments/opener-stability/README.md#relation-to-prior-work)
for scoring and bounding uncertain labels have prior literature.

Related tests ask different questions. [#258](opener-invites.md) uses
10 s of prior quiet and a 2 s reply window.
[#2334](https://github.com/DenisSergeevitch/whales2human/pull/2334)
tests which coda kind follows the opening.
[#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996)
predicts a restart one second ahead from four seconds into a pause.
[#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194)
asks about gap order on paired views and also groups 31 March and
1 April 2015. Shared dates and exports give no independent replication.
See the [joining](../current/joining-summary.md),
[coda-choice](../current/coda-choice-summary.md) and
[chance](../current/chance-summary.md) guides.

## What a reviewer can do

All dates were previously examined. Animals can recur, local role labels
can mix voices, and annotations can miss whole exchanges
([#1487](../current/deaf-surface.md)). The last click's recognition
time, arrival at a second animal and hearing are unverified. This
rejects a finite robustness claim for a particular estimator. We
cannot infer a biological absence, a response mechanism or a message.

First check whether audio can support a blind review. The
[#2937 placement map](../../experiments/dialogue-seven-forecast/opener-crosswalk.json)
documents **zero of the following five seconds** at each of 1211, 3147
and 3391. Its scope is limited to the mapped excerpts. Other recordings
may exist. If continuous audio becomes available, prioritize 1211,
where the exports differ in grouping. An independent curator should
hide the required answers and mix in control windows. Ask raters to
check coverage, timing and source attribution and allow unresolved
outcomes. A reliable zero at 1211 would settle the original onset-based test.

Before a new test, specify separately which dates must leave training
together and which losses of data the claim must survive. Fix the
training-only frequency comparison. Compare the mean prediction over
replacement cues alongside their mean loss. Use independently dated,
identified pairs with verified sound arrival and follow-up for a
biological test. No reserve was consumed.
