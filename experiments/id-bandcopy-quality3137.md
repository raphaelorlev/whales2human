# Near similarity adds information after adjusting for recording quality

Adding the best near similarity and the gap between the two similarities reduced log loss from **0.631424 to 0.521435** nats per resolved query. Brier score fell from **0.204034 to 0.168572**. Both measures improved in all six refitted field omissions, meeting the [planned criterion](id-bandcopy-quality3137-plan.md).

The held field containing half the outside examples showed a small increase in log loss. Two other fields contained no outside examples. The gain is uneven across these six fields.

| Held field | Outside / resolved | 19 features | 21 features |
|---|---:|---:|---:|
|1705-264|22/53|0.661060|0.666498|
|1705-97|0/2|0.022116|0.008472|
|1706-121|3/15|0.617993|0.524438|
|1706-285|10/56|0.741575|0.500627|
|1706-41|9/28|0.568961|0.499601|
|1706-77|0/11|0.215956|0.073178|

The table gives log losses. Without 1706-285, the largest contributor, refitting still reduced loss from 0.515336 to 0.485235. The [earlier comparison](id-bandcopy-out3137.md) using seven controls and two sound features reached 0.511335. Adding quality controls increased log loss in both arms. The larger contrast here partly reflects deterioration of the baseline.

## Measurement and limits

All 235 triples matched complete [T-1539 metadata](hawaii-codas-card.md). For each query and reference, level_db is median click level above noise, noise_db uses uncalibrated recorder units, sharp_db summarizes click prominence relative to 3–15 ms before and 8–20 ms after, and clicks counts marks. The [catalogue code](hawaii_codas.py) and [October correction](hawaii-codas-plan.md) distinguish these from direction-based counts, delay spread and likely, which we exclude as controls. Historical reference separation remains in both models. Catalogue eligibility already depends on direction and sharpness.

The [folds and omissions](id-bandcopy-quality3137.csv) score 165 resolved queries. The [predictions](id-bandcopy-quality3137-predictions.csv) also include 70 unresolved queries excluded from fitting and evaluation. Reused calls, direction-based selection and training on other dates including future dates limit inference. This retrospective probability comparison establishes neither caller identity nor a refusal threshold.

## Replay

The [script](id-bandcopy-quality3137.py) uses the [out3137 helper](id-bandcopy-out3137.py), the fixed #3144 decisions and three catalogue tables from NOAA PIFSC HICEAS 2017 via @yesetsissenov, with [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) similarities via @Tenischev. The optional helper and table directory defaults to the script directory. Python requires NumPy and SciPy. Metrics use unrounded probabilities. A separate local Newton solve for all 72 fits agreed within 2×10⁻⁸ in probability.

```sh
python3 -IB experiments/id-bandcopy-quality3137.py experiments
```
