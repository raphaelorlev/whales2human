# The correct seed usually ranked first when Weight withheld

[Plan](id-firstaudit-plan.md) · [Code](id_firstaudit.py) · [Counts by date and omission](id-firstaudit.csv)

**The planned majority held on these reused recordings.** At the first
error in a two-seed block, consider only abstentions on a seeded target
with both histories eligible. Even allowing the outside option to win,
the true seed ranked first in 489/657 original cases (74.43%) and
689/1,173 repeat cases (58.74%). No top scores tied.

| Test | Eligible abstentions | True first | Rival first | Outside first | True first among seeds | True first including outside after dropping one date |
|---|---:|---:|---:|---:|---:|---:|
| BLE | 340 | 248 | 17 | 75 | 304 | 69.52–76.45% |
| SAV | 317 | 241 | 5 | 71 | 297 | 70.51–80.54% |
| Original pooled | 657 | 489 | 22 | 146 | 601 | 71.95–76.22% |
| Repeat BLE | 1,173 | 689 | 151 | 333 | 907 | 56.09–61.40% |

Weight only issues the stronger seed at probability ≥0.95. At fixed
histories the most first errors an issue gate alone could recover
are 601 original and 907 repeat. These include 112 and 218 cases
respectively where the true seed beat its rival but outside won.
The rival outranked the true seed in the remaining 56 and 266.
These bounds condition on knowing that the original decision failed.
They cannot predict new errors, changed histories or completed blocks.
The [seven false repeat issues](id-seedmask.md) on unseeded marks
are outside this subset. A new gate would need evaluation on all
queries with unseeded outcomes retained.

## Replay

Credit UNH, JASCO Applied Sciences, ADEON and NOAA NCEI for
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [SAON](../SOURCES.md#saon-adeon-onsets). Use the
[seed mask replay](id-seedmask.md#replay) for files and environment.
The script rebuilds the two-seed blocks by a backward scan, checks
audio hashes and scores the correct prefix through its first error.
Every decision through that point matched the saved trajectory.
All 76 rows agreed with the [first-error counts](id-firstfail-summary.csv)
on block and eligible abstention totals. The original Weight fit,
feature functions and inferred track labels are shared. The labels
use offline processing including the test receiver. This is a
diagnostic on these recordings, with no independent caller validation.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_firstaudit.py ../inputs ../inputs/seedmask-blocks.csv
git diff --exit-code -- experiments/id-firstaudit.csv
```
