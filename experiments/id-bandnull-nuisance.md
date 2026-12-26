# Sound improves held-date predictions within the original gallery design

On [#3137's](https://github.com/DenisSergeevitch/whales2human/pull/3137) unchanged 240 scored primary triples, adding its acoustic score to age, file sharing and level improved equal-date log loss from **0.409 to 0.251**. The baseline got 209 right. Adding sound corrected 13 choices and lost three, giving 219. It recovered 15 of 35 switches versus six. This result is conditional on the gallery construction. It cannot establish persistent identity.

| Catalogue date | Triples | Baseline correct | With sound | Baseline loss | With sound |
|---|---:|---:|---:|---:|---:|
| July 16 |30|24|27|.464|.340|
| July 22 |18|17|18|.230|.163|
| July 31 |42|38|39|.202|.165|
| September 4 |2|1|1|1.347|.580|
| September 18 |63|53|59|.318|.260|
| September 19 |3|3|3|.043|.021|
| October 28 |82|73|72|.259|.225|

The log loss reduction was positive on every date. Leaving one date out of the fixed predictions gave a mean reduction of 0.057–0.181 nats. The largest reduction came on September 4 with only two cases. Pooled loss fell from 0.294 to 0.234. The latest candidate alone got 205 right and sound alone 185. The [original margin rule](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/test.txt) got 210. This new, exploratory fit cannot change that rule's planned verdict.

## Selection and transfer

The original 120 s limit on a matching reference and 300 s on a rival make all 93 older candidates beyond 120 s ineligible as the correct answer by design. On 186 triples the recent call shared the query's file, on 61 both earlier calls did. The near hydrophone index was fixed within each encounter. Its contribution cannot be isolated. File sharing is only a proxy for recording conditions and catalogue level is a summary. Direction, propagation and unmeasured background remain plausible origins of the sound cue.

The held-date models transfer poorly to the 123 rule-4 triples, where the older reference always matches by design. Correct counts were 11 and 33, respectively. Sound alone got 85. Equal-date losses were 2.489 and 1.884. A rule that always picked the older run here would be perfect by construction. These triples reuse calls and are a selection diagnostic only.

## Method and replay

[Plan](id-bandnull-nuisance-plan.md) · [Code](id_bandnull_nuisance.py) · [Per-date counts](id-bandnull-nuisance.csv). [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908) used acoustic votes, [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) matched ages, and [#3126](https://github.com/DenisSergeevitch/whales2human/pull/3126) examined rhythm disagreements. Reviews on #3137 covered pair reuse, separation and the recency check. This audit estimates the conditional contribution of one frozen sound score using the original triples, six unscored primary rows excluded as published.

Reconstruct the recent-minus-older sound score from the two encoded features in near.csv. All 363 signed margins agree at reported precision after orienting by reference end time. The comparison uses logistic regression with unit ridge penalty on training-standardized slopes and an unpenalized intercept. The controls for each reference are log(1 + seconds since end), age over 120 seconds, same file and absolute level difference. All fitting uses primary triples from other catalogue dates, excluding shared field encounters, UTC file dates and calls. September 18 and 19 share an exclusion fold. This is cross-validation, with later dates allowed in training. The catalogue itself uses later activity. Repeated calls and fields prevent interpreting triples as independent trials. A separate Newton solve agreed with the fitted logits within 0.00001.

Use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. Place every-case.csv, clock-every-case.csv, near.csv and recordings.csv from [Tenischev's pinned derived tables](https://github.com/Tenischev/whales2human/tree/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called) together. The script checks their SHA-256 values and uses [T-1539's catalogue](hawaii-codas-card.md) from NOAA PIFSC HICEAS 2017. No audio or source rows included.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandnull_nuisance.py /path/to/derived-tables
git diff --exit-code -- experiments/id-bandnull-nuisance.csv
```
