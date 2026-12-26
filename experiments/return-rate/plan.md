# T-642 · Does the particular return beat the recent return rate?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit

[The closest result](../../theories/current/expected-turn.md) used these same
ten Dominica dates and lost on the 67 later marked slots despite a small
overall gain. If the particular return matters, the observed mark should
beat a running estimate for the same voice on later dates and its placement
should help even within short stretches with the same number of marks.

The rival is persistence of activity or annotation within an exchange.
A run of marks may identify such a stretch without saying which slot will
precede a quieter movement. T-642 tried a constant training frequency on
marked slots. [#2669](../posture-audit/README.md) reversed the small overall
saving after posture repair. [#3131](https://github.com/DenisSergeevitch/whales2human/pull/3131)
compares clocks for marked returns. Here the denominator includes unmarked
slots and the comparator updates before the current band. I read these
outcomes and the [movement guide](../../theories/current/listener-summary.md)
before this plan. No new or reserved sample. This checks what information
a forecast uses. Three spent later dates cannot establish a listener check
or exclude a response of any size. Even three independent fair signs all
positive would have one-sided probability 1/8. No interpretation of absence.

## Frozen reconstruction

Rebuild [T-642](../expected-turn-plan.md) with its
[scorer](../expected_turn.py) at a2aac97bd. Use SHA-256 verified
[S19A](../../SOURCES.md#s19a-retagged-deployment) retag.csv at aab40e2
and [S06](../../SOURCES.md#s06-depth-and-posture) v2 files in
[motion.tsv](../lead-runs/motion.tsv). One 10 Hz tag per date.
Other tags, S01 and reannotations of these dates add no observations.

* Train together on 2014-04-16 106a, 04-24 114b, 04-29 119a and
  2015-03-02 061b, 03-19 078a, 03-26 085a, 03-31 090a.
  Describe development by holding each date out, holding 078a/085a
  together (same wearer). Apply the full fit to 2015-04-07 097a,
  04-10 100b and 2016-04-12 103a. No cross-animal inference.
* B wears the tag. A is one local Whale > 1, Focal 0, IDN 0 in a REC.
  Sort by TsTo and file line. Consecutive A starts u,v with 2 ≤ v−u ≤ 8 s
  project t = 2v−u. At d = t+0.6 s mark 1 for an A start in [t−0.6,d],
  0 otherwise. Skip any earlier restart after v or multiple in band.
  Skip if any anchor or return onset has another row's click within 5 ms
  inclusive by d, using all rows on B and cumulative gaps up to the
  smaller of nClicks and 41 clicks. Zero says nothing about silence.
  Labels are retrospective. Same tag arrival clock, no travel correction,
  offset or drift applied. No independent direct path, assignment or hearing.
* Process by t then v line. At i = floor(10t) require finite pressure,
  heading, pitch, roll on [i−200,i+40], index zero at sample one.
  Exclude last 600 samples and indices ≥10 times (release−30 s), releases
  30655, 23390, 33470, 26830, 35600, 34260 s respectively on the first
  six tags above. Skip t less than 2 s after last kept t on B.
  This replicates historical coverage, without certifying attachment.
* Predict log(1 + degrees/s) for the rotation path from i+20 to i+40,
  sum of 20 shortest 3D steps (intrinsic ZYX heading, negative pitch,
  roll) divided by two seconds. History has five such consecutive rates
  ending at i+6, depth and pitch there, depth changes per second over
  2 and 10 s, v−u, wearer and nonwearer onset counts on the tag in
  [t−20.6,t−0.6) and time since last wearer onset at that right edge,
  20 if missing. Compare history alone H and history plus mark M.
  Ridge, training column means and population SDs (1 for zero SD),
  unpenalized intercept, per-slot mean squared loss + 0.05 times sum
  of squared standardized slopes. Use released angles first.

## New comparison

For each slot, replace only the test mark in M with
(sum of preceding marks + training-slot mark fraction)/(preceding count + 1)
to get R. Use kept slots of the same tag, REC and role with decision in
[d−20,d), the parent's history length, one pseudo-observation to define
the empty history. Prior decisions precede this band by spacing. Verify
that prior eligibility needs no unseen follow-up by repeating selection
with coverage only through decision and comparing keys. Use those
decision-only keys to build R even if the historical list differs.
Report discrepancies separately. The historical score retains its
follow-up screen. Never update on
test outcomes. Verify invariance to current and future marks in the rate.

Primary score is later mean of date means of squared error R minus M,
positive favors M. Require positive savings against R and H and on
marked slots against R (equal date weights), and positive R−M after
each date deletion. Any failure rejects that prediction. Fewer than two
later dates with both classes is inconclusive. Report development, date
breakdown, wins, misses, no-history cases and deletion range.

For an offline timing check split each tag/REC/role into consecutive
20 s bins anchored at its first kept decision, left closed. Hold all
fits fixed. Compare M to the exact mean loss over all cyclic shifts of
marks in each bin, including zero. Equivalently average the two possible
losses at each slot weighted by bin frequency. Split that average into
loss with the bin fraction substituted and the added variance of a binary
update. Pure bins offer no contrast. This uses later marks only to
diagnose placement. It neither models feasible call sequences nor yields
a randomization p-value. Require a positive placement saving on both
panels for a timing interpretation, unresolved if no mixed bins.

For clock sensitivity move sensor indices by −1 and +1 sample for
all motion features and targets, reselect and refit. This tests indexing,
without bounding the physical delay. Recompute with the parent's lead_y and lead_x (target i−26 to i−6,
motion cutoff i−40, acoustic history ending t−5.2) as an offline
pre-band check. A later-panel R−M as large there weakens specificity.
Repeat the future comparison with [whole+cut](../posture-audit/turned.py)
as in #2669, excluding windows across repaired posture jumps, and with
[tools/s06.py](../../tools/s06.md) faults,end,compass (accelerometer)
separately. Do not promote a sensitivity over the original score. Keep the original history and future coverage
screens in each sensitivity with lengths measured after repair. If a
date lacks marked slots give that subset as unavailable.
Check the primary rows independently with the parent's quaternion
reconstruction and augmented least squares, then directly rotate each bin.
Report all slot errors by command, with no source tables in Git.

From root with the [T-642 inputs and environment](../README.md#expected-returns-and-turning):

```sh
python3 -I experiments/return-rate/audit.py "$D"
```
