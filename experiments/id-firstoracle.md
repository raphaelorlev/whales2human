# Perfect scores could complete 465 original and 427 repeat two-seed blocks

[Plan](id-firstoracle-plan.md) · [Code](id_firstoracle.py) · [Dates and omissions](id-firstoracle.csv)

**The majority prediction failed on the original panel.** Among five-mark
blocks that Weight missed, 375/757 (49.54%) original and 1,025/1,409
(72.75%) repeat blocks would still fail with ideal scores. In 276 and 796
of those impossible blocks, Weight already erred **before** the barrier.
Counting only ineligible first errors therefore misses most barriers.

| Two initial seeds | Blocks | Weight perfect | Ceiling | Target blocked | Rival alone blocked |
|---|---:|---:|---:|---:|---:|
| Original | 840 | 83 | 465 | 154 | 221 |
| Extra BLE | 1,452 | 43 | 427 | 716 | 309 |
| Original after exclusions | 801 | 77 | 436 | 153 | 212 |
| Extra BLE after exclusions | 971 | 34 | 308 | 413 | 250 |

The [#1584 oracle](id-many.md#five-step-feedback) still used Weight scores.
Here, on every perfect prefix the required updates are unique.
An unseeded mark can always be withheld. For a seeded mark both tracks
need two previous marks each aged 50–2,500 ms inclusive. If this fails,
no continuation can be perfect. Otherwise give the required track
probability above .95 and refresh it. This proves an upper bound under
the original gates, with no claim that a real scorer can reach it.

Of 465 and 427 feasible blocks, 86 and 61 require at least one correct
abstention. Weight completed 28 and nine of these. None consists only
of abstentions. Across all prefixes up to the first barrier, 29 and 17
holds are forced by too few candidates, while 141 and 98 are optional
under the gate but required by truth. Later marks are outside this count.

After the [#3168 exclusions](id-seedaudit.md), the blocked share of
misses is 50.41% original and 70.76% repeat. Dropping each remaining
date gives 47.50–52.89% and 51.34–75.46% respectively. SAV retains
146 feasible blocks out of 300, yet Weight completes zero. After seeing the totals, we split the feasible misses by their
[first error](id-firstfail.md). A withheld assignment came first in
381 of 382 feasible original misses and 380 of 384 feasible repeat misses.
The remaining one and four began with an erroneous assignment.
These are the feasible_hold_error and feasible_issue_error columns.
Feasibility uses future labels and cannot serve as a decision rule. These are reused offline
directional tracks, with no independent caller or listener labels.

## Replay

Use the [local block replay](id-seedmask.md) and its ADEON caches
([SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
[SAON](../SOURCES.md#saon-adeon-onsets)). Only Python and NumPy are needed
once those files exist.

```sh
python3 -IB experiments/id_firstoracle.py ../inputs
```

The script verifies input hashes and reconstructs initial histories
from cached track labels. A separate local check took the two IDs from
the cached query and looked back for each ID's two latest marks at each
seeded step. All 20 date ceilings matched. In the CSV, blocked_pct uses
incomplete blocks as denominator, earlier_error counts blocked blocks
with an earlier Weight miss, and forced_hold and optional_hold count
marks. The other outcome columns count blocks.
