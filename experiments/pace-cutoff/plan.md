# Did the next ten seconds help measure the previous ten?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-1171](../../theories/current/side-by-side.md) in the
[movement and hunting guide](../../theories/current/listener-summary.md).

Closest is [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171)
on exactly its three scored Hawaiian encounters. If deleting all clicks from
the forecast boundary onward changes the two past pace measurements of A
or B in most of its scored rows, the reported forecast used hindsight even
if the verdict survives. [#2574](../../theories/failed/hawaii-neighbour.md)
measured spread on these encounters. Here the target is pace itself.

I have read the original scores (7,492 rows, −0.02% saved), plans, tracker,
first three table lines and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No prefix counts or new scores seen. No new requests or reservations.
This can settle whether the published predictors were available, not
whether a listener responds or any stage passes.

## Sample and clock

Use only @lemonleks's [tracks](../beat-pace-trains.txt) at a2aac97bd,
SHA-256 50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398
([prior check](../hawaii-neighbour/plan.md)). NOAA PIFSC [S08](../../SOURCES.md#s08-hawaiian-array),
HICEAS 2017, annotated for DCLDE 2022. Each line gives date, local ID, first
time and successive gaps in 10 µs ticks. After the bar read starting bin and
signed array delays in 50 ns units, skipping dashes. No further repeat removal.
Seconds from the table origin, one array clock, no offsets. UTC groups from
[the original plan](../beat-pace-plan.md), all views and adjacent excerpts
of each encounter bound together, leave one out to score, train on the other two.

| Date | Start | Detection IDs | Minutes |
| --- | --- | --- | ---: |
| 2017-07-16 | 03:30 | 53 | 117 |
| 2017-09-18 | 19:06 | 287, 291 | 270 |
| 2017-10-28 | 17:38 | 264, 266 | 277 |

No July 31 development day or other recordings. These are archived
directional tracks from a 50 kHz analysis, already filtered for track
length (18 clicks before repeat removal) and measurable windows or pace.
The audit conditions on that archive. It cannot restore discarded tracks,
prove two whales, resolve missed peaks, drift, masking, direct paths or
travel to B. Different array delays support distinct directions independently
of tempo. A shared hunting state, echoes or the common detector could
mimic following. No identified recipient or arrival order is scored.

## Reconstruct the parent before testing

Follow [beat_pace.py](../beat_pace.py) at a2aac97bd (SHA-256
363c023e7faef3ca5395d737f7b236d013075a0435b137c66e42f0040afcb9a2).
Use cumulative ticks divided by 100000 as double seconds. For each gap,
take the median m of it and up to five gaps each side, clipped at track
ends. Keep if 0.3 < m < 2 seconds and abs(gap/m − 1) < 0.25. Pace P in
bin j = [10j,10j+10) is log (natural) median of at least five kept gaps
**starting** in it. Medians average the central pair for even counts.
D(j) = P(j) − P(j−1). Missing inputs abstain.

At t = 10(j+1), use every ordered pair of distinct simultaneous tracks A,B
with P for both in j−1,j and absolute D(j) ≤ 0.3 on each. Require absolute
mean signed A minus B delay across these two bins ≥ 0.5 ms, using bins
with both directions (none fails). Veto copies if any run of 12 consecutive
gaps aligned at any index shift −25 through 25 over the tracks has at
least ten differences below 1.5 ms in absolute value. Require B's P(j+1)
and |D_B(j+1)| ≤ 0.3 for scoring. Reproduce the full-table count per date
(1971,1598,3923) and row-weighted gain rounded to four decimals (−0.0002)
or resolve discrepancies before interpreting.

Predict D_B(j+1) by ordinary least squares on B's D(j), P(j) versus
the same plus A's D(j), P(j). Parent subtracts each date's own column
means including test outcomes, fits without intercept. Gain per date =
1 − expanded sum squared error / baseline sum squared error.

## Remove hindsight

Primary audit numerator among parent rows: at least one of the four
P values changes by >1e−10 log units or vanishes after rebuilding both
bins from clicks strictly before t. Test >50% pooled and on each date,
otherwise reject that prediction. Also count changes from dropping
unfinished gaps alone (keep original regularity flags), then the further
changes from recomputing m. Record lost eligibility and distinct B times.
Independently recount the primary fraction from the table. Insert a click
at t and remove later marks to check that prefix features stay fixed.

Separately rebuild all prefix opportunities, including new ones. Require
at least 18 retained clicks before t on each track and run the same copy
screen on prefixes only. Use both past bins computed at t. Keep all other
history and direction gates. Count missing B follow-up and jumps separately
by sign of A's D (negative vs rest). Score B's P(j+1) from clicks strictly
before t+10, minus its frozen P(j), same 0.3 jump gate. Absence of a score
says nothing about silence.

Repeat both fits with intercept and no date centering. Also add to both
models the number of tracks with a measurable prefix P(j) at t, B's
signed delay change in ms over the two bins and the absolute mean delay
separation in ms. Both directions must be present in both bins for these
models. This controls observed activity and angular motion, not prey or
true depth. Repeat that comparison where A also has P(j−2) at t with
|D_A(j−1)| ≤ 0.3, replacing A's two added terms with their one-bin older
values as a timing control on precisely the same rows.

For a positive timing lead require positive equal-date mean gain over
both prefix baselines, positive contextual gain on all dates and a larger
equal-date contextual gain than the older cue on common rows. Otherwise
retire this forecast on this table. Empty dates or singular fits leave
the affected comparison unresolved. Show each date, row and equal-date
averages and range deleting one test date with fits fixed. Three reused
encounters cannot support a population exclusion (even three independent
fair signs all positive have probability 1/8). No absent response claim.
Print misses and worst extra loss by date, with an option for every row.

Replay from root with Python 3.11+ and NumPy 2.3.5:
`python3 -I experiments/pace-cutoff/score.py` and
`python3 -I experiments/pace-cutoff/check.py`.

### 26 December, implementation details before scoring

[T-1171 audit #3363](https://github.com/DenisSergeevitch/whales2human/pull/3363).
A candidate bin has at least one click on each track in j (necessary
for both measures). The scene count includes B and A, with no length or
change gate on this count. Compare all four measurements per row, counting
two missing values as unchanged in the intermediate comparison. A miss
means strictly greater squared error with A. Check each prefix pace against
replacing the suffix by marks at the boundary and half a second later.
