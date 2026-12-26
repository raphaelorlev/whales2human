# The SAV completion gain depends on one flagged date

[Plan](id-seedaudit-plan.md) · [Code](id_seedaudit.py) · [Counts and date omissions](id-seedaudit.csv)

The [seed comparison](id-seedmask-plan.md) holds the fitted Weight model
fixed and masks all but the two newest initial track IDs in one arm.
Both arms need five correct decisions against the same full list.
Only a mark missing from that list requires abstention. I applied the
[#3168](id-bandcopy-adeondays.md) test exclusions to the same ADEON
blocks after prediction. All 20 date totals for full Weight reproduce
[#1584](id-many.md#five-step-feedback).

| After both exclusions | Dates | Blocks | Exact masked → full | Full only / masked only | Correct assignments masked → full | False issues on unseeded marks masked → full |
|---|---:|---:|---:|---:|---:|---:|
| BLE | 9 | 1,230 | 80 → 102 | 23 / 1 | 2,205 → 2,705 | 2/200 → 1/200 |
| SAV | 6 | 367 | 0 → 0 | 0 / 0 | 295 → 302 | 0/55 → 0/55 |
| Original pooled | 15 | 1,597 | 80 → 102 | 23 / 1 | 2,500 → 3,007 | 2/255 → 1/255 |
| Extra BLE | 3 | 1,275 | 37 → 54 | 18 / 1 | 1,912 → 2,075 | 7/173 → 7/173 |

The recorder-day exclusion removes 167 SAV blocks on 17 April 2019,
including all nine masked and 29 full completions at that site.
Only 67 remaining SAV blocks on two dates had older seeds available.
The strict gain requirement fails at SAV. The pooled original difference
drops from +2.38 to +1.38 percentage points. Removing one further date
leaves +0.62 to +1.56 points, entirely from BLE.

The geometry exclusion removes three extra BLE files on 28 October
2019 with 481 blocks and nine shared completions. It leaves only three
dates. Excluding 6 July 2020 as well leaves one gain and one loss in
856 blocks. The full false issue rate exceeds 2% under every further
date omission. All seven retained false issues occurred on two-seed
blocks where both arms made identical decisions.

These exclusions describe dependence on test composition. The SAV fit
used on BLE still includes the flagged SAV date. Removing it in training
would require a separate refit. Dates, tracks and receivers recur across
comparisons. The offline directional labels do not establish animal identity.

## Replay

Generate the private block file following the [seed replay](id-seedmask.md#replay)
and [ADEON input instructions](id-many.md). Run from the repository root.

```sh
python3 -IB experiments/id_seedaudit.py ../inputs/seedmask-blocks.csv
```

Local block SHA256 was `65e6c83655666da0347c2b04871548e677fde332fe8581146a5758bc65224f6e`.
The standard-library script checks the pinned [inventory](id-bandcopy-adeondays-inventory.csv)
against the [flags](id-bandcopy-adeondays-flags.csv) from the
[T-3162 audit](https://github.com/lemonleks/whales2human/blob/e44a9c5c2c945086a654a11769e7a5e05e843b3d/experiments/whale-minutes/studies.csv).
In the CSV, days and geometry apply each exclusion separately, more
restricts to larger lists, and passes checks strict completion gain
and at most 2% full false issues within the displayed subset. Empty
rates or gates mean no denominator. Only aggregates are exported.
