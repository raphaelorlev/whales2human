# Does a stretched current ending improve a single movement forecast?

26 December 2026 · @loglapa with Codex · exploratory forecast audit

In [#2989](https://github.com/DenisSergeevitch/whales2human/pull/2989)
adjusting for the current ending ranked losses better than adjusting
for the previous ending. One call could affect 18 comparisons. Now
give each retained call one signed forecast and disjoint target ticks
within B. If a stretched ending anticipates braking, subtracting
10 cm in B's direction should improve the forecast even after
extrapolating half the current velocity change. This damped trend
allows persistent slowdown without assuming it continues in full.
Natural coasting and ordinary regression toward zero are rivals.
See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Prior movement outcomes and ranking results known. No new absolute
scores seen. No training, reservation or holdout. Group all S01,
S19A, excerpts and simultaneous views by date. Three date signs give
at best 1/8 one-sided or 1/4 after dropping one. Each changed forecast
can save at most 10 cm. Report that bound times the date-weighted
flag fraction. This can resolve the incremental error ranking on
reused cases, not exclude a response or pass a translation check.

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
Issue at t = floor(10 × (B end + 1 s)). Displacement is last minus
first one-second median depth over 50 ticks ending inclusively at
t−100, t−50, t and t+50 (w,b,c,y). Exclude incomplete windows and
zero b or c.

## Frozen forecasts

Include first and isolated calls. Sort eligible calls by issue tick
then B line within B tag. Keep the first, then the next with t at
least 50 ticks beyond the last kept t. Never reuse a case. Record
later B starts in (t,t+50] after scoring. Other calls can intervene.
Sensor eligibility is retrospective. Check history truncation at
t. Use positive down. Predict y with trend H=c+.5(c−b). Primary
H−.10 sign(c) when the current fourth gap exceeds the third, else H.
The correction may cross zero. Compare H, persistence c, the same
adjustment always, only without stretch, reversed on stretch and
cyclically shifting flags forward one retained call within B tag
(wrap last to first, retrospective diagnostic). Earlier control
substitutes (w,b,c) for (b,c,y) using the same label. It includes
the call in its target.

Score absolute error in metres equally by call within date, then
equally by date. Gain = H error minus primary error. Report every
exclusion, lines, times, histories, flags, forecasts, targets, errors,
wins/ties/losses, later starts, tags, dates and pooled scores. Omit
each date and each retained case without refilling. Report descriptive
one-sided date sign flips at least the observed gain. Rebuild separately
with means, t ±5 ticks, .10 s clock tolerance, .05 and .20 m steps,
trend multipliers 0 and 1, spacing 100 ticks, and all eligible calls
without thinning. Report membership changes and gains.

Require three dates with ≥2 cases each, ≥10 calls per flag class
overall and both classes on at least two dates else insufficient.
Retire if gain ≤0 or primary fails to beat persistence, always or
opposite-class adjustment. Candidate only with ≥5% gain relative
to H, beating reversed and shifted forecasts, gain above earlier
gain and positive by date, every deletion and rerun. Otherwise
inconclusive. No tuning. Independent arithmetic check. Confirm only
on unused paired dives with both endings, continuous sound, synced
depth and verified callers and arrivals. Replay with
python3 -I experiments/paired_once.py "$D".

## Planted check before scoring

On main retained histories replace targets by H, then by the primary
forecast. Require gains exactly minus and plus the bound respectively
within 1e-10 m. Also report gains for the observed targets shifted
by −.10 and −.20 m times sign(c) only on stretched calls, leaving
histories untouched. Apply shifts to outcomes, never recompute
eligibility. These are score sensitivity checks on the same windows,
not new trials or a power estimate. No decision change.
