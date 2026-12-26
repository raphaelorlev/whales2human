# Checking the detector again with individual marks

26 December 2026 · post hoc reproduction for [#3151](https://github.com/DenisSergeevitch/whales2human/pull/3151), after seeing [@sergey-nechaev's analysis with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275). The comment reports 46 losses after a minute and 328 to file end among 1,018 matches. It also reports 47 and 329 using the published rounded axes. We will use those rounded axes throughout. Same AMAR511 and AMAR370 recordings and all 1,047 opportunities as in the [original plan](plan.md). A new detection table on these recordings checks whether the uncertainty from coarse bins translates into many lost directions. No new test of a biological response.

Use the [T-2986](../../tools/whale-minutes.md) whale-minutes release by @lemonleks. Verify both Parquet files against GitHub's SHA-256 digests before analysis. Use the comment's selection and coordinates. Within each recording timestamp, take all marks with loud > 11.8, alike > 0.4 and vector norm within 0.12 of one (strict). Project (x,y,up) onto the comment's two axes and use atan2(second, first) in degrees. Keep the published slow-bout directions and rounded five-second boundaries fixed.

Run [slow.py listeners](../slow-listeners/slow.py) on these times and bearings. Exclude marks within 15° of any bout, count marks strictly within 6° of each integer degree from −180 to 179, take the largest count (first tie), suppress centres strictly within 13° and repeat while at least 30 marks remain at a centre. A centre needs at least 20 gaps strictly between 0.25 and 1.6 s. Match each published listener to the closest returned centre within 6° inclusive. Mark unmatched cases separately. Remove all marks strictly within 6° of that centre from the rounded start inclusive to 60 s, 180 s (end exclusive), or file end. Search again, counting a loss when no centre within 6° inclusive of the matched centre remains. Report separately those with any active five-second bin in the original preceding minute. Check the simpler count-only prediction for a lasting silence by summing original bins before the rounded start.

In the original local 10% trials replace the list failing the count minimum with these lost cases for each duration. Keep unmatched cases in the primary replay. Also drop unmatched planted cases with any original clicks in the deletion window as a sensitivity check. As in the comment, only eligibility changes with duration. All scores still refer to the next minute, with the same simulated zeros, resampling, earlier activity and comparison draws. Report by season and check replay counts against the comment. Preserve discrepancies and the original binned analysis.

## Reproduce the review check

Use Python 3.12 with NumPy, DuckDB, SciPy and Numba (tested with 2.3.5, 2.0.1, 1.17.0 and 0.68.1 respectively). The latter two are imports of the original detector. From the repository root, with the data outside the checkout:

```sh
mkdir -p ../clicks3151
for year in 2022 2024; do
    curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$year.parquet" -o "../clicks3151/$year.parquet"
done
python3 -I experiments/slow-silence-selection/marks.py ../clicks3151
```

[Program and file digests](marks.py) · [Expected output](marks.txt) · [Interpretation](README.md#individual-clicks). Expect 47, 167 and 329 losses. The axes in the comment were fit on 1,063 listeners. Reuse those rounded values directly. The original unrounded calibration is unavailable here. We hold slow-bout assignments fixed and rerun direction selection on marked arrivals. This checks a different extraction of the same sound, with no replay of waveform detection.
