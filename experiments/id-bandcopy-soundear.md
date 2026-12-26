# Changing the query receiver changed 39 of 235 similarity gate decisions

[Plan](id-bandcopy-soundear-plan.md) · [Code](id_bandcopy_soundear.py) · [Queries](id-bandcopy-sound-ear-queries.csv) · [Counts by date and class](id-bandcopy-sound-ear-results.csv)

All 235 measured triples had a far measurement for the query, including all 44 outside bearings. Every query used a different receiver index from the near one. Both historical references stayed near. The [near thresholds](id-bandcopy-soundhold.md) were read directly from the original held-date folds. All near acceptances and checked choices reproduced. The table counts acceptance on the two receivers. A flip means the selected reference also changed among calls accepted on both.

| Gate and class | Both | Near only | Far only | Neither | Flips |
|---|---:|---:|---:|---:|---:|
| Best, all | 72 | 30 | 9 | 124 | 3 |
| Represented | 55 | 21 | 5 | 40 | 1 |
| Outside | 4 | 2 | 1 | 37 | 0 |
| Unresolved | 13 | 7 | 3 | 47 | 2 |
| Gap, all | 20 | 7 | 4 | 204 | 0 |
| Represented | 14 | 3 | 3 | 101 | 0 |
| Outside | 4 | 1 | 0 | 39 | 0 |
| Unresolved | 2 | 3 | 1 | 64 | 0 |

Best similarity changed acceptance on 39/235 (16.6%). The fall from six to five outside errors hides two removed errors and one new error. Represented correct answers fell from 69 to 57 of 121 under checked recency. The gap changed acceptance on 11/235 (4.7%), with 204 joint holds. It kept only 17/121 correct on each receiver, including 14 common answers. Far gap acceptance of 4/44 outside bearings meets the 10% limit alone. Neither gate met the joint target of at least 75% represented correct and at most 10% outside acceptance.

## Changes by date

Each cell gives near-only / far-only acceptance. Outside cases are a subset of all cases.

| 2017 date | All / outside cases | Best all | Best outside | Gap all | Gap outside |
|---|---:|---:|---:|---:|---:|
| Jul 16 | 34 / 9 | 1 / 1 | 0 / 0 | 1 / 0 | 0 / 0 |
| Jul 22 | 17 / 0 | 2 / 1 | — | 1 / 0 | — |
| Jul 31 | 26 / 3 | 5 / 0 | 1 / 0 | 1 / 0 | 1 / 0 |
| Sep 04 | 4 / 0 | 1 / 0 | — | 0 / 0 | — |
| Sep 18 | 73 / 10 | 11 / 2 | 0 / 1 | 4 / 4 | 0 / 0 |
| Sep 19 | 1 / 0 | 0 / 1 | — | 0 / 0 | — |
| Oct 28 | 80 / 22 | 10 / 4 | 1 / 0 | 0 / 0 | 0 / 0 |

Three of the four persistent outside errors for each gate were on September 18. References repeat across queries. The [original extraction](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/rows.py) shifts the far query by its measured delay. Thus the comparison includes alignment, propagation and receiver differences. It cannot establish blind direction recovery, caller identity or a causal hardware effect.

Add [far.csv](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/far.csv) beside near.csv in the derived tables directory. Run `python3 -IB experiments/id_bandcopy_soundear.py /path/to/derived-tables` from the repository root with NumPy. SHA-256 checks cover both frozen fold and query tables and all external inputs.
