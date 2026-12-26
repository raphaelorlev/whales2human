# T02 · Pooled clicks and marked starts

[Result and limits](../../theories/current/click-restart.md) · [Frozen comparison and post hoc recount](plan.md) · [#3159](https://github.com/DenisSergeevitch/whales2human/pull/3159)

## Replay

From the repository root with Python 3.12, NumPy and SciPy, set D to a private working directory outside this checkout. No manual selection. Both scripts verify [the input hashes](../wearer-join.sha256) before analysis.

```sh
mkdir -p "$D/S01" "$D/S19A"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01/DominicaCodas.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/click-restart/score.py "$D"
python3 -I experiments/click-restart/check.py "$D"
```

Add `--detail` to the first Python command for each B line and its P and R bits, then log probabilities for base, P, R, C, RC, RCP, rotated and fixed. Compare [output](output.txt) and [independent calculation](check.txt). The latter uses #737 for eligibility, dates and duplicate flags, rebuilds comparisons and features in decimal seconds from the CSV, checks only the first click inside the window for a preceding gap and fits by BFGS instead of Newton's method. Any later click has a predecessor less than a second earlier.

To check the [reviewer's breakdown](https://github.com/DenisSergeevitch/whales2human/pull/3159#issuecomment-8085734530) in the detailed output, sum P minus base over all event lines (50.959 nats). On March 2 alone, sum fixed minus P (+0.876). All nine missed starts occurred that day, so adding back the 7.664 lost in the numerator gives 8.540 nats from the change in the denominator on that date. The other 0.119 came from March 26.

### Post hoc check from review

We repeated [@sergey-nechaev’s 16 refits](https://github.com/DenisSergeevitch/whales2human/pull/3159#issuecomment-8095621352) after scoring. Omit March 2 from training and testing. Keep P at the 24,809 entries where P and R agree. At each of the four remaining entries, choose P or R in comparison order. For each combination, hold out each remaining date in turn and refit the weights on the other 12 dates. Divide the total gain over baseline across 581 returns by the corresponding gain for P. In [output.txt](output.txt), PPPP gives 100.00% and RRRR gives 100.52%. These choices bound the score on these entries. A single gap rule need not produce every combination.

For the range across the 14 date omissions, round the ratios from the unrounded totals. Omitting March 31 gives 102.894691%, which rounds to 102.89%. Rounding the printed 102.895% a second time gave 102.90% in the earlier text.

## Sources

The Dominica Sperm Whale Project and Shane Gero collected and annotated the field recordings. [S19A](../../SOURCES.md#s19a-retagged-deployment) is the 2025 table by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([2026 paper](https://doi.org/10.1080/09524622.2026.2684665)). [S01](../../SOURCES.md#s01-dominica-dialogues) from Pratyusha Sharma and colleagues ([2024 paper](https://doi.org/10.1038/s41467-024-47221-8)) supplies date keys only. No separate permission to redistribute assumed. Only code and derived scores and counts here.

## Checks and scope

Expect 959 events, 100,565 entries and P/R gains +0.05313799/+0.05426573. Excluding March 2 gives 581 and +0.04177576/+0.04199339. Both programs produced the same gains to eight decimals here with Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Codex designed the audit, ran it and wrote both implementations for @ivan-magda. The second calculation shares the two inputs, manifest and upstream eligibility helpers. The [last addition to the plan](plan.md#26-december--after-the-primary-score) documents the descriptive line and gap check after scoring.

Each view in output.txt uses the S19A release above and the same all-date replay as [#1807](../../theories/failed/recent-starts.md). Bounds are first and last reconstructed marks, without a guarantee of continuous coverage. The undated column counts 159 rows without a direct date match, assigned by tag. The 23 resulting tag dates agree with the [encounter register](../../tools/encounters.csv), as do the 22 overlapping S01 views. Its optional self-test at `91ab54856` reports five missing S06 sensor keys (061a, 061c, 090c, 115a, 134a). No sensor file or reservation is used here.
