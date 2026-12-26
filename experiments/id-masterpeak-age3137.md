# Sound reduced held-date loss on the same-age panel, but a 50–50 forecast remained competitive

@alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-masterpeak-age3137-plan.md) · [Code](id-masterpeak-age3137.py) · [Counts](id-masterpeak-age3137.csv)

Adding the [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) sound margin reduced mean log loss with equal date weights from **0.7711 to 0.7065 nats**. The gain stayed positive after omitting each date from the fixed predictions (0.0378–0.0886). This meets the planned relative criterion. July 31 worsened. Pooled loss fell from 0.7543 to 0.6954, still slightly above the 0.6931 of a constant 50–50 forecast. That last comparison is a descriptive check.

The fitted model corrected 12 decisions and lost five. It got 65/116 right, behind the original sound rule alone at 73/116. Recency alone and the fitted baseline each got 58/116. Relative gain over this baseline gives little assurance of absolute predictive skill.

| Catalogue date, 2017 | Train | Test | Baseline → with sound correct | Wins / losses | Baseline → with sound loss |
|---|---:|---:|---:|---:|---:|
| July 16 | 95 | 21 | 10 → 10 | 1 / 1 | 1.062 → 0.864 |
| July 22 | 103 | 13 | 5 → 6 | 1 / 0 | 0.885 → 0.802 |
| July 31 | 98 | 18 | 11 → 10 | 0 / 1 | 0.568 → 0.624 |
| September 18 | 94 | 19 | 9 → 11 | 5 / 3 | 0.704 → 0.628 |
| September 19 | 94 | 3 | 1 → 2 | 1 / 0 | 0.744 → 0.681 |
| October 28 | 74 | 42 | 22 → 26 | 4 / 0 | 0.663 → 0.640 |

## What the comparison can separate

The [earlier audit](id-bandnull-nuisance.md) found a larger reduction, 0.409 to 0.251, on 240 primary triples. That gallery gave the matching candidate a shorter eligibility window. Here both candidates may be up to 300 s old and the older at most 1.5 times the younger. The older candidate exceeded 120 s in 79 cases. [@Tenischev's published analysis](https://github.com/Tenischev/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/details.md) supplied the panel and raw comparison. We refit only within this panel, so the two gains describe different selection rules on shared data.

All 116 queries and their earlier candidates resolved to 192 distinct catalogue calls. The published 63 ordered reference pairs become 56 when order is ignored. Giving each unordered pair equal weight reduced loss from 0.7470 to 0.6982. September 19 has one pair and shares field encounter 1706-285 with September 18. Both were withheld from training together. Six dates therefore cover five field encounters. July 31 spans two UTC file dates. Training also excluded overlapping file dates and call keys.

No selected call extended past its start file. The recent candidate shared the query file 19 times and the older 17 times, with both sharing it 17 times. Only two triples distinguish candidates on that feature. File sharing and level cannot remove unmeasured channel or propagation effects.

## Replay and limits

Codex adapted the [#3144 nuisance model](id_bandnull_nuisance.py), ordered candidates by recency and rebuilt all 116 score margins from the near-channel features before checking their signs and magnitudes against the published answers. Training standardized all predictors and penalized slopes only. Direction selects the candidates and defines the answer but never enters prediction. This is a retrospective, direction-conditioned choice with supplied candidates. Verified identity would require independent sources and selection without direction on new encounters.

Credit NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, via the [T-1539 catalogue](hawaii-codas-card.md). Use same-age.csv, near.csv and recordings.csv from [the pinned derived tables](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called). The optional second argument locates hawaii-codas.csv, hawaii-codas-encounters.csv and hawaii-codas-minutes.csv, by default beside the script. All six file digests are checked. Tested with Python 3.8.1, NumPy 1.18.4 and SciPy 1.4.1.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -B experiments/id-masterpeak-age3137.py /path/to/derived-tables
```

The last digit of one omission gain varied by 0.00000001 across replays. The CSV displays six decimals. Fits and scoring use unrounded values.
