# Frozen Plan · Does Sea State Alter Regular Search-Click Pace or Train Duration? (`S299R` Strictly Pre-Exposure Baseline)

- **Branch:** `research/s299r-sea-state-click-pace`
- **Stage:** Stage 3 (within-whale acoustic pace vs. environmental sea-state noise; zero listener claim)
- **Source:** [S299R](../../SOURCES.md#s299r-regular-search-trains) (`s299r_supplement.csv` / `Supplement_data.csv`, Isojunno et al. 2021), SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d` (kept outside Git, verified at runtime). Reuses the 15 Norway tags / 12 day-clusters of [T-2472](../../theories/current/s299r-search-to-buzz.md), [T-2674](../../theories/failed/s299r-post-buzz-recovery.md), and [PR #2743](https://github.com/DenisSergeevitch/whales2human/pull/2743) (still open).
- **Motivation:** Isojunno et al. (2021, §3.3) used `SeaState` as their environmental ambient-noise proxy and reported a tentative `2` to `7 dB` rise in first-click apparent level with sea state. Here we test whether higher `SeaState` (or `Swell`) also forecasts **regular search-click pace (`ln ICI_med`)** or **search-train duration (`ln duration`)** out-of-day beyond concurrent 3D body kinematics.

## 1. Eligibility, Deduplication, and Models (Frozen)

1. For each tag (`ind`), find `first_sonar = min(sfromtot)` across all rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (`+inf` if none). Retain **only** strictly pre-exposure baseline rows with `ExposureType == 'BP'`, `sfromtot < first_sonar`, and `label == 'RC'`.
2. Deduplicate exact `(ind, sfromtot)` pairs (keeping the first occurrence in file order) and sort by ascending `sfromtot` within each tag.
3. Require finite `SeaState`, `Swell`, `depth_first`, `vspeed_mean`, `pitch_mean`, `odba_rms`, `fluken`, `duration > 0`, and `0.20 <= ICI_med <= 2.50 s`. Group tags into day-clusters `ind[:8]`, requiring `>= 10` eligible trains per day-cluster.
4. **Models (Leave-One-Day-Cluster-Out L2-regularized ridge regression, `lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`):**
   - **`M0` (kinematics baseline for `P1: ln ICI_med`):** `[depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(duration)]`.
   - **`M1` (primary):** `M0 + [SeaState]`.
   - **`S1` (secondary cue):** `M0 + [Swell]` on `ln(ICI_med)`.
   - **`S2` (secondary target `ln duration`):** `[depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(ICI_med)]` vs. `+ [SeaState]`.
   - **`G1` (deep foraging guard):** Restrict `P1` to `depth_first >= 200.0 m`.

## 2. Evaluation, Nulls, and Verification (Frozen)

1. **Primary metric:** Equal-day-cluster mean relative MSE reduction `rel_gain = 100 * (MSE(M0) - MSE(M1)) / MSE(M0)` (`%`), plus pooled `rel_gain`, positive-cluster count, and mean `beta_SeaState` (`ln ICI` per 1-unit `SeaState`).
2. **Inference (seed `20261224`):**
   - Exact two-sided day-cluster sign-flip `p_cluster` (`2^C` flips on per-cluster `dMSE`).
   - 95% day-cluster bootstrap CI (`2,000` resamples, linear quantiles) on `rel_gain`.
   - **500-permutation cluster-label shuffle null (`p_perm`, seed `20261224`):** Because `SeaState` varies largely across days/deployments, permute day-cluster `SeaState` profiles across day-clusters (assigning each cluster's `SeaState` sequence or mean to a randomly permuted cluster: specifically, permute the vector of cluster-mean `SeaState` values across the `C` clusters, shifting each row's `SeaState` by `mean_perm - mean_orig` so within-cluster variation is preserved while breaking between-cluster alignment!) and refit LODCO ridge.
3. **Verification:** `--self-test` (noise `SeaState` gives `rel_gain <= 0.5%`, planted `+0.15 * SeaState` shift gives `rel_gain > +5%` and `p_perm < 0.02`) + independent pure-Python stdlib `check.py` (Gaussian elimination, zero `numpy`/`scipy`) verifying counts and all 4 LODCO evaluations to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on `P1: ln ICI_med ~ X0 + SeaState`)

- **`SUPPORTED_SEA_STATE_PACE`:** Equal-cluster `rel_gain >= +1.0%`, `p_cluster <= 0.01`, `p_perm <= 0.01`, positive on `>= 75%` of day-clusters, AND persists (`rel_gain > 0`) in `G1` (`depth >= 200 m`).
- **`NOT_SUPPORTED`:** `rel_gain <= 0%` OR `p_cluster > 0.05` OR `p_perm > 0.05`.
- **`INCONCLUSIVE`:** Otherwise.
