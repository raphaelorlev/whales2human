# The same total hides 28 changed choices

Moving only the query to the far receiver preserved **73/116** direction matches. Fourteen gains offset fourteen losses. Of the original 43 errors, 29 persisted. The [planned](id-bandcopy-age3137-plan.md) descriptive check clears half overall. The receiver change still alters nearly one in four choices.

These are Tenischev's [#3137 equally old comparisons](https://github.com/Tenischev/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/same_age.txt), derived from NOAA Pacific Islands Fisheries Science Center HICEAS 2017, with minute metadata from T-1539. Every near score reproduced to three decimals. All four readings cover all 116 cases with no ties. Second means the alternative near processing in #3137.

| Scope | Queries | Near | Far | Far query only | Second | All wrong |
|---|---:|---:|---:|---:|---:|---:|
| All |116|73|75|73|69|21|
| Query shares a file with either reference |19|17|18|18|17|0|
| Query in a separate file |97|56|57|55|52|21|
| ↳ References together |66|36|37|31|31|17|
| ↳ Three distinct files |31|20|20|24|21|4|
| July 16 |21|12|15|15|14|3|
| July 22 |13|10|10|8|10|2|
| July 31 |18|10|9|9|8|4|
| September 18 |19|12|13|14|12|3|
| September 19 |3|2|1|3|2|0|
| October 28 |42|27|27|24|23|9|

Moving all three to far gained 14 and lost 12 against near, with 29 shared errors. Reprocessing near gained 5 and lost 9, with 38 shared errors. Equal weight across six dates gives 64.0%, 60.7%, 69.0%, 62.1% respectively in table column order. Equal weight across 63 ordered reference pairs gives 61.0%, 62.2%, 61.6%, 55.0%. The smallest date uses one pair. Repeated comparisons are dependent.

The far-query result falls to 31/66 when both references share a different file and reaches 24/31 with three distinct files. A file is assigned by call start. These partitions also differ in elapsed time and context. They cannot isolate channel effects. Unlike [#3144's refusal test](id-bandcopy-soundear.md), each case supplies a direction-compatible candidate and a rival using the query direction. The far extraction also uses delay. This evaluates forced agreement with direction on reused recordings and provides no independent identity test.

## Replay

Run from the root with NumPy and Python 3. Supply the directory containing same-age.csv, near.csv, far.csv and second-near.csv from the linked revision and the directory containing that revision's experiments/hawaii-codas-minutes.csv. The [script](id-bandcopy-age3137.py) checks all five SHA256 digests. Defaults are experiments/who-called and experiments. The [aggregate table](id-bandcopy-age3137.csv) includes all pairwise gains and losses from the first named method to the second, by date and file partition.

```sh
python3 -IB experiments/id-bandcopy-age3137.py experiments/who-called experiments
```
