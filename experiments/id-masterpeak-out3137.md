# Nested calibration met the outside limit but retained only 60 correct answers

@alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-masterpeak-out3137-plan.md) · [Code](id-masterpeak-out3137.py) · [All thresholds and fold support](id-masterpeak-out3137.csv)

**The planned joint target failed.** Adding sound to context admitted four outside assignments, exactly the allowed maximum. It gave 60 correct answers over all 121 represented queries, 31 short of the required 91. It withheld 56 represented answers. Restricting the denominator to issued answers would hide this loss.

| Gate | Issued / 235 | Represented correct / wrong / held | Outside issued / 44 | Unresolved issued / 70 |
|---|---:|---:|---:|---:|
| Larger near similarity | 102 | 69 / 7 / 45 | 6 | 20 |
| Context | 59 | 40 / 4 / 77 | 3 | 12 |
| Context + near sound | 89 | 60 / 5 / 56 | 4 | 20 |

The choice was fixed across gates. It switched to the older reference only for a near similarity advantage above 1.5. Compared with context, adding sound recovered 22 correct choices and withheld two previously correct ones. It admitted one more outside query. Compared with the [original similarity gate](id-bandcopy-soundhold.md), the combined gate recovered 12 correct answers and lost 21. It admitted two new outside queries while withholding four previously admitted ones. All 235 decisions of the original gate were reproduced.

## Held field results for context plus sound

| Field | Calibration outside cases | Represented correct / wrong / held | Outside issued / total | Unresolved issued / total |
|---|---:|---:|---:|---:|
| 1705-264 | 22 | 19 / 2 / 10 | 3 / 22 | 6 / 27 |
| 1705-97 | 44 | 1 / 1 / 0 | 0 / 0 | 0 / 2 |
| 1706-121 | 41 | 4 / 0 / 8 | 0 / 3 | 4 / 11 |
| 1706-285 | 34 | 24 / 2 / 20 | 1 / 10 | 8 / 18 |
| 1706-41 | 35 | 3 / 0 / 16 | 0 / 9 | 0 / 6 |
| 1706-77 | 44 | 9 / 0 / 2 | 0 / 0 | 2 / 6 |

Four fields supplied all outside cases. Field 1705-264 contributed half of them and three of the four outside errors. September 18 and 19 shared field 1706-285 and stayed together throughout.

## How calibration stayed separate

For each outer field, the [shared risk model](id-bandcopy-out3137.md) used only labelled queries on other fields. Seven context features cover reference ages, shared recording files, level differences and separation between reference delays. Two additional features are the larger near similarity and absolute gap. Both models standardize features and fit penalized logistic regression separately within each training fold.

Each outer training pool supplied five inner field splits. All 30 inner fits per model had both classes, with 56–152 training cases including 12–44 outside cases. Only held inner outside predictions contributed to each threshold. Confidence was one minus predicted outside probability. The near comparator used the larger similarity directly. The cutoff was the ascending order statistic at rank ceil(0.9 n), with strict exceedance. Outer predictions used refits on the full outer training pool. The CSV displays nine significant digits for cutoffs. Decisions use full precision.

Codex checked separation by field, catalogue date, minute file and UTC file date in both layers. The 70 unresolved calls entered neither fitting nor calibration. Their correctness is unknown. This retrospective comparison reuses [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) measurements and a direction-selected gallery. Training can include later dates. New encounters with independently verified outside cases would be needed for deployment.

Credit NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, via @yesetsissenov's T-1539 catalogue and @Tenischev's derived similarities. With Python, NumPy and SciPy, the optional arguments are the directory containing the [frozen query table](id-bandcopy-sound-hold-queries.csv) and three catalogue CSVs, then the path to the [shared model](id-bandcopy-out3137.py). Both default to adjacent files.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id-masterpeak-out3137.py
```
