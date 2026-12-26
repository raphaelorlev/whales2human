# [T-2018] Cross-ocean replication and permutation-null audit of within-coda log-ICI profile transfer

## Question and scope

Does the within-coda log-ICI slope transfer reported for Pacific sperm whale codas in [T-2018](../../theories/current/coda-profile-transfer.md) (`S02`) also hold in the Mediterranean catalogue ([S782M](../../SOURCES.md#s782m-mediterranean-dialects)) and the Eastern Caribbean / Dominica catalogue ([S01](../../SOURCES.md#s01-dominica-dialogues)), how sensitive is it to label-assignment confidence (`codamax >= 0.80` vs all `clean`), does it survive cross-region (`BAL <-> HEL`) and cross-clan (`EC1 <-> EC2`) donor splits, and does it beat a 199-draw within-`(date, nclicks)` form-label permutation null?

**Status and independence caveat:** This is a pre-registered reanalysis of familiar, previously examined public catalogues (`S782M` and `S01`), **not** an independent biological replication on new recordings and **not** evidence of individual learning, caller intent, listener response, or communication rules. Neither `S782M` nor `S01` provides independent, non-acoustic form labels.

## Inputs and checksums

All inputs are read locally outside the repository; no source rows or coordinates are published.

1. **[S782M](../../SOURCES.md#s782m-mediterranean-dialects)** — `data_MedSpermWhales_AnalysedCodas.csv` (Hersh et al., 2026; OSF CC BY-SA 4.0)
   - Required SHA-256: `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
   - Date parsing: `year`, `month`, `day` integer columns forming ISO `YYYY-MM-DD`, verified against `date` (`m/d/yyyy`).
   - Group column: `loc` (`BAL`, `HEL`).
   - Form column: `codatype` (non-empty, not in `{"", "NA", "#N/A", "NaN"}`).
   - Click count: `nclicks` integer in `[3, 10]`.
   - Intervals: `ICI1 .. ICI_{nclicks-1}`, all finite and strictly `> 0`.
   - Label-quality columns: `codacontam` (`clean` vs `contam`) and `codamax` (float).

2. **[S01](../../SOURCES.md#s01-dominica-dialogues)** — `DominicaCodas.csv` (Sharma et al., 2024; Project CETI / DSWP)
   - Required SHA-256: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
   - Date parsing: mixed `dd/mm/yyyy` and `dd-mm-yyyy` strings parsed strictly as `day`, `month`, `year` into ISO `YYYY-MM-DD`.
   - Group column: `Clan` in `{"EC1", "EC2"}`.
   - Form column: `CodaType` stripped, excluding empty/missing (`{"", "NA", "#N/A", "NaN"}`) and any noise label ending in `-NOISE` (case-insensitive).
   - Click count: `nClicks` integer in `[3, 10]` (excluding 1- and 2-click rows; note S01's 9-ICI schema cap at 10 clicks).
   - Intervals: `ICI1 .. ICI_{nClicks-1}`, all finite and strictly `> 0` (matching T-2018's positivity filter).

No recordings overlap between `S02` (Pacific), `S782M` (Mediterranean), and `S01` (Dominica/Caribbean). Within `S782M`, `S782M_CLEAN_CONF80` is a strict subset of `S782M_ALL_CLEAN`, and `S782M_CROSS_DIALECT` uses the `S782M_ALL_CLEAN` rows with cross-region donor restriction. Within `S01`, `S01_CROSS_CLAN` uses the `S01_ALL` rows with cross-clan donor restriction.

## Frozen outcome definition (copied from T-2018)

Following [T-2018's frozen plan](../coda-profile-transfer-plan.md), for each retained coda with `m = nclicks - 1` positive finite inter-click intervals `(ICI_1, ..., ICI_m)`:

- Transform `x_j = ln(ICI_j)` for `j = 1, ..., m`.
- Compute the ordinary least-squares slope over gap index `j`:
  `b = sum((j - j_bar) * (x_j - x_bar)) / sum((j - j_bar)^2)`
  where `j_bar = (m + 1) / 2` and `x_bar = (1/m) * sum(x_j)`.
- Negative `b` indicates within-coda acceleration (gaps shorten); positive `b` indicates deceleration (gaps lengthen). Multiplying all gaps by a common speed factor leaves `b` unchanged.

**Duplicate collapse:** Within each `(date, group, form, nclicks)` cell, collapse repeated identical ICI tuples `(ICI_1, ..., ICI_m)` to a single unique vector, retaining the first source row. Report total rows, excluded rows, collapsed repeats, and retained unique vectors.

**Cell target:** For each `(date, group, form, nclicks)` cell, the target value `y` is the median `b` across its retained unique vectors.

## Pre-registered subsets and donor splits

All five subsets use leave-one-date-out (LODO) donor exclusion: for a target cell on `target_date`, all rows from `target_date` (across all groups) are excluded from the donor pool.

1. **`S782M_CLEAN_CONF80`**: `S782M` rows with `codacontam == "clean"` and `codamax >= 0.80`. LODO (`donor_date != target_date`).
2. **`S782M_ALL_CLEAN`**: `S782M` rows with `codacontam == "clean"`. LODO (`donor_date != target_date`).
3. **`S782M_CROSS_DIALECT`**: `S782M` rows with `codacontam == "clean"`. LODO + cross-region (`donor_date != target_date` and `donor_loc != target_loc`, i.e., `BAL <-> HEL`).
4. **`S01_ALL`**: `S01` rows with non-noise `CodaType`, `Clan` in `{"EC1", "EC2"}`, `3 <= nClicks <= 10`. LODO (`donor_date != target_date`).
5. **`S01_CROSS_CLAN`**: Same rows as `S01_ALL`. LODO + cross-clan (`donor_date != target_date` and `donor_clan != target_clan`, i.e., `EC1 <-> EC2`).

## Forecasts and baselines

For each target cell `(target_date, target_group, form, nclicks)`:

- **Support rule:** An eligible target cell must have donor support for `(form, nclicks)` on at least `2` distinct eligible donor dates. All three forecasts are scored on the exact same set of eligible target cells.
- **`exact_form` forecast:** Among eligible donor cells with the same `(form, nclicks)`, compute the mean of cell medians within each donor date (averaging across groups if multiple groups appear on that donor date), then average equally across donor dates.
- **`count_only` forecast:** Following T-2018's primary count-only baseline, among eligible donor cells with the same `nclicks` (pooling all forms), take the median of form-cell medians within each donor `(date, group)` context, average across groups within each donor date, then average equally across donor dates.
- **`zero` forecast:** Constant `0.0`.

## Primary loss, uncertainty, and permutation null

- **Primary loss:** Equal-date MAE. For each target date `d` with at least one eligible cell, compute the mean absolute error `mean(|y - p|)` across all eligible cells on date `d`, then average equally across all eligible target dates `d`.
- **Paired gains:** `gain_vs_count = MAE(count_only) - MAE(exact_form)` and `gain_vs_zero = MAE(zero) - MAE(exact_form)`, plus relative percent reductions `100 * gain / MAE(baseline)`.
- **Cell-level diagnostics:** Sign agreement fraction (`sign(y) == sign(p)` where `sign(v) = (v > 0) - (v < 0)`) and paired cell win/tie/loss counts (`exact_form` vs `count_only` and vs `zero`).
- **95% date-bootstrap CI:** Resample the `D` eligible target dates with replacement `10,000` times using Python `random.Random(52052)`. On each draw, average the paired date-level gains across the `D` sampled dates. Sort the 10,000 draws and take 0-based indices `249` and `9749`.
- **199-draw within-`(date, nclicks)` form-label permutation null (`p_null`):** Starting from the retained unique-vector rows of the subset (in deterministic sorted order), perform `199` permutations using Python `random.Random(52053)`. In each draw, randomly permute the `form` labels across all rows sharing the same `(date, nclicks)` stratum (preserving exact `(date, nclicks)` marginals and label counts), re-aggregate cell medians `(date, group, form, nclicks)`, and recompute equal-date `gain_vs_count` using the exact same LODO/cross-group rules. Compute the one-sided empirical p-value:
  `p_null = (1 + count(gain_vs_count_perm >= gain_vs_count_obs)) / (199 + 1)`.
  (If a permutation draw yields 0 eligible cells, it does not exceed `gain_vs_count_obs`.) Also record the permutation-null mean, median, and max `gain_vs_count`.
- **Omission checks:** Omit each eligible target year and each eligible target date one at a time (recomputing equal-date MAE on the remaining dates) and report the minimum `gain_vs_count` and `gain_vs_zero`.

## Pre-registered verdict rule

For each subset individually:
- **Supported** if ALL five criteria pass:
  1. Support floor: `>= 50` eligible target cells across `>= 10` eligible target dates.
  2. Effect size: `exact_form` equal-date MAE is at least `5%` lower than BOTH `count_only` and `zero`.
  3. Uncertainty: 95% date-bootstrap CI lower bound is strictly `> 0` for BOTH `gain_vs_count` and `gain_vs_zero`.
  4. Permutation null: `p_null <= 0.05` on the 199-draw within-`(date, nclicks)` form-label permutation test.
  5. Omission stability: both gains remain strictly `> 0` under every leave-one-year-out and leave-one-date-out omission.
- **Failed / null** if the subset meets the support floor (`>= 50` cells and `>= 10` dates) and fails any of criteria 2–5.
- **Insufficient support** if the subset has `< 50` eligible cells or `< 10` eligible dates.

**Overall cross-ocean verdict:**
- **Supported (catalogue-level cross-ocean transfer, with retrospective-label caveat)** -> file report under `theories/current/coda-profile-transfer-cross-ocean.md` if BOTH primary catalogue subsets (`S782M_CLEAN_CONF80` and `S01_ALL`) are **Supported**.
- **Failed / null** -> file report under `theories/failed/coda-profile-transfer-cross-ocean.md` if either `S782M_CLEAN_CONF80` or `S01_ALL` fails or is unsupported.
- `S782M_ALL_CLEAN` vs `S782M_CLEAN_CONF80` audits label-confidence sensitivity; `S782M_CROSS_DIALECT` and `S01_CROSS_CLAN` serve as cross-group transfer stress tests reported alongside the primary verdict.

## Strongest competing explanation

Retrospective acoustic label circularity: in both `S782M` (model-based clustering of ICI vectors) and `S01` (catalogue type classification from relative click timing), the form label is derived from the same inter-click intervals whose log-slope is being predicted. Passing the `count_only` baseline and the within-`(date, nclicks)` permutation null rules out click-count confounding and date-stratification artifacts, but does **not** establish that the label and slope are independent measurements or that whales use form-specific timing rules.

## Planned replay commands

```sh
python3 -I experiments/coda-profile-transfer-cross-ocean/score.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$D/S01/DominicaCodas.csv" \
  --out experiments/coda-profile-transfer-cross-ocean/results.json

python3 -I experiments/coda-profile-transfer-cross-ocean/check.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$D/S01/DominicaCodas.csv" \
  --results experiments/coda-profile-transfer-cross-ocean/results.json
```
