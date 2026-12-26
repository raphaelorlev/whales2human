# How large can the shortest-hunt tail be with shared dates?

25 Dec 2026 UTC · @GusevV1987 with OpenAI Codex. Exploratory arithmetic
note for [the corrected count](../companion-stop/review.md#which-stops-share-a-dive)
from [#2896](https://github.com/DenisSergeevitch/whales2human/pull/2896).
All dates and original outcomes known. The gap band and the count were
chosen after scoring. This note asks only how much **one** assumption,
drawing listener hunts separately within the same date, could matter.
Do not compare the bound to a significance threshold. Omit the draft
cross-date extension and keep independent dates throughout.

Use the exact seven development dates, 17 tags, field assignments, ordered
pairs, clock groups and corrections, age, coverage and exclusions of the
[recorded plan](../hunt-design/plan.md#inputs-and-units) through
Reconstruction steps 1 to 4, primary settings only, and its
[seven pins](../hunt-design/pins.tsv) at ee59280af1c190122f87091698b5d2a4e1d1e55e.
S429C, T. A. Marques and field teams, [terms and source](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
No new split, fit, shuffle, controls from other dates or new source records.
At tagged A's last listed usual click at depth, compare another tag B's
current hunt duration through B's last listed usual click with durations
still eligible at that age. Endpoints require later gaps. No live issue,
fixed horizon, travel correction, independent source or arrival check,
continuous coverage guarantee or claim that either animal actually stopped.

Use only starts 180 to strictly under 900 seconds apart and true order.
For each stop require the actual B hunt and at least one other on the
same B tag. Include the actual and score every eligible hunt one for
a minimum duration (including ties), else zero, before intersecting.
For repeated stops on a B hunt restrict to candidates qualifying at all its
retained ages and sum their hit scores. Choose each candidate with equal
chance. Stop if any total exceeds one, if stops / B hunts / actual hits by
date differ from 3/2/2, 1/1/1, 1/1/1, 2/2/1, 2/2/1, 1/1/1, 2/2/0 in
plan order, or if independent choices fail to give exactly 46,112 of
7,560,000 combinations with at least seven hits. Our reconstruction
uses no minimum reference pool of external hunts. These gates compare
with the published sample, without claiming a check of the external pool.

Keep every resulting single-hunt hit probability fixed. For paired groups
on one date with probabilities p and q let the chance t of both hitting
range from max(0,p+q−1) to min(p,q). Then the chances of zero, one, two
are 1−p−q+t, p+q−2t, t. Single hunts stay Bernoulli. Enumerate every
endpoint combination, multiply distributions across dates and report the
largest exact probability of seven or more and one attaining combination
(low before high, dates in order). Expect the maximum to exceed the
independent reference. This is sharp over hit patterns only. Schedules,
especially when the same whale supplies two hunts, may rule some out.
A common feeding schedule could explain alignment, and fixing the next
start can invalidate the **individual** probabilities. This calculation
cannot check those probabilities, selection, or an effect of sound.

## Arithmetic note after the check

Keeping the eleven individual chances and independent dates, any
dependence within a date gives **at most 2,707 / 100,800 (2.69%)**
for seven hits, against 0.61% drawing separately. The tail is linear in
each paired probability with the rest fixed, so one of the 16 corners
maximizes it. The maximum takes the higher endpoint on all four dates.
Three pairs come from one tag each, so that pattern need not be physically
possible. The individual chances may themselves be wrong when the next
start is fixed. Neither calculation addresses the post-score selection.

Run `python3 -IB experiments/hunt-dependence/bound.py INPUT` with
[the pinned inputs](../hunt-design/pins.tsv) in one directory or use
the reference clall.txt. Python 3.12 and NumPy 1.26.4. Each dated row
prints B tag suffix and number hitting over number eligible per group.
The two readers agree on all 11 and on all tails. Claude Code challenged
the scope and a separate Claude Code run checked the bound blind, using a
Grok reconstruction of the same dates. The first local run expected two
fields from a four-field reader and stopped before any hit was counted.
