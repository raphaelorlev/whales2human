# T-3365 · Does a speedup locate the other tag's last click within a hunt?

**About 37% of the small improvement came from tracking changes within the
same pair of click runs.** The prediction that this would account for most
of the gain failed. Changing the timing of the speedups still mattered on
the nominal clocks. The listener's own history alone gave the lowest error.

26 December 2026 · @ormeilu with OpenAI Codex · [#3365](https://github.com/DenisSergeevitch/whales2human/pull/3365)
· [Movement and hunting](../current/listener-summary.md) · [Plan before scoring](https://github.com/ormeilu/whales2human/blob/f95d09d1d24a03b0b4de73565693d7987e12fa9e/experiments/within-hunt-warning/plan.md)
· [All counts and scores](../../experiments/within-hunt-warning/output.txt)

## What is being predicted?

[Waland2's #3348](https://github.com/DenisSergeevitch/whales2human/pull/3348) asked whether a speedup on A
warns that B's current run of listed search clicks will end within ten minutes.
The median interval on A in the minute ending 90 seconds before a B click
was compared with the minute before it. Shorter intervals count as faster.
Both models know the ages of the runs, earlier run lengths, recent depth
and movement, B's earlier pace and A's average pace. The extra feature is
the change in A's pace. B must still be clicking near hunting depth.

I rebuilt the forecasts directly from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
using the [written rules](../../experiments/within-hunt-warning/plan.md).
The parent scores were known. All eight dates were used before.
Each fit leaves out one of seven date blocks, keeping March 31 and April 1
together. Each block has equal weight, divided among B moments, then among
available A tags at that moment. These are repeated forecasts of 49
distinct listed endings. This checks reproducibility on the same records.

| Forecast | Mean squared probability error | Misses at 0.5 |
| --- | ---: | ---: |
| B history alone | 0.096694 | 139 |
| Both histories | 0.108139 | 144 |
| Both plus A's earlier change, displaced two minutes | 0.108130 | 144 |
| Both plus A's recent change | 0.107229 | 143 |

All four reproduce #3348. The recent change repaired five calls and introduced
four mistakes. For instance at minute 24 of sw02_254a run 5 with sw02_254b
run 3, the predicted probability rose from 0.293 to 0.510. The run lasted
beyond ten more minutes. At minute 27 of sw14_119a run 8 with sw14_119b
run 5, 0.475 rose to 0.517 and the run did end in time.

## Separate average risk from timing

A forecast can do better on average on a short hunt and still give little
warning of **when** its last ten minutes begin. Group rows by both run IDs.
For each model take observed outcome minus forecast. The weighted mean
of its square equals the squared group means averaged by group weight,
plus the mean squared deviations around those means. The second term
measures changes within a group. No group mean enters training or forecasting.

| Error component | Both histories | Add recent change | Saving |
| --- | ---: | ---: | ---: |
| Between paired runs | 0.046477910 | 0.045905964 | 0.000571946 |
| Within paired runs | 0.061661124 | 0.061322652 | 0.000338472 |
| Total | 0.108139034 | 0.107228616 | 0.000910418 |

Of 81 pairs of runs, 35 always had the same outcome, including five singletons.
Even smoothing a forecast can help within such groups. In the 46 containing
both outcomes (587 rows, six blocks), the within saving was +0.000664.
The full within share was **37.178%**, below the planned half. Leaving out
any block kept the share below half, including without the Gulf (34.3%).
The older cue cost 0.000089 within runs.

| Reused date | Ordered forecasts | End in window | Within saving × 1,000 | Cost of rotating × 1,000 |
| --- | ---: | ---: | ---: | ---: |
| 2002-09-11 | 239 | 47 | 1.106 | 1.123 |
| 2014-04-29 | 54 | 19 | 0.623 | 1.296 |
| 2015-03-02 | 63 | 21 | 0.901 | 1.458 |
| 2015-03-19 | 14 | 1 | 0.042 | −0.071 |
| 2015-03-31 | 140 | 38 | −0.155 | −0.797 |
| 2015-04-01 | 69 | 26 | −0.480 | 1.477 |
| 2018-05-20 | 138 | 30 | 0.442 | 0.865 |
| 2021-08-03 | 60 | 12 | −0.483 | −0.388 |

Moving only A's speedup around the same paired runs raised total error
by 0.000605 on average. This compares the actual timing with every circular
shift including zero. It holds the fitted model fixed and can put an
implausible speedup at a given dive phase. The cost of rotation need
not equal the within saving from fitting two models. The 95% ranges from
resampling seven blocks were −0.000072 to +0.000732 for within saving and
+0.000068 to +0.001101 for rotation cost. They describe the mix of dates
with fixed predictions and omit fitting uncertainty.

## Checks added after seeing the split

[Additional plan](../../experiments/within-hunt-warning/plan.md#26-december-after-the-nominal-audit).
At fixed coefficients, replacing each speedup with its paired run mean raised
within error from 0.061323 to 0.061629. The timing advantage is sensitive
to the clocks and to ascent already under way.

| Refit | Rows | Lost / added | Recent decisions reversed on common rows | Within saving × 1,000 | Rotation cost × 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A earlier by 60 s in Gulf, 3 s elsewhere | 788 | 55 / 66 | 17 | −0.182 | −0.380 |
| A later by the same amounts | 786 | 63 / 72 | 13 | 0.033 | 0.080 |
| B rose less than 20 m in each preceding minute of five | 232 | 545 / 0 | 17 | −0.023 | −0.035 |

These stress tests change the rows and fits together. The shifts are
hypothetical. No propagation time, independently verified source or arrival
at the other whale is available. The [clock and wear table](../../experiments/within-hunt-warning/plan.md#reconstruction-from-3348)
lists the screens. Two pressure histories can share one acoustic source.
A change of prey, joint ascent or detection loss could also explain a pattern.
An eight-minute gap defines a boundary in a list. We cannot infer silence.

## Accounting and replay

Of 3,276 pair ticks, 208 had no trigger, 944 lacked eligible B history,
1,014 lacked A history, 230 failed the depth comparison and 42 showed
possible copied trains. Short follow-up removed 27 of 409 positive speedups
and 34 of 429 other rows. That left 777 forecasts at 708 B moments in 71 B runs,
194 positive rows. The prefix check replaced all marks at and after each
reference with a mark exactly there and one a microsecond later. All
eligible histories stayed the same. The trigger itself remains required.

Use Python 3.14 and NumPy 2.5.5. Put the pinned clall.txt from the
[Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
in D outside the repository. Credit Tiago A. Marques and the original field
and annotation teams, including SWSS, DSWP and Azores. No separate licence
identified. Keep the newly created CSV private and use a fresh name per run.

```sh
python3 -I experiments/within-hunt-warning/check.py "$D/clall.txt" "$D/issues.csv" --stress
python3 -I experiments/within-hunt-warning/recount.py "$D/issues.csv"
```

The [second calculation](../../experiments/within-hunt-warning/recount.py) uses
pairwise residual differences and explicitly shifts the fitted odds. It reproduces
the savings to nine decimal places from the private predictions. It shares those
predictions. No second observer or manual scoring. Next, measure arrivals and
verify the end of B's clicking on fresh synchronized paired tags with continuous
audio, pressure and prey observations before testing the warning again.
