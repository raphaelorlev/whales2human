# The original query beats a quality-matched substitute

@alitsvin with Codex · exploratory [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-centre-quality3137-plan.md) · [Code](id-centre-quality3137.py) · [Field results and omissions](id-centre-quality3137.csv)

**The planned comparison passes.** Substitution raised mean natural log loss by 0.061923 nats per resolved query. All six held fields favored the original sound. Gains ranged from 0.033144 to 0.087134 when leaving one field out of the fixed predictions. Field 1706-121 contributed about half of the total difference from just 15 resolved queries. The gain was smallest in 1705-264 (0.008646), where quality alone beat both sound readings.

| Donor restriction | Matched | Scored | Outside | Quality alone | Original | Substitute | Substitute minus original |
|---|---:|---:|---:|---:|---:|---:|---:|
| Same encounter, prefer same minute | 235 | 165 | 44 | 0.631424 | 0.521435 | 0.583358 | 0.061923 |
| Same start minute and file only | 176 | 127 | 32 | 0.675485 | 0.538089 | 0.586170 | 0.048081 |

Same-minute gains after omissions were 0.035096–0.062734. The 70 unresolved outcomes contribute to coverage only. The 235 substitutions used 184 distinct calls, up to four times each. Of these substitutions, 158 used later calls. This is a retrospective diagnostic.

The [held-field model](id-bandcopy-quality3137.md) fits original resolved rows with date and file exclusions. The panel spans seven dates in 2017 (July 16, 22 and 31, September 4, 18 and 19, October 28). Change only the two sound features on test. Keep original metadata even when donor quality differs. The code checks the original similarity features against the input table and verifies identical quality-only predictions after substitution. Both original probabilities matched the shared predictions on all 235 rows at six decimals.

A substitute still beats quality alone on average. It keeps both references and can share a direction or recording conditions with the query. Quality matching has no maximum distance. The CSV reports mean Euclidean mismatch on scored rows in native units, with one click weighted like one dB. Nonoverlapping catalogue intervals do not guarantee independent sources. Repeated calls and the small field count preclude treating these differences as independent trials. No identity or behavioral response follows from this directional comparison.

## Replay

Use Python with NumPy and SciPy and the [near table from @Tenischev](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called). Credit NOAA Pacific Islands Fisheries Science Center for [HICEAS 2017](https://doi.org/10.25921/e12p-gj65) via @yesetsissenov’s [catalogue](hawaii-codas-card.md). Optional second and third arguments locate the helper directory and quality script when stored separately. Both scripts are hash checked.

```sh
python -IB experiments/id-centre-quality3137.py ../inputs/age3137-53852a7
```
