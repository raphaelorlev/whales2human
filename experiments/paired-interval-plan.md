# Does a stretched ending warn that the next movement is harder to predict?

26 December 2026 · @loglapa with Codex · exploratory forecast

On the three Dominica dates shared with [T-2667](../theories/failed/paired-surprise.md)
and [#3346](https://github.com/DenisSergeevitch/whales2human/pull/3346),
a useful warning of unusually large errors should justify wider
prediction intervals selectively, even if it fails to predict the
typical change in pace or the span of depths. Test whether a longer
last gap improves a central 80% interval around recent movement more
than blanket widening. See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Previous displacements and ranges known. No new interval scores seen.
Group S01, S19A, overlapping dates and sensor views by date. No fitting,
holdout or calibration. Three dates give at best 1/8 one-sided.
Each 10 cm expansion can cost .20 or save up to .80 score units.
Plant the centre then an outcome .30 m beyond the upper baseline
limit before scoring. Check both extremes on each changed prediction
and zero gain otherwise. This audit tests a warning rule, not absence
of a response.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a. Require both
tags agree on fourth gap strictly longer than third (tie false).

## Frozen interval rule

Issue at t = floor(10 × (B end + 1 s)). Use signed depth change,
positive down, last minus first one-second median in complete 50-tick
windows ending inclusively at t−100, t−50, t, t+50 (w,b,c,y).
Include zeros. Within B tag keep earliest eligible t then t at least
50 ticks beyond last kept, ties by B line. Check history truncated at t.
After scoring list B starts in (t,t+50]. No previous call required.

Predict y centred on c. Baseline radius r = max(.10, abs(c−b))
uses the last error with a 10 cm floor. Increase radius by .10 m
when gap four exceeds gap three. Controls add .10 always, only
without stretch, or after rotating flags forward one kept call within
B tag (wrap last to first, diagnostic only). Also compare fixed .10 m
radius and a motion-only warning adding .10 if abs(c−b)>abs(b−w).
Earlier diagnostic predicts c using w,b in place of b,c with the
same label and includes the call in the target.

For radius h use interval score 2h + 10 max(0, abs(y−c)−h).
Lower is better. Report coverage (inclusive), width and score by
model, equal calls within date then equal dates, also equal calls.
Gain = baseline minus primary. List exclusions, times, lines, cases,
flags, histories, forecasts, scores, targets, wins/ties/losses,
tags, dates, descriptive one-sided date sign flips ≥ observed,
omit each date and each call without refilling. Separately rerun
with means, t ±5 ticks, .10 s clock tolerance, expansion .05 and
.20 (all additions), baseline floor .05 and .20, spacing 100 and 0
ticks. List membership changes and gains.

Require three dates with ≥2 calls each, both classes on ≥2 dates
and ≥10 each overall else insufficient. Retire if primary fails to
beat baseline, always, opposite, or motion warning. Candidate only
if gain ≥5% of baseline score, beats earlier gain, rotated and fixed
scores, with positive gain each date, deletion and rerun. Otherwise
inconclusive. No tuning. Independent arithmetic check. Replay with
python3 -I experiments/paired_interval.py "$D". Confirm only on
unused paired dives with both endings, continuous audio, synchronized
depth, verified callers and arrivals.
