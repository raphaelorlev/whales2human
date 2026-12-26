# All additional correct decisions come from unchanged triples

**115 of 121** represented 120-second cases use the same query and two references as the primary [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) panel. Every query was previously scored. The remaining six replace only the older rival. All six retain the latest bearing as the correct answer, one on July 31 and five on September 18. No changed case tests switching. Of twelve reference appearances in those cases, eleven had appeared somewhere in the original panel.

| Cases | Latest | Sound | Margin 1.5 | Time, file and level | Plus sound |
|---|---:|---:|---:|---:|---:|
| Unchanged, 115 |90|88|98|92|103|
| Changed, 6 |6|5|6|6|6|
| All, 121 |96|93|104|98|109|
| Switches only, 25 |0|18|9|4|14|

Adding sound corrected twelve decisions and lost one compared with the baseline model. Against the 1.5 rule it gained seven and lost two. Four of the five net gains over that rule came on September 18. All gains and losses against either comparison are on the original triples. Pooled log loss fell from 0.407 to 0.280 nats, and on the six changed stays from 0.147 to 0.095. The latter is a confidence change on six already correct baseline decisions. There is no independent evidence of improved classification on changed galleries.

## Replay and limits

[Plan](id-bandnull-transport-plan.md) · [Code](id_bandnull_transport.py) · [Daily counts](id-bandnull-transport.csv). Select only the represented and scored stay/turn rows at 120 s from id-bandcopy-sound, object [the prior-only comparison](id-bandcopy-sound.md). In this sample all changed queries are replacements so the changed and replaced rows coincide. No new query group exists. We did not evaluate rejection or modify thresholds.

For each date reconstruct both [previous models](id-bandnull-nuisance.md) from their original primary training folds only. No target example changes fitting, standardization or the 0.001 acoustic score precision. All test files, UTC file dates, runs and field encounters are disjoint from training in the corresponding fold. The exact triples reproduce both prior logits to within 1e−10. The strict 1.5 comparator retains the archived decision. These are held-date predictions on reused HICEAS recordings, with later dates allowed in training and query direction defining evaluation strata. They do not verify caller identity.

Use Python 3.11 with NumPy and SciPy, the [same four derived files](id-bandnull-nuisance.md#method-and-replay). No audio access.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_transport.py /path/to/derived-tables
git diff --exit-code -- experiments/id-bandnull-transport.csv
```
