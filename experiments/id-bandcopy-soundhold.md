# Absolute sound similarity lost 45 represented calls and accepted six outside bearings

[Plan](id-bandcopy-soundhold-plan.md) · [Code](id_bandcopy_soundhold.py) · [Folds](id-bandcopy-sound-hold-folds.csv) · [Queries](id-bandcopy-sound-hold-queries.csv) · [Results and omissions](id-bandcopy-sound-hold-results.csv)

Neither gate met the joint target. On the [fixed 120-second panel](id-bandcopy-sound.md), at least 91 of 121 represented calls had to be correct and at most four of 44 outside calls could be accepted. All 235 readable triples were tested. The chosen reference follows #3137's checked recency rule, switching to the older reference only for a lead above 1.5.

| Gate | Accepted / 235 | Represented correct / wrong / held | Outside accepted / 44 | Unresolved accepted / 70 |
|---|---:|---:|---:|---:|
| None | 235 | 104 / 17 / 0 | 44 | 70 |
| Better absolute similarity | 102 | 69 / 7 / 45 | 6 | 20 |
| Absolute score gap | 27 | 17 / 0 / 104 | 5 | 5 |

The best similarity preserved 57.0% correct over all represented queries and accepted 13.6% outside. The gap preserved 14.0% and accepted 11.4% outside. Choosing by sound alone on those same retained rows gave 66 and 17 correct respectively. The gap made no errors among its 17 represented answers but still gave five wrong outside answers. Unresolved directions carry no correctness label.

## Calibration and calendar dates

Use the larger of the two scaled row-plus-tone similarities, or their absolute difference. Require a strict exceedance of the empirical 90th percentile by nearest rank on outside cases from other dates. All encounters had field and minute-file metadata. Training excludes any shared field encounter or listed file with the test date. September 19 shared field 1706-285 with September 18, removing ten additional outside cases from calibration. The original scaling and switch margin remain fixed from July 19, outside the test panel.

| 2017 date | Calibration rows / dates | Represented | Best / gap correct | Outside | Best / gap outside accepted | Unresolved | Best / gap unresolved accepted |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jul 16 | 35 / 3 | 19 | 10 / 6 | 9 | 1 / 1 | 6 | 0 / 0 |
| Jul 22 | 44 / 4 | 11 | 8 / 1 | 0 | 0 / 0 | 6 | 4 / 0 |
| Jul 31 | 41 / 3 | 12 | 6 / 2 | 3 | 1 / 1 | 11 | 5 / 0 |
| Sep 04 | 44 / 4 | 2 | 1 / 0 | 0 | 0 / 0 | 2 | 0 / 0 |
| Sep 18 | 34 / 3 | 45 | 30 / 8 | 10 | 3 / 3 | 18 | 9 / 5 |
| Sep 19 | 34 / 3 | 1 | 0 / 0 | 0 | 0 / 0 | 0 | 0 / 0 |
| Oct 28 | 22 / 3 | 31 | 14 / 0 | 22 | 1 / 0 | 27 | 2 / 0 |

Omitting each date from both calibration and evaluation left best similarity at 52.6–59.6% correct and 8.8–14.3% outside acceptance. The gap gave 7.8–22.4% and 9.8–18.2%. Neither met both goals on any omission. Four outside dates, shared calls and half the outside rows on October 28 limit interpretation. These retrospective folds use future dates. Bearing matches do not establish caller identity.

For reproduction follow the [panel instructions](id-bandcopy-sound.md). Run `python3 -IB experiments/id_bandcopy_soundhold.py /path/to/derived-tables` from the repository root with NumPy. The script checks the frozen query table and inputs by SHA-256 and verifies both original choices and the score difference on every triple.
