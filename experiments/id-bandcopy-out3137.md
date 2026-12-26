# Near similarity improves held-encounter probabilities for outside directions

Adding the best near similarity and the gap between the two similarities reduced log loss from **0.5910 to 0.5113 nats per resolved query**. Both scores improved over context in each of six field encounters and in all six refitted omissions. This passes the [planned comparison](id-bandcopy-out3137-plan.md) on this reused panel. It supplies no operational rejection threshold.

| Held-field prediction | Mean log loss | Brier |
|---|---:|---:|
| Training prevalence with Jeffreys correction |0.61365|0.20810|
| Seven context features |0.59097|0.19315|
| Context plus two near scores |0.51133|0.17355|

The [235 predictions](id-bandcopy-out3137-predictions.csv) include 44 outside directions, 121 represented and 70 unresolved. Unresolved rows never entered training or evaluation. No fold lacked support. The [full table](id-bandcopy-out3137.csv) reports each held field, training counts and omissions. After removing one field from both training and testing, the log-loss reduction against context ranged from 0.0409 to 0.1364 nats.

| Field | Outside / resolved | Context loss | With sound |
|---|---:|---:|---:|
|1705-264|22/53|0.6269|0.6191|
|1705-97|0/2|0.0553|0.0377|
|1706-121|3/15|0.5619|0.4994|
|1706-285|10/56|0.6604|0.5166|
|1706-41|9/28|0.6141|0.5126|
|1706-77|0/11|0.1431|0.0647|

The field with half the outside cases showed the smallest improvement. Two fields have no outside examples, so their gains only reflect better scores on represented cases. In 1706-285 the expanded model still slightly trails training prevalence (0.5162 log loss). Scores weight queries equally, and repeated references connect queries. Six fields provide limited evidence for generalization.

The catalogue and directional comparisons reuse NOAA PIFSC HICEAS 2017 via @yesetsissenov's T-1539. The [fixed #3144 panel](id-bandcopy-soundhold.md) uses @Tenischev's [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) sound summaries. The models omit query delay, but catalogue eligibility and the directional labels depend on the array, and prior references are selected using their directions. Other fields may be later in time. A lower probability loss on resolved cases cannot establish who called, how often unresolved cases are outside, or whether the earlier rejection target can be met.

## Replay

Run the [script](id-bandcopy-out3137.py) with Python, SciPy and NumPy. Its optional directory defaults to the script directory and must contain id-bandcopy-sound-hold-queries.csv, hawaii-codas.csv, hawaii-codas-minutes.csv and hawaii-codas-encounters.csv. It verifies all four hashes. Scores use unrounded probabilities. A separate local Newton check over the 72 fitted models agreed with the BFGS probabilities within 5×10⁻⁹.

```sh
python3 -IB experiments/id-bandcopy-out3137.py experiments
```
