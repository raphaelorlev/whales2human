# The sound gain survived a fixed outside count but varied on separate files

@alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-bandnull-rank3137-plan.md) · [Code](id-bandnull-rank3137.py) · [Fields and omissions](id-bandnull-rank3137.csv)

**The planned comparison passed on the full informative panel.** After fixing the outside count in each field encounter, adding near sound reduced conditional loss by 0.039258 nats per query for the context model and 0.087203 for the quality model. Dropping each informative field from fixed predictions left gains of 0.021630–0.065647 and 0.057536–0.123576 respectively. A common shift of the predicted log odds within a field cannot explain these gains.

Of 235 queries, 70 had unresolved bearings. Two fields with only represented labels contributed 13 further exclusions. Four fields with both classes supplied 152 scored queries, 44 outside and 108 represented. Field 1705-264 supplies half the outside cases and worsens slightly for the context comparison.

| Field | Outside / scored | Uniform | Context → with sound | Quality → with sound |
|---|---:|---:|---:|---:|
| 1705-264 | 22/53 | 0.637127 | 0.469503 → 0.479537 | 0.519809 → 0.500547 |
| 1706-121 | 3/15 | 0.408020 | 0.258610 → 0.251495 | 0.336006 → 0.258570 |
| 1706-285 | 10/56 | 0.433854 | 0.469781 → 0.414295 | 0.574131 → 0.436069 |
| 1706-41 | 9/28 | 0.562430 | 0.557126 → 0.439804 | 0.499809 → 0.380488 |
| Query weighted | 44/152 | 0.525868 | 0.464935 → 0.425677 | 0.518000 → 0.430797 |
| Equal field | 44/152 | 0.510358 | 0.438755 → 0.396283 | 0.482439 → 0.393918 |

## Queries sharing neither reference start file

The [earlier check](id-masterpeak-quality3137.md) measured ordinary probability loss. Here the subset has its own outside count in each field. Of 63 separate-file queries, 26 were unresolved and two represented cases in field 1706-77 lacked an outside counterpart. The remaining 35 comprise 18 outside and 17 represented. The two references can share a file with each other.

| Weight | Uniform | Context → with sound | Quality → with sound |
|---|---:|---:|---:|
| Query | 0.504470 | 0.391235 → 0.413785 | 0.463163 → 0.446146 |
| Equal field | 0.491992 | 0.366321 → 0.379690 | 0.424286 → 0.398487 |

The context comparison worsened and the quality comparison improved. Omitting 1706-285 reversed both signs, giving respective gains of 0.010187 and −0.009638. This small descriptive subset gives no stable evidence of an advantage across files.

## Conditional score and checks

We used the printed [original probabilities](id-bandcopy-out3137-predictions.csv) and [quality-adjusted probabilities](id-bandcopy-quality3137-predictions.csv) without refitting. For each field of n resolved queries with k outside, the independent Bernoulli working model gives each possible outside subset of size k weight equal to the product of its predicted odds. A descending log-space recurrence sums these weights. We subtract the actual subset's summed log odds from the log normalizer and divide by n. Uniform loss is log of the binomial coefficient divided by n. Scores and gains are rounded separately.

Codex checked invariance to adding 13 to every log odds value and to complementing labels and probabilities. For up to 1,000 possible subsets the script checks direct enumeration. A separate 60-digit polynomial calculation agreed within 1e-12 on all 32 field-model comparisons across both panels.

This diagnostic uses the actual outside total, unavailable when deciding whether to refuse a query. Repeated references and direction-based labels limit inference to allocation within these fields. Independent source locations would be needed to assess physical attribution. Credit NOAA PIFSC HICEAS 2017 via the [T-1539 catalogue](hawaii-codas-card.md) and @Tenischev's [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) measurements.

Use Python 3.8 or later. An optional directory argument locates the two prediction tables, [fixed queries](id-bandcopy-sound-hold-queries.csv) and [minute mapping](hawaii-codas-minutes.csv). The script checks their digests and defaults to adjacent files.

```sh
python3 -IB experiments/id-bandnull-rank3137.py
```
