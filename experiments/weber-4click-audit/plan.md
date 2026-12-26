# Pre-registered Plan: 4-Click vs 5–10-Click Weber-Scaling Audit (`S02` Pacific 4-Click & `S19A` Dominica Single-Caller)

- **Status:** Pre-registered exploratory follow-up to [T-1427](../../theories/current/weber.md), [T-1843](../../theories/failed/weber-all-clans.md), and [T-2124](../../theories/current/weber-mediterranean.md) (addressing `T-2124`'s explicit Next step: testing why 4-click codas showed a strong fixed-ms advantage and lower `beta_fit` than 5–10-click codas). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Date frozen:** 2026-12-25 (committed in its own standalone commit before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

In the Mediterranean catalogue (`S782M`, [T-2124](../../theories/current/weber-mediterranean.md)), as-marked timing scatter strongly favoured fixed milliseconds (`M_ms`) over fixed percentage (`M_pct`) on 4-click codas (`NC_4_CLEAN`: `delta_nll = +0.34815 [+0.21694, +0.53688]`, `beta_fit = +0.3560`, and `+0.27097 [+0.19287, +0.35249]` without outlier date `2006-08-09`), whereas 5–10-click codas reversed to a tie/fixed-% lean (`NC_5_10_CLEAN`: `delta_nll = -0.05795 [-0.13464, +0.02274]`, `beta_fit = +0.6019`). Meanwhile, [T-1843](../../theories/failed/weber-all-clans.md) tested all 7 Pacific clans (`S02`) strictly on **5–10-click** codas (`nclicks` 5–10), leaving `S02` **4-click** codas completely untouched, and neither `T-1843` nor `T-2124` tested single-caller focal DTAG codas in `S19A`.

Using the exact leave-one-call-out rhythm-template and leave-one-date-out (LODO) Gaussian NLL framework of `T-2124`, does `T-2124`'s 4-click fixed-ms advantage (`delta_nll > +0.02`, 95% date-bootstrap CI strictly `> 0`, lower `beta_fit` than 5–10-click codas) replicate in untouched `S02` 4-click codas across the 7 Pacific clans, and what is the 4-click vs 5–10-click Weber scaling on `S19A` Dominica single-caller (`Focal == 1`) codas?

## Pinned Inputs (never redistributed)

1. **`S02`** ([S02](../../SOURCES.md#s02-pacific-codas)): `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. Untouched 4-click rows (`nclicks == 4`) across all 7 Pacific clans (`REG`, `FP`, `PALI`, `PO`, `RI`, `SH`, `SI`).
2. **`S19A`** ([S19A](../../SOURCES.md#s19a-retagged-deployment)): `dswp-2014-2016-retagged-maor-2025.csv` — SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Single-caller `Focal == 1` rows (`4 <= nClicks <= 10`) across 14 Dominica deployment dates.

## Eligibility & Hygiene Filters (fixed before scoring)

Shared rules (identical to `T-2124`):
- `BAD_TOKENS = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}` (case-insensitive).
- Exact `m = nclicks - 1` finite ICIs (`ICI1..ICI_m`), each `>= 0.015 s` (`15 ms`).
- Duplicate tolerance: `<= 0.002 s` (`2 ms`) maximum absolute ICI difference across all `m` gaps.
- Minimum group size: `MIN_GROUP_CALLS = 5` (matching `T-2124`; `S02_NC4_MIN8` sensitivity additionally tests `MIN_GROUP_CALLS = 8` to match `T-1843`).
- Rhythm-evenness threshold: `EVEN_RATIO = 1.3` (`max(mean_gaps) / min(mean_gaps) < 1.3` is even; `>= 1.3` is uneven).

Dataset-specific parsing and deduplication:
1. **`S02` (4-click Pacific codas):**
   - Non-empty `clan_name` and `coda_type` (excluding `BAD_TOKENS`).
   - Valid ISO calendar `date` (`YYYY-MM-DD` validated via `datetime.date.fromisoformat`).
   - Exact integer `nclicks == 4` (`m = 3` gaps).
   - Deduplicate within `(date, clan_name, nclicks)` at `<= 0.002 s` max ICI difference (keep first in file order, identical to `T-1843`).
   - Group key: `(date, clan_name, coda_type, nclicks)`, keeping groups with `n >= 5` calls.
2. **`S19A` (Dominica single-caller DTAG codas):**
   - Single-caller filter: `Focal` in `{"1", "1.0"}`.
   - Valid `Tag` and `guy_coda_type` (excluding `BAD_TOKENS`).
   - ISO deployment `date` mapped deterministically from the 3-digit tag prefix `Tag[2:5]` (matching `experiments/overlap-suite/core.py`, avoiding locale-formatted Hebrew month strings in the CSV `Date` column):
     `106 -> 2014-04-16`, `114 -> 2014-04-24`, `119 -> 2014-04-29`, `061 -> 2015-03-02`, `078 -> 2015-03-19`, `085 -> 2015-03-26`, `090 -> 2015-03-31`, `091 -> 2015-04-01`, `097 -> 2015-04-07`, `100 -> 2015-04-10`, `103 -> 2016-04-12`, `115 -> 2016-04-24`, `133 -> 2016-05-12`, `134 -> 2016-05-13`.
   - Exact integer `nClicks` in `[4, 10]` (`m = nClicks - 1`).
   - **Primary tag-day cross-tag dedup:** deduplicate across all tags within `(date, nClicks)` at `<= 0.002 s` max ICI difference (keep first in file order), removing both within-tag duplicates and double-`Focal=1` calls recorded simultaneously on paired tags.
   - **Drop-both cross-tag duplicate sensitivity (`*_DROPBOTH`):** identify all pairs of eligible `Focal == 1` rows on the same `(date, nClicks)` from *different* tags whose max ICI difference is `<= 0.002 s`, drop **both** rows of every such cross-tag duplicate pair, then deduplicate within `(date, tag, nClicks)` at `<= 0.002 s` (keep first).
   - Group key: `(date, tag, guy_coda_type, nClicks)`, keeping groups with `n >= 5` calls.

## Pre-registered Subsets

- **`S02` 4-click subsets:**
  - `S02_NC4_ALL` (primary): all 7 Pacific clans, `nclicks == 4`, `n >= 5`.
  - `S02_NC4_NON_REG` (primary non-Regular test): 6 non-`REG` Pacific clans (`FP`, `PALI`, `PO`, `RI`, `SH`, `SI`), `nclicks == 4`, `n >= 5`.
  - Per-clan `S02_NC4_<CLAN>`: `S02_NC4_REG`, `S02_NC4_FP`, `S02_NC4_PALI`, `S02_NC4_PO`, `S02_NC4_RI`, `S02_NC4_SH`, `S02_NC4_SI`.
  - Rhythm splits & sensitivity: `S02_NC4_EVEN` (`ratio < 1.3`), `S02_NC4_UNEVEN` (`ratio >= 1.3`), `S02_NC4_MIN8` (`n >= 8`, matching `T-1843`'s group threshold).
- **`S19A` single-caller subsets:**
  - `S19A_FOCAL_NC4`: `Focal == 1`, `nClicks == 4` (primary tag-day cross-tag dedup).
  - `S19A_FOCAL_NC5_10`: `Focal == 1`, `5 <= nClicks <= 10` (primary tag-day cross-tag dedup).
  - `S19A_FOCAL_ALL_4_10`: `Focal == 1`, `4 <= nClicks <= 10` (primary tag-day cross-tag dedup).
  - Drop-both cross-tag duplicate sensitivity: `S19A_FOCAL_NC4_DROPBOTH`, `S19A_FOCAL_NC5_10_DROPBOTH`, `S19A_FOCAL_ALL_4_10_DROPBOTH`.

## Model, Metrics & Decision Rule (identical to `T-2124`)

1. Within each kept group of $n$ codas and $m$ gaps (in ms), compute leave-one-call-out rhythm template $G_{-i}$, predicted gaps $p_{i,k} = (\sum_j c_{i,j} / \sum_j G_{-i,j}) G_{-i,k}$, residuals $r_{i,k} = c_{i,k} - p_{i,k}$, and degrees-of-freedom-scaled squared residuals $r^2_{i,k} = \frac{m}{m-1} r_{i,k}^2$.
2. Evaluate leave-one-date-out (LODO) Gaussian negative log-likelihood per gap for:
   - `M_ms`: constant variance $\sigma^2$ (fixed ms),
   - `M_pct`: proportional variance $(c \cdot p)^2$ (fixed %),
   - `M_fit`: power-law MLE $\sigma(p) = a (p / 200)^\beta$ (grid search `beta` in `[-0.50, 2.00]` step `0.05` + 35-step golden-section refinement).
3. Primary statistic: $\Delta\text{NLL} = \text{NLL}(M_{\text{pct}}) - \text{NLL}(M_{\text{ms}})$ (positive favours fixed-ms; negative favours fixed-%), reported with:
   - 95% date-cluster bootstrap CI (`B = 1000`, seed `20261225`, sorted indices `25` and `975`) whenever `n_dates >= 5` (if `2 <= n_dates < 5`, LODO point estimates are reported for descriptive transparency with `ci95 = null` and `underpowered = true`, and excluded from verdict gating; if `n_dates < 2`, `null`),
   - equal-date mean $\Delta\text{NLL}$ and fraction of dates favouring `M_ms`,
   - median LODO $\beta_{\text{fit}}$, median group RMS/MAD scatter (ms),
   - within-group position-scaling slope `pos_beta_uneven` on uneven groups (`ratio >= 1.3`).
4. **Pre-registered verdict rule:**
   - **`REPLICATES_FIXED_MS_4CLICK`** if `S02_NC4_ALL` has $\Delta\text{NLL} > +0.02$ with 95% date-bootstrap CI strictly `> 0`, `S02_NC4_NON_REG` also has $\Delta\text{NLL} > +0.02$ with 95% CI strictly `> 0`, `S02_NC4_NON_REG` median LODO $\beta_{\text{fit}} < 0.489$ (lower than `T-1843`'s 5–10-click non-`REG` $\beta_{\text{fit}} = +0.489$), AND (if `S19A_FOCAL_NC4` has `>= 5` dates) `S19A_FOCAL_NC4` does not significantly favour fixed-% ($\Delta\text{NLL} < -0.02$ with 95% CI `< 0`).
   - **`FIXED_PCT_4CLICK`** if both `S02_NC4_ALL` and `S02_NC4_NON_REG` have $\Delta\text{NLL} < -0.02$ with 95% date-bootstrap CI strictly `< 0`.
   - **`MIXED_OR_NULL`** otherwise.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will independently verify both SHA-256 digests, row/group/call/gap counts, LODO NLLs, $\Delta\text{NLL}$, date-bootstrap 95% CIs, median LODO $\beta_{\text{fit}}$, median RMS/MAD scatter, uneven `pos_beta`, and the pre-registered verdict across all subsets against `results.json`.
