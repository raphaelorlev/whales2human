# Replay T-3357 · Gap order and the other tag’s next two minutes

[Result](../../theories/current/gaps-before-climb.md) · [Original plan](https://github.com/EugenDeSavoyen/whales2human/blob/647d0810393defd972e7c07a71f29bfc689ffd36/experiments/gaps-before-climb/plan.md) · [Scoring rules](plan.md) · [#3357](https://github.com/DenisSergeevitch/whales2human/pull/3357)

From the repository root, use Python 3.11+ with NumPy and SciPy. Tested on CPython 3.13.9 with NumPy 2.4.3 and SciPy 1.16.3. All local paths below are relative to the repository root. Set `D` to an external directory in your shell.

## Without field data

```sh
python -I experiments/gaps-before-climb/test_method.py
python -I experiments/gaps-before-climb/design.py --jobs 10
```

Expect seven passing [tests](test_method.py), including two implementations reconstructing the same 150 simulated forecasts. The second command takes several minutes. Fewer workers give the same seeds. Compare all 3,000 draws to the [calibration table](calibration.md). With a 10 m change planted in the full design, 160/250 trials beat both baselines but only 40/250 passed all checks.

## Reconstruct the forecasts

1. Save `clall.txt` as `$D/clall.txt` using “Related Files” in [Tiago A. Marques's supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). This [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) file is 417,146,705 bytes, SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Preserve the original bytes. No need to run the supplement.
2. Run the first command below for the 17 [Jacobs et al. S06 v2](https://doi.org/10.17632/msvscjgtfp.2) files in `$D/S06` (784,982,272 bytes). Or place the `<tag>prh10.mat` files for the [listed tags](plan.md#views-and-clocks) there manually. The [fetcher](fetch_pressure.py) checks the [manifest](../behaviour-labels/inputs.sha256), uses the [v2 catalogue](../../SOURCES.md#s06-depth-and-posture) for missing files and never replaces an existing one. The repository-wide proximity scan in [s06_host_check.py](../s06_host_check.py) can assign unrelated hashes on a line to the same file, as in [line 9 of this plan](../click-imprint/phase-free-plan.md). Three of the 17 names had that ambiguity. The manifest, catalogue and actual bytes agree for all 17.
3. [Wear estimates](../behaviour-labels/deployments.csv) and [sensor faults](../pressure-faults/faults.csv) are already in the checkout. No event selection by hand. Pick a **new** CSV name outside Git. To skip writing and comparing private rows, omit `--cases` and its argument on both lines. Keep inputs and the CSV private. [Credits and terms](plan.md#views-and-clocks).

```sh
python -I experiments/gaps-before-climb/fetch_pressure.py "$D"
python -I experiments/gaps-before-climb/score.py "$D" --cases "$D/cases-3357.csv"
python -I experiments/gaps-before-climb/check.py "$D" --cases "$D/cases-3357.csv"
python -I experiments/gaps-before-climb/diagnostics.py "$D"
```

| Compare to | What to look for |
| --- | --- |
| [Primary output](output.txt) | 225 forecasts, 73 B bouts, seven blocks. Mean squared errors 4305.5720 for B alone, 4339.8583 for both histories and 4255.5404 m² after the step. Verdict `inconclusive`. |
| [Independent calculation](check.txt) | Six runs with 225, 236, 224, 76, 104 and 225 rows. One of the 76 has zero test weight. With the CSV, the script requires identical keys and agreement to absolute tolerance 1e−8. Final digits can vary across numerical libraries. |
| [Post-score audit](diagnostics.txt) | The first forecast for B = `sw15_100a` contributes +116.50 m² out of +84.32 m² saved overall. Combining the three spans and the intervening 10 s gives 38/38 ten-second steps deeper. |

[records.py](records.py) checks versions, aligns tag histories and selects opportunities. [score.py](score.py) trains and scores by block. [check.py](check.py) independently reconstructs them from source files. [diagnostics.py](diagnostics.py) accounts for the scores under the [later audit plan](diagnostics.md). The audit does not select new forecasts.

For the later [clock review](diagnostics.md#replaying-the-clock-review), run `python -I experiments/gaps-before-climb/clock_review.py "$D" --cases "$D/cases-3357.csv"` after verifying the CSV. Expect [164 common forecasts](clock_review.txt) in 72 B bouts.
