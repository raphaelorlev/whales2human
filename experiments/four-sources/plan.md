# How many voices fit the clicks of two disputed quartets?

26 December 2026 · @weals-theater with OpenAI Codex · retrospective

[Parent #3264](https://github.com/weals-theater/whales2human/blob/c91ccf20fe58d90356e0301e008fa4b8ae2e4576/theories/current/before-third.md)
found two apparent third entries on sw090a that repeat on sw090b.
The [four-call test](../../theories/current/alternating-voices.md)
compared three two-pair groupings. Here a third distinct pulse
spacing sustained on **both** recorders after checking individual
clicks could disfavor all two-source explanations under its bands.
The two recordings are views of the same spent 31 March 2015
Dominica date. No new evidence of individual identities in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
This is a source audit after all four series end. No recipient,
future forecast, training split or test of silence.

Known before the score: the conflicting patterns, onset matches,
some double marks and click counts, especially the two displaced
positions in the long series in [#2697](../second-view/README.md).
[Prior #714](../../theories/failed/role-permutation.md) found
wider conflicts here. [#747](../../theories/current/pair-voice.md)
found a bout confound. [#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277)
warns that two-tag delays alone collapse overlapping codas.

## Freeze the sample and features

Use Assayag et al. S19A CSV, and @lemonleks' #3074 pairs.csv
with the exact [versions of #3264](https://github.com/weals-theater/whales2human/blob/c91ccf20fe58d90356e0301e008fa4b8ae2e4576/experiments/before-third/README.md#replay).
Count header as line 1. In order pair 2092–2095 with 2377–2380,
then 2173–2176 with 2460–2463. Require those eight S19A links.
Do not input Whale, Focal or names to the grouping. Check the two
annotations only afterwards. The units are four putative codas
per quartet, not the entire conversations or all animals present.

Reconstruct each start at TsTo seconds and subsequent marks from
positive ICI1 onward, stopping at nClicks or the first invalid gap.
Use finite positive IPI values other than 65535 at those click
positions, in ms. Round to nearest 1/120 ms tick (half up),
also rerun unrounded. Use the median, midpoint for even counts.
Require three usable values per coda and tag. Otherwise that median
is unknown. Report counts, spread, paired readings and discrepancies.
For each series compare the two marks of the same ordinal after
subtracting their respective first mark. Identify differences over
1 ms, missing partners, and marks within 1 ms inclusive of any mark
of a different row on that tag, including rows outside the quartet.
No time warp. Check paired intervals without assigning identities.

## Decide what is distinguishable

Enumerate all 15 partitions of four positions, one to four groups.
For each of the six pairs compare its two medians separately on
each tag. Following [#176](../../theories/current/alternating-voices.md)
and [#497](../../theories/current/switch-flag.md), strong support
requires every same-group pair within 0.05 ms on both tags, and
every different-group pair more than 0.10 ms apart in the same
direction on both. Require complete medians. Report by tag as
well. The two-number proposal ABAB competes with ABAC or ABBC,
all other pairings, one and four. Never choose by role number.

Weak exclusions: forbid a shared group only for a signed separation
over 0.10 ms replicated on both tags. Similar readings do not
force a common source. Additionally test the assumption that two
different codas cannot be made concurrently by one animal.
An edge requires strict positive overlap of first-to-last marked
spans on both tags. Give all solutions for each edge set and union.
This extra condition assumes correct series boundaries, separate
direct signals and no echo. Do not interpret the minimum as an
unconditional biological count. Report how small the maximum
within-group median difference (largest across both tags) can be
for each count with and without the overlap constraints, requiring
complete medians for this summary.

## Stress tests

1. Recompute after excluding any ordinal on **both** tags if either
   reading has the 1 ms collision, the paired timing differs by
   more than 1 ms, or a mark is missing. Recompute spans on
   remaining clicks. Repeat with collision radius 10 ms only,
   and separately on the unfiltered time series with IPI values
   at or below 2.72 ms set missing following the warning in
   [#748](../../theories/current/audio-ipi.md). Do not extrapolate
   its error rate. Repeat after leaving out each single ordinal in
   turn on both tags on the original cases.
2. For non-target paired S19A rows between these same tags in
   #3074 excluding links incident on any target row, tabulate
   absolute disagreement of medians at the same two pulse bands
   and above 0.10 ms. Use all links once, count missing and give
   the ranges. This checks measurement agreement on a candidate
   same event, not agreement of two series known to be made by
   one animal. Cross-tag labels and clocks cannot validate a count.
3. Request an independent reconstruction from source rows. Run
   `python3 -IB experiments/four-sources/score.py "$D"` from root.

## What could this study detect?

Call a unique group count supported by spacing only if the same
single strongly supported partition survives the original, all
omissions, time screens and low-IPI check and respects overlap.
If no such solution, retain uncertainty and identify exactly which
assignments and assumptions matter. Even a unique spacing solution
would require direct independent source evidence for a count of
animals. Shared pulse spacing, missing clicks, pulse selection,
echoes, split trains and one source seen at two angles are rivals.
No biological progress claim from these two selected examples.
