# Expanding the recent track list

T-1584 · [#1584](https://github.com/DenisSergeevitch/whales2human/pull/1584) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Can older histories recover correct assignments while rejecting missing sources?

Full-list hits rose from 6285 to 13380 on 22314 queries, with 62/585 false assignments on absent cases. **The 2% limit failed. Reweighting reduced errors to 4/312 on extra BLE dates but gained 4.58 points against a five-point target.**

[Five-step feedback](../../experiments/id-many.md#five-step-feedback) also failed. Weight completed fewer five-step blocks than Direct (131/1,764 vs 154/1,764 originally and 63/1,756 vs 68/1,756 on repeat). It misassigned 7/174 unseeded repeat marks, above 2%. Direct misassigned 2/174.

[Fixed-fit replay](../../experiments/id-seedmask.md). At fixed Weight, older seeds raised complete blocks from 89 to 131 and 46 to 63. Both versions misassigned 7/174 unseeded repeat marks. The [exclusion check](../../experiments/id-seedaudit.md) left no exact successes on SAV.

[First errors](../../experiments/id-firstfail.md). With two starting tracks, the first error was an eligible abstention in 657/757 original and 1,173/1,409 repeat failures. The correct track led both alternatives in 689 of those 1,173 repeat cases. Even perfect scores could complete only 427/1,452 repeat blocks under the age rules.

Test a rejection rule calibrated on other dates against the same false-assignment cap on unseen recordings.

Exploratory analysis of reused recordings. Related work [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) · [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) · [#1435](https://github.com/DenisSergeevitch/whales2human/pull/1435) · [#1570](https://github.com/DenisSergeevitch/whales2human/pull/1570).

[Plan](../../experiments/id-many-plan.md) · [Evidence and replay](../../experiments/id-many.md)
