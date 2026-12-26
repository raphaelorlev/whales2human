# Does the opener gain survive the loss of any date and refitting?

26 December 2026 · @astandrik with OpenAI Codex · exploratory methods study.
Local plan before the new joint calculations. No independent holdout.
Related [coda-choice guide](../../theories/current/coda-choice-summary.md)
and [chance and sensitivity guide](../../theories/current/chance-summary.md).

## Prior knowledge and question

[PR 2937](https://github.com/DenisSergeevitch/whales2human/pull/2937)
by @hey-dmitri reports a descriptive 42.04% reduction in two-class
Brier loss on 32 recorded cases. Its
[follow-up](../dialogue-seven-forecast/opener-audit-budget.md) scores 45
opportunities with those retained-only fits. Its ten-window plan protects
a positive sign if those ten planning labels agree, on the full sample and
after omitting 2 March 2015 (14 cases) at evaluation only.

We already know from our local review that deleting 29 April 2014 at
evaluation can erase this guarantee. Even fixing the union of 41 provisional
labels, the largest relative gain without that date is about 0.83%.
Under that fixed fit, positive gain after any deletion requires H=1 at both
454 and 3102 in the parent's zero-based convention. We have seen the cases,
the linked records and the published scores.

[PR 3113](https://github.com/DenisSergeevitch/whales2human/pull/3113)
by @SeiOkami, [version 94f2c24a](https://github.com/SeiOkami/whales2human/blob/94f2c24a3862c93f90061b8a5e027bee5250b148/experiments/recheck-opener-completion-refits/plan.md),
reports negative refit gain in 52 of 8,192 completions, 112 without
2 March at evaluation, zero among the 32 completions holding all eight
recorded but excluded labels fixed. Those results were known. We have
not computed refit gains for each of the other dates omitted or for
removal from training and evaluation. We build on the
[single-assignment correction](../early-arrival/joint.py) in #2015 and
the distinction between dropped cases and changed forecasts in #1301.

**Primary challenge.** Does trusting the eight previously recorded exclusions
suffice for at least 2% relative improvement with the all-case refit on
the full panel AND after losing any one date completely? We predict this
will fail somewhere, possibly away from the most numerous date. One
completion and one deletion below the floor defeats the guarantee. A
nonpositive gain is a stronger failure. A positive guarantee over the
entire finite set defeats our prediction. The strongest rival to a
date-specific failure is that removing an influential training date
can improve generalization enough to reverse the evaluation-only result.

## Input and eligibility

Use Assayag, Gero, Paradise and Diamant's retagged Dominica
[S19A](../../SOURCES.md#s19a-retagged-deployment) release from DSWP,
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
For the union sensitivity use the published [S01](../../SOURCES.md#s01-dominica-dialogues)
crosswalk by @hey-dmitri, based on Sharma et al., DSWP and Project CETI.
These are views of the same events. No primary material redistributed.
Pin the [parent inputs](../dialogue-seven-forecast/) at main
`a2aac97bdf342700b94b5f4587fc325d2dbad2a6`.
Verify file versions before analysis. Exact SHA-256 of the published summaries:

| Input | SHA-256 |
|---|---|
| opener-bounds.json | 13b06afac1325dea05606bed95e5e3f750571ffb19a2953aea31cbe7ecd96f4b |
| opener-crosswalk.json | 1c60efa4597d2e386c91bfef8e28c0425d4c227face612e39de200c4e150db8c |
| opener-audit-budget.json | a3194def92e602310fd2b342c43b4709023d6f8de9187bf22e8b86cef99e6d0f |
| result.json | 3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065 |

Rebuild [the prefix selection](../dialogue-seven-forecast/selection-plan.md)
using the [parent geometry](../dialogue-seven-forecast/plan.md) and
[bounds rules](../dialogue-seven-forecast/opener-bounds-plan.md).
Dates use the last four year digits of Date and the tag's ordinal day.
Check numeric DD-MM-YYYY dates. Exclude sw106a and sw133b, take the tag with
most rows per date, lexical tie break. Group by date, tag, REC, Bout.
Drop groups with incomplete keys or nonfinite times. Order by onset TsTo
then original CSV index starting at zero after the header. Use 2014 Apr
16, 24, 29, 2015 Mar 2, 19, 26, 31 and Apr 1, 7, 10, 2016 Apr 12, 24
and May 12, 13. No qualifying opener on 2014 Apr 24, 2015 Apr 7 and
2016 May 13. Thus the scored dates in order carry 2, 5, 14, 3, 6, 4,
1, 1, 4, 2, 3 rows. All are spent. Shared animals are possible.

A valid mark has 2–41 clicks, Focal 0 or 1 and Focal 1 exactly for local
Whale 1, positive finite gaps through nClicks−1, sum within .01 s of
positive finite duration and a type among 1+1+3, 5R1, 4R2, 10i, 5R2, 6i,
5R3, 8R, 3D, 9i, 7D2, 7i, 10R, 2+3, 6R, 9R, 4R1, 7D1, 8D, 7C,
1+31, 3R, 4D. Rebuild end as start plus gap sum. Work at the annotated
end of a nonfocal opener A. A later row already started by then vetoes
the prediction. Among marks started by then, mark both members of any
valid pair separated by <.05 s from first end to later start. Break
runs at invalid or marked rows and gaps >60 s. Require a clean anchor,
previous clean mark in the same run with a gap ≥5 s, and prior focal
history. History is prior clean marks in this run plus clean marks in
earlier runs ending ≥.05 s before A starts.

Use the immediately next raw row, without skipping. A valid next start
strictly after A ends and within 60 s supplies H=1 if focal B and no
later than 5 s after A ends, else H=0. Unavailable endpoints are
unknown. Retention also requires passing the full-file screen with an
adjacent clean target in the same run. Verify the 32 retained feature
vectors and labels, the eight recorded exclusions, five unknowns, all
45 IDs and the original probabilities. Any discrepancy stops scoring.
This is a forecast of a recorded mark. A is an anonymous local role.
B is the possible wearer. Arrival, hearing, continuous coverage and
online recognition of the last click are unverified.

## Fits and decisions

Reproduce the context X and cue Z in [the parent reader](../dialogue-seven-forecast/cases.py).
Use the **onset** of the opener A as the clock for history. Measure
the last gap and the lags to the latest focal, nonfocal and same-role
ends from those ends to A's onset (60 s for a missing lag). Count
focal and nonfocal ends in the preceding 10 s of eligible history,
including exactly 10 s before onset. Apply log(1+a) to history length,
last gap, the three lags and both counts. The forecast is issued at
the **end** of A, when its shape is available. The five-second target
window starts there. See [context](../dialogue-seven-forecast/cases.py#L95-L106)
and the [second reconstruction](independent.py).
Include focal flag, switching
fraction over adjacent focal flags in the last up to five (denominator
at least one), then shape of latest focal, same-role and nonfocal.
Same nonfocal role also requires equal local number. Shape is presence,
count, log duration, log first gap, log(max gap/min gap) and the
23 type indicators above, all zeros if absent. Z adds current shape
and the presence of a same-role predecessor, type change, count
difference and log duration ratio to it, differences zero if absent.
If a wording ambiguity affects the frozen design, document the exact
parent convention and reconcile with the published probabilities.

For each held-out date exclude all its rows from estimation and scaling.
Training dates get equal weights, divided equally among their training
cases, total weight one. Standardize by weighted training mean and
population SD, substituting one below 1e−12. Fit weighted two-class
least squares with intercept unpenalized, penalty .1 times squared
standardized slopes. Clip probabilities to [0,1] and renormalize,
(.5,.5) if both zero. Compare X against X+Z. Require ≥20 training
cases from ≥4 dates. No tuning. Missing support is a reported refusal.
Use equal weights by evaluation date, then equal among each date's
cases. Loss is 2(p−H)². The threshold margin is (1−r) times history
loss minus augmented loss. Check baseline positivity separately.
Use r=0 and .02, strict margin >1e−10, negative below −1e−10,
report ties. Reproduce the original >1e−12 review-budget cutoff
separately. Report if changing tolerance affects a verdict.

Enumerate the same 13 binary labels in ascending source index with
0 before 1, holding the retained 32 fixed. Also restrict to the 32
worlds with the eight recorded labels fixed, then the 16 with one more
alternate S01 label fixed from the 1 ms crosswalk. The same world
supplies every training and evaluation label across all comparisons.
Counts are possible assignments, never probabilities. Include the
full sample and each of 11 dates left out, with all other weights
renormalized. Keep the 8,192-world indexing when a deletion creates
repeats and explicitly count unique remaining label patterns.

1. Frozen retained-only fits, deletion at evaluation only as in #2937.
2. All-case completion fits, deletion at evaluation only as in #3113.
3. All-case completion fits, deleting from training, scaling and testing
   before rebuilding all remaining folds. This is the primary policy.
4. As a support check, attempt the same full removal with retained-only
   training. Report unsupported folds and do not silently drop them.

Compare the gain at each deletion to the full gain, separating the
change of evaluation mix and the change of fits. Also check, on full
and common deletion panels, the two opposite paths between retained
and refit training. Never subtract unrelated minima. Report minimum,
maximum, losing worlds, the intersection over deletions, a dominant
date count and aggregate counterexamples. Contrast all-case refits
across linked groups with 31 March and 1 April 2015 always held out
together, including deletion of this pair as a block. Keep equal
date weights, including within this paired holdout. This is a stress
test, not an assertion about independence.

## Which verifications could help?

At each r ask which subset of the **eight** provisionally recorded
exclusions, if confirmed, suffices to protect the sign of the margin
for all other labels and deletions. Repeat allowing one chosen label
to contradict its provisional value. A bad world is ruled out iff
more contradictions than allowed occur among the chosen indices.
Compare to verifying all eight. If those cannot suffice, also inspect
the additional S01 reading and the five unknown endpoints. For each
policy report whether the remaining gain sign can be decided without
all five. Determine minimal decisive subsets by enumerating projections.
Use the full attainable set for each policy. The fixed-fit 45-free-label
budget is a separate question. Reproduce the parent 10/13 and 11/15
budget gates and our all-date rejection as a historical control.

Stress the forecast by allowing one common step λ in (0,1] from
history towards the augmented probability, without fitting it on
held-out data. For each world and omission the absolute gain is
λ(L−λQ) with L=4 mean((H−p)(q−p)), Q=2 mean((q−p)²).
A nonpositive L rules out strict positive protection when Q≥0.
Report the best attainable worst margin over [0,1] and a checked
enclosure or a counterexample for each r on the primary panel.
This is a hindsight upper bound, not a deployed forecast.

Use a second selection/fit implementation, check all four published
panels and row-level held-out isolation and preserve negative cases.
Verify the key algebra and finite certificates with Lean. Distinguish
formal statements from assumptions on data, fitted predictions and
rounding. No reserve is consumed. No assay of biological sensitivity
or absence claim is intended. Report all assumptions, execution
commands and limitations. No public submission is authorized here.

## 26 December 2026 · implementation note before the new panels

Only the two upstream programs and our earlier fixed audit have run.
The 1 ms link supplies the extra zero at 1211. For linked folds also
test each individual date deletion, then deleting the pair, with the
surviving subset of each held-out group excluded from training. Repeat
both the aggregation-only and the complete removal challenge. Count
ties separately. Define the dominant omission for a world by its least
absolute gain among deletions, breaking ties in chronological order.
Compute both absolute and relative worst gains at λ=1. For r=0,.02
optimize the minimum **absolute threshold margin** over λ, including
the full panel. A sign decision means whether one completion passes
the entire challenge, as distinct from predicting each fold's sign.

One additional secondary question addresses a practical gap. A missing
end-of-bout label cannot ordinarily be used to train a model. Fit on the
retained cases plus just the subset of the eight for which a review
would supply labels, using the same refitting, deletion and support
rules. Test every one of the 256 subsets on all 45 evaluation cases
before omissions. Allow either no disagreements or up to one with
the eight recorded values among the reviewed cases, training and
evaluating with the corrected value. All unreviewed exclusions are
free at evaluation. Score both r values. For any fixed training set
and its labels, minimize each free case contribution at either binary
endpoint. These choices attain a bound for that particular omission.
Take the minimum across complete supported panels. Never call a subset
feasible if a required fold lacks support. Check the all-eight policy
also at linked folds, and the full 41-label training policy on ordinary
folds as a sensitivity. Report what happens with no unknown labels in
training even if this weakens the result. Subset comparisons are
audit feasibility bounds with hindsight, not new predictive evidence.

## 26 December 2026 · after the first refits, before control forecasts

The first full-deletion run leaves only 4/32 completions passing.
Training on 40 readable cases gives at most about 0.015% improvement
after removing 26 March. These results motivate a separate, exploratory
diagnostic. It cannot replace the primary rejection. Use the same
all-eight observed-only training, 32 completions, standard and linked
folds. No disagreement here. Keep the 41-label sensitivity on ordinary
folds. Refit after each whole deletion. Test the midpoint of the two
clipped forecasts alongside the original endpoints. The direct replay
already uses a midpoint internally on the original refit panels.

Can simple averaging explain a gain? Compare to (i) just the weighted
fraction of positives on training dates and (ii) the midpoint of history
and that fraction. Also replace the evaluated current shape with a
different opener's shape from its own held-out date, averaging losses
over every other opener equally (including unrecorded endpoints as
donors). Recompute the difference indicators and contrasts against
the original case's prior same-role shape. Keep history, training and
the recipient fixed. On the two singleton dates use the actual cue in
both members of this comparison, giving zero contrast. Compare actual
and replaced predictions at matching weights 1 and 1/2. Replacements
can come from the future and need not be plausible in that history.
They are diagnostic controls, never candidate online features. Test
strict gains and the 2% floor as before. If a common λ can repair the
comparison to history, report whether the controls support a specific
contribution of the correctly matched cue. Do not interpret even
unanimous success as biological replication.

For the finite decision table, check the post hoc rule suggested by
the first run. For fixed 40 S19A outcomes, in the 45-case refit the
sign after removing 2 March seems determined by 3147, the sign after
removing 26 March by 1211 and 3391 together. Test both directions,
the 2% threshold and linked groups, including all other omissions.

## 26 December 2026 · final exploratory falsifier

The rate-only control on the 40-case training set beat history by at
least 5.98% and the cue lost to that control by more than 50% after
dropping 2 March. This motivates an explicitly post hoc upper bound.
Could even the best convex mixture of the three forecasts rescue the
comparison against the training fraction? For each panel and world
allow its own weights, the same across the scored rows of that panel.
Test all three vertices, all three segment optima and any interior
stationary optimum of this concave Brier gain. Bound the minimum
possible loss by a supporting plane. Report the most obstructive
deletion even for this oracle, and whether one deletion defeats all
worlds. Check ordinary and linked 40, ordinary 41 and the matching
all-case refit, with the rate estimated on its own training folds.

To interpret wrong-shape loss, separate its mean prediction from
variance across possible donors using the quadratic loss identity.
This tests whether the gap against random mismatches survives
averaging over those mismatches. No further model selection or
external testing. These additions are stress tests only.

## 26 December 2026 · crosswalk provenance, after the analyses

Since fixing the alternate reading removes every successful world,
check its exact provenance before reporting. The parent already
[reports](../dialogue-seven-forecast/opener-crosswalk.md) the S01
successor linking from 1211 to 1212 across a group boundary, about
23 seconds later. Reopen the two pinned annotation files, test mutual
uniqueness of each of these links by deployment, count, onset and
all gaps within 0.5, 1 and 2 ms, and inspect the immediate S01 row
within its recording and the S19A group keys. Use decimal times.
Do not use this to change the target definition or assign any of the
five primary unknowns. No new outcome modeling.

## 26 December 2026 · review checks

[The review](https://github.com/DenisSergeevitch/whales2human/pull/3263#pullrequestreview-6513253805)
followed the 4/32 and 0/16 results. The code already used the opener
onset as the history clock. We clarified the wording above. These
additional checks use the same dates and are exploratory.

* With the 40 recorded outcomes fixed, pair completions differing
  only at 1211. Check both assignments, agreement of the other four
  unknowns, and the number of changed all-panel decisions. Compare
  the least relative gain within each completion. As a separate check,
  remove the entire 1211 window from fitting, scaling and scoring,
  keeping the other windows and their original features. Reweight
  the remaining cases within each date. Enumerate all 16 completions
  again with the ordinary folds and with the linked pair. Test the
  full panel and all applicable deletions in both schemes.
* As a diagnostic for the ambiguous wording, move only the three
  history lags and the two ten-second counts to the issue time.
  Keep the prefix, inter-coda gap, eligibility and response target
  fixed. Compare the 32 decisions with the onset calculation after
  full refits. This is a different feature specification.
* For the readable-only fits without 26 March, measure how much
  weight belongs to dates with no alternative cue. Remove those
  dates from scoring alone, renormalize the remaining date means
  and compare the actual cue with both the random donor loss and
  the loss at the mean donor prediction. Keep all training sets fixed.
  This restriction tests the cost of including automatic ties.

Retain the same two-class loss, clipping, support checks and strict
2% floor. All changes of the evaluation set change the population
of windows being described. None establishes a missing response.
