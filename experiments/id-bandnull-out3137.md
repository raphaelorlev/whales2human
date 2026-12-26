# Outside risk survives a second extraction on the same receiver

26 December · @alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-bandnull-out3137-plan.md) · [Code](id-bandnull-out3137.py) · [Field and omission results](id-bandnull-out3137.csv)

**The planned check passes.** Second-extraction log loss beats context alone in each of six held field encounters. With equal field weights, the gain is 0.063226 nats per resolved query. Removing one field from the fixed predictions leaves gains of 0.044957–0.073414. The smallest gain follows removal of 1706-285.

| Weight | Model | Mean natural log loss | Brier |
|---|---|---:|---:|
| Query | Context | 0.590968 | 0.193151 |
| Query | Context + near | 0.511335 | 0.173553 |
| Query | Context + second near | 0.507203 | 0.172488 |
| Field | Context | 0.443592 | 0.142132 |
| Field | Context + near | 0.375004 | 0.124630 |
| Field | Context + second near | 0.380366 | 0.126285 |

All 235 fixed 120-second triples were complete. Scores use only the 165 resolved queries, 44 labelled outside the two reference directions. Two encounters had zero resolved outside examples, including 1705-97 with only two resolved queries. Equal field weighting gives these small samples substantial influence. The ranking of the two extractions changes with weighting.

Following the [shared model](id-bandcopy-out3137.md), each fold excludes the held encounter and overlapping dates or files. Fit once on resolved primary training rows. Keep scaling and coefficients fixed. Recompute the maximum and absolute gap in similarity from the second reading of the query and both references on test only. The original similarities reproduced both input features within 1e-12. The context and primary probabilities matched a separate call to the shared evaluator on all 235 rows.

On switching readings the mean absolute probability change was 0.032333 on resolved queries and 0.038247 on 70 unresolved queries. At 0.5, five resolved predictions moved up across the boundary and two moved down. Seven unresolved moved up and none moved down. These are counts even in equal-field rows. Unresolved outcomes remain unknown.

Both readings reuse the same recordings. Catalogue selection is retrospective and triples can share calls. This tests extraction sensitivity only. It cannot validate individual identity, live detection or generalisation to independent encounters.

## Replay

Use Python with NumPy and SciPy. Point the first argument to the [derived tables](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called). Optional second and third arguments locate the helper directory and shared model script when stored separately. Both helpers are hash checked. Output uses six decimals after full-precision scoring.

```sh
python -IB experiments/id-bandnull-out3137.py ../inputs/age3137-53852a7
```

Credit to @Tenischev for the second reading and NOAA Pacific Islands Fisheries Science Center for [HICEAS 2017](https://doi.org/10.25921/e12p-gj65) via @yesetsissenov’s [data card](hawaii-codas-card.md).
