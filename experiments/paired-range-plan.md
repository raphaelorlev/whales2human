# Does a stretched ending predict a narrower depth range?

26 December 2026 · @loglapa with Codex · exploratory

On the same three Dominica dates as [#3336](https://github.com/DenisSergeevitch/whales2human/pull/3336),
reduced vertical activity predicts a narrower band of depths even if
a turn makes net displacement small. Test the span of five one-second
medians, including internal extremes, against proportional contraction
without sound. A separate endpoint diagnostic measures how often this
actually changes the target. Start the baseline before the first click
to avoid including any immediate movement during the call. See the
[listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Previous outcomes including signed displacements known. No range
scores seen. No fitting or holdout. Group S01, S19A, sensor and excerpt
views by date. Even three positive dates give only 1/8 one-sided.
Per-case absolute loss gain is bounded by the forecast difference.
Plant each forecast as truth before scoring and check both extremes.
This can challenge a specific forecast on reused data only.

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

## Decision and controls

Use complete 50-tick windows, including zero motion. Before the first
B click use the 50 ticks ending at ceil(10 × B start) − 1 for x
and the preceding 50 for w. At t = floor(10 × (B end + 1 s))
forecast y over t+1 through t+50. For each window split into five
consecutive tens. Range = max minus min of their medians, metres.
Keep the earliest eligible t per B tag and then t at least 50 ticks
after last kept, ties by B line. No previous call needed. Verify
past-only features with depth truncated at decision. Log subsequent
B marks starting within (t,t+50] after scoring. No prospective claim.

Baseline x. Predict .75x on stretch else x. A quarter reduction
scales with prior activity, avoiding an arbitrary reversal for slow
whales. Compare always .75x, .75x only without stretch, 1.25x on
stretch, stretch rotated forward one kept call per tag with wrap,
and the range ending at t (recent movement). Also score w predicting
x with the same flag as a pre-call control. Average absolute errors
within date then equally across dates. Gain = baseline minus primary.
Report equal-call mean too. List exclusions, lines, times, flags,
ranges, forecasts, errors, wins/ties/losses, tags, dates, descriptive
one-sided date sign flips ≥ observed, and omit each call and date
without refilling. Rerun separately with means, t ±5 ticks, .1 s
link tolerance, factors .5 and .9, spacing 100 and 0 ticks, and
absolute last minus first median throughout instead of span. Report
membership, gains and count future spans exceeding endpoint by >1e-10.

Require three dates with ≥2 cases each, both flags on ≥2 dates and
≥10 per flag overall else insufficient. Retire if primary fails to
beat baseline, always, opposite or recent. Candidate only if gain ≥5%
of baseline error, above pre-call gain, beating rotated and expansion,
positive on each date, every deletion and rerun except endpoint
diagnostic. Otherwise inconclusive. No tuning. Independently check.
Replay with python3 -I experiments/paired_range.py "$D". Seek unused
paired dives with continuous sound, synced depth, verified callers
and arrivals and both endings for confirmation.
