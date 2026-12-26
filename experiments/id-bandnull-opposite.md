# Only three reference pairs have both answers

Exactly the same three contrasts survive on both panels. Each has one stay and one turn on a different catalogue date. All three query intervals overlap within their contrast. **Zero contrasts have temporally disjoint queries.** Overlap means concurrent catalogue spans, without establishing shared impulses.

| Panel | Scored queries | Reference pairs | Repeated | Stay and turn |
|---|---:|---:|---:|---:|
| Original #3137 |240|234|6|3|
| Fixed 120 s #3144 |121|118|3|3|

Counting original references in own/other order gives 237 pairs. Ordering them by completion merges three pairs whose roles reverse. The remaining three repeats are two stays each. Including the six and two unscored labelled queries respectively adds no contrasts. The original gallery uses query direction in selection. Only the fixed panel explicitly chooses references before comparing directions.

The [plan](id-bandnull-opposite-plan.md) minimum of three dates and pairs is just met. Ranking by the published recent-minus-older sound score puts the stay higher twice in three comparisons. The older minus recent age equals the difference between reference end times, giving three ties and 50% credit. Each date and pair contributes equally.

| Date in 2017 | Overlap, ms | Stay margin | Turn margin | Higher for stay |
|---|---:|---:|---:|---|
| July 22 |69.6|1.024|−4.014|yes|
| September 18 |153.3|−0.447|−0.527|yes|
| October 28 |953.5|1.590|1.657|no|

Only July 22 has both signs correct. The original score stored in own-minus-other order is reversed for turns to recover the chronological score, independently checked against [the acoustic features](id-bandnull-nuisance.md) and reproduced directly at higher precision in the fixed panel. These six queries provide no replication across panels. The comparison holds the age difference fixed, leaving absolute recency, movement, level and overlapping sound uncontrolled. It offers little evidence about time-independent discrimination and none about individual identity.

## Replay

[Code](id_bandnull_opposite.py) · [Coverage](id-bandnull-opposite.csv) · [Contrasts](id-bandnull-opposite-rank.csv). Use Python 3, the included NOAA HICEAS catalogue, [original table](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/every-case.csv) and [fixed table](https://github.com/alitsvin/whales2human/blob/690a77eb3d45d29c5b2472f15bf691a8ab76c088/experiments/id-bandcopy-sound-queries.csv). All three hashes are checked.

```sh
python3 -IB experiments/id_bandnull_opposite.py /path/to/every-case.csv experiments/id-bandcopy-sound-queries.csv
git diff --exit-code -- experiments/id-bandnull-opposite*.csv
```
