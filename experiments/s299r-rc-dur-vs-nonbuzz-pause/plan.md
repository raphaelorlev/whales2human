# Frozen Plan · Regular Click-Train Duration vs. Subsequent Non-Buzz Search Pause Duration (`S299R`)

- **Branch:** `research/s299r-rc-dur-vs-nonbuzz-pause`
- **Stage:** Stage 3 (within-whale baseline regular-click bout duration vs. in-dive non-buzz search pause; zero listener claim)
- **Source:** Pinned `S299R` supplement CSV verified by SHA-256 at runtime (never committed to Git):
  - `s299r_supplement.csv`: SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`
- **Question:** In strictly pre-exposure baseline regular-click (`RC`) trains followed directly by another `RC` train (`nextLabel == 'RC'`) with a short in-dive pause (`0 < pausedur <= 60.0 s`) off northern Norway (`S299R`), do longer click bouts (`ln(duration)`) predict longer subsequent silent pauses (`ln(pausedur)`) after controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), pitch (`pitch_mean`), and dynamic body acceleration (`odba_rms`)?
- **Closest prior result & distinguishing observation:** Closest to `T-2981` (post-buzz silent pause vs. buzz duration on the same `S299R` pre-exposure baseline); testing `RC -> RC` search pauses (`0 < pausedur <= 60.0 s`) with `ln(ClickN)` as `G2` directly distinguishes cumulative pneumatic air-recycling recovery (`b > 0`, longer/more-click trains requiring longer air recycling) from fixed-duration or stochastic search pauses (`b ~ 0`).

## 1. Deduplication, Pre-Exposure Cut, and Clustering (Frozen)

1. Deduplicate `(ind, sfromtot)` keeping the first occurrence.
2. For each tag `ind`, find `t_sonar = min(sfromtot)` over rows with `ExposureType in {'CAS', 'HPS', 'MPS'}` (if any), and retain strictly pre-exposure rows (`sfromtot < t_sonar`).
3. Retain rows with `Focal == 'TRUE'`, `ExposureType == 'BP'`, `label == 'RC'`, `nextLabel == 'RC'`, finite `duration > 0`, finite `0 < pausedur <= 60.0`, and finite `depth_first`, `depth_last`, `vspeed_mean`, `pitch_mean`, `odba_rms`.
4. Define `depth_mean = 0.5 * (depth_first + depth_last)` and `depth_km = depth_mean / 1000.0`.
5. Group concurrent same-day deployments into day-clusters by `ind[:8]`, retaining clusters with `>= 15` qualifying trains.

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying day-cluster, fit OLS `ln(pausedur) ~ 1 + ln(duration) + depth_km + vspeed_mean + pitch_mean + odba_rms` and extract the partial elasticity `b_dur`. Compute the equal-cluster mean `b_cluster`.
2. **Inference (seed `20261224`):**
   - Exact `2^K` two-sided cluster sign-flip `p_cluster`.
   - `500`-shift circular-shift `p_shift` (within each cluster sorted by `(ind, sfromtot)`, circularly shift `ln(pausedur)` by a random offset in `1..n-1`, refit OLS, average across clusters, two-sided `(ge + 1) / 501`).
   - 95% cluster-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (deep foraging `depth_last >= 200 m`):** Same partial OLS restricted to `depth_last >= 200.0 m` (`>= 15` trains/cluster).
   - **`G2` (click count `ln(ClickN)`):** Replace `ln(duration)` with `ln(ClickN)` (requiring finite `ClickN > 0`).
   - **`G3` (all-`BP` rows):** Same partial OLS on all deduplicated `BP` `RC -> RC` trains without the `sfromtot < t_sonar` cut.
4. **Verification:** `--self-test` (null synthetic -> `p_cluster > 0.10`; true `+0.25` elasticity -> `b_cluster > 0.18`, `p_cluster < 0.01`; depth-confounded train duration with zero true partial slope -> `|b_cluster| < 0.06`, `p_cluster > 0.10`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying cluster/row counts and `b_cluster` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`)

- **`RC_DUR_COUPLED_PAUSE`:** `|b_cluster| >= 0.08`, `p_cluster <= 0.025`, `p_shift <= 0.025`, AND persists (same sign, `p_cluster <= 0.05`) under both `G1` (`depth_last >= 200 m`) and `G2` (`ln(ClickN)`).
- **`NOT_SUPPORTED`:** `p_cluster > 0.05` OR `p_shift > 0.05` OR `|b_cluster| < 0.03`.
- **`INCONCLUSIVE`:** Otherwise.
