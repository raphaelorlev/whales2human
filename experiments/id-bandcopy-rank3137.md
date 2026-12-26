# The within-field ranking gain reverses across files

Adding near similarity raised mean within-field AUC on the full panel, then lowered it when the query shared neither reference file. **Both model pairs fail the [planned check](id-bandcopy-rank3137-plan.md).** The separate-file direction of change persisted after every field omission for both weighting rules.

| Panel | Controls | Equal-field AUC before → after sound | Pair-weighted AUC before → after | Outside-only log loss before → after |
|---|---|---:|---:|---:|
| All | Seven | 0.804782 → 0.817310 | 0.794663 → 0.806523 | 1.043016 → 0.962803 |
| All | Nineteen | 0.786754 → 0.832030 | 0.785767 → 0.823573 | 1.089578 → 1.036473 |
| Separate query file | Seven | 0.852381 → 0.776190 | 0.805195 → 0.740260 | 0.577213 → 0.600834 |
| Separate query file | Nineteen | 0.860119 → 0.825000 | 0.818182 → 0.779221 | 0.643554 → 0.663409 |

Within each field compare an outside query to a represented one. Higher outside probability wins. No printed ties occurred. Four fields permitted comparisons. Of 235 original rows, 44 outside and 108 represented queries contributed 1,349 comparisons. Another 13 represented queries lacked an outside counterpart and 70 were unresolved. Without 1706-41 the full seven-control gain reversed (0.841073 to 0.816843 with equal field weights). The full nineteen-control gain survived all omissions.

Only 63 rows had a separate query file, including 26 unresolved and two represented without a counterpart. That leaves **18 outside and 17 represented** across four fields for 77 comparisons. Sound reduced correctly ordered comparisons from 62 to 57 and from 63 to 60 respectively. The fields contribute 35, 12, 24 and 6 comparisons. Repeated queries make these comparisons dependent. The small differences cannot isolate a recording effect from changes in which queries qualify.

## Ranking and probability losses

The [earlier file check](id-masterpeak-quality3137.md) found better overall log loss across files despite worse loss on outside queries. This check also finds worse ordering across the two classes there. They are distinct measurements. In full field 1705-264, adding sound to quality raised AUC from 0.804985 to 0.834311 even though outside loss worsened from 1.342319 to 1.366436. No operating threshold was tested.

## Replay

The [script](id-bandcopy-rank3137.py) joins the [seven-control predictions](id-bandcopy-out3137-predictions.csv) and [nineteen-control predictions](id-bandcopy-quality3137-predictions.csv) as printed. All keys, field and date labels, classes and training counts matched. The existing [footprint helper](id-masterpeak-quality3137.py) reconstructs file membership using the local decision panel and T-1539 catalogue. The two references may share a file. No refitting or optional audio manifest is needed. A separate local rank-sum calculation confirmed all eight pooled win counts.

```sh
python3 -IB experiments/id-bandcopy-rank3137.py experiments
```

The optional directory defaults to the script directory. Python requires NumPy. In the [results](id-bandcopy-rank3137.csv), pairs and fields suffixes denote the two AUC weights. Blank AUC indicates no within-field contrast. This reuses NOAA PIFSC HICEAS 2017 via @yesetsissenov and @Tenischev's [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) similarities. Catalogue directions and repeated recordings supply no independent source labels.
