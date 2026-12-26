# Forward prediction improves on average but reverses in October

On 137 resolved queries from five later field encounters, adding the two near similarities to 19 controls reduced mean log loss from **0.702146 to 0.537442**. Equal-field loss also fell. All five omissions of one test field retained the pooled reduction, meeting the [planned criterion](id-bandnull-quality3137-plan.md).

| Features | Query log loss | Query Brier | Equal-field log loss |
|---|---:|---:|---:|
| Seven context |0.557077|0.182434|0.389310|
| Context plus sound |0.457410|0.150464|0.314823|
| Nineteen including quality |0.702146|0.220971|0.582610|
| Quality plus sound |0.537442|0.159380|0.456772|

The smaller sound model scored better overall than the expanded sound model. The quality controls alone transferred poorly to 1706-121, where training had only 39 resolved queries. The largest gain came on 1706-285. Excluding its predictions left 81 scored queries and reduced loss from 0.724434 to 0.671735.

| Field | Training outside / resolved | Test outside / resolved | Quality loss | With sound |
|---|---:|---:|---:|---:|
|1706-41|0/0|9/28|unsupported|unsupported|
|1706-77|9/28|0/11|0.000002|0.000002|
|1706-121|9/39|3/15|1.575287|1.272140|
|1705-97|12/54|0/2|0.006794|0.002022|
|1706-285|12/56|10/56|0.669909|0.343197|
|1705-264|22/112|22/53|0.661060|0.666498|

On October 28 (1705-264), which supplied 22 of 35 scored outside cases, log loss rose slightly while Brier fell. On 1706-77 both metrics rose by less than 0.000001 before rounding. Neither 1706-77 nor 1705-97 tests an outside case.

The first field lacked history, costing 34 of 235 queries including six unresolved. The remaining 201 included 64 unresolved queries excluded from fitting and scoring. Fields span every associated encounter date and the UTC start and last recorded instant of each listed minute file. This extends July 31 through August 1. Training fields must end before the first held calendar date. Omissions remove held predictions only, leaving their use as earlier training for later tests unchanged.

## Replay

The [script](id-bandnull-quality3137.py) checks the [quality helper](id-bandcopy-quality3137.py) and [original helper](id-bandcopy-out3137.py) hashes, uses their fixed logistic fits and writes [aggregate results](id-bandnull-quality3137.csv). Python needs SciPy and NumPy. The optional helper and catalogue directory defaults to the script directory.

```sh
python3 -IB experiments/id-bandnull-quality3137.py experiments
```

This reuses NOAA PIFSC HICEAS 2017 via @yesetsissenov and @Tenischev's [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) scores. Only fitted model training is forward. Catalogue selection, feature design and the earlier experiments already used these recordings. Repeated calls and seasonal changes limit transfer claims. There are no independent caller labels.
