# The sound override never changed a decision when the query had a separate minute file

[Plan](id-bandcopy-soundreuse-plan.md) · [Code](id_bandcopy_soundreuse.py) · [Overlap counts](id-bandcopy-sound-reuse-audit.csv) · [Components](id-bandcopy-sound-reuse-members.csv) · [Date and omission tables](id-bandcopy-sound-reuse-results.csv)

All nine recovered turns on the original panel also occur on the [fixed panel](id-bandcopy-sound.md). These are reused observations. One recovery on July 16 had overlapping preprocessing windows within its triple. The remaining eight survive that exclusion. All eight shared a minute file with the latest reference. The override never changed the latest choice on the separate-file subset, with only seven original and three fixed turns there. Minute sharing, short elapsed time and recording conditions remain confounded.

## How much is repeated?

The [#3137 extractor](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/pieces.py) processes 50 ms per click before selecting a shorter pulse. Using nominal sample indices within file and receiver, no two distinct calls in either panel had marks within 2 ms, including exact matches. Their full preprocessing slices could still intersect. This tests opportunity for input reuse. The derived tables cannot confirm a shared physical impulse.

| Panel | Triples with internal slice overlap | Pairs of triples sharing a call | Pairs with slice overlap between distinct calls | Pairs with any slice overlap | Triples involved |
|---|---:|---:|---:|---:|---:|
| Original 240 | 5 | 427 | 31 | 437 | 224 |
| Fixed 121 | 3 | 132 | 20 | 139 | 103 |

Pair categories overlap. Removing internal overlaps left 235 and 118 triples. Whole calls reused across triples account for most links. Connected components join triples through any common preprocessing samples. The balanced gain averages the change in correctness equally over triples per component, components per date and dates. Wins and losses below are raw counts against always choosing the latest. Switching requires a sound lead above 1.5 for the older reference.

| Sample after removal | Triples | Dates | Components | Wins / losses | Balanced gain, pp |
|---|---:|---:|---:|---:|---:|
| Original | 235 | 7 | 55 | 8 / 4 | +1.19 |
| Earliest per component | 55 | 7 | 55 | 2 / 0 | +1.55 |
| Isolated only | 16 | 5 | 16 | 0 / 0 | 0 |
| Query shares file | 182 | 7 | 58 | 8 / 4 | +1.31 |
| Query separate | 53 | 6 | 38 | 0 / 0 | 0 |
| Fixed | 118 | 7 | 46 | 8 / 1 | +4.36 |
| Earliest per component | 46 | 7 | 46 | 4 / 0 | +4.10 |
| Isolated only | 18 | 6 | 18 | 1 / 0 | +5.56 |
| Query shares file | 99 | 7 | 47 | 8 / 1 | +4.89 |
| Query separate | 19 | 5 | 18 | 0 / 0 | 0 |

Regrouping within each subset can split components. Omitting one date at a time left +0.45 to +1.39 pp on the original and +2.84 to +5.08 pp on fixed triples. Grouping by any common minute file gave 43 and 38 components and +1.71 and +4.88 pp. Even disjoint windows can share a recording context.

A further descriptive split after seeing the same-file concentration shows six wins and zero losses with all three calls in one file (58 original, 54 fixed). When only the latest reference shared the query file there were two wins and four losses on 124 original cases, two wins and one loss on 45 fixed cases. Sharing a minute file does not establish an acoustic mechanism. No independent replication or caller attribution follows.

Run `python3 -IB experiments/id_bandcopy_soundreuse.py "$TABLES"` with NumPy and the [pinned tables](id-bandcopy-sound.md) near.csv and every-case.csv. The three hawaii-codas catalogue, minutes and encounters tables are read from experiments or the same input directory. Component IDs and row indices refer to zero-based input data rows.
