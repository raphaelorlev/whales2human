# Frozen Plan · Asymmetry (Skewness) of Bottom-Phase Regular Search-Click Interval Distributions Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-bottom-click-rate-skewness`
- **Stage:** Stage 3 (within-dive bottom-phase search-click interval distribution shape across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
- **Question:** Within the foraging bottom phase (`z >= 0.75 * max_dive_z`) of deep dives (`max_dive_z >= 200 m`), is the distribution of `ln(ICI)` (consecutive full-record `usual()` intervals in `(0.20, 2.50] s`) systematically **right-skewed** (`+`, long-interval search tail) or **left-skewed** (`−`, short-interval approach/acceleration tail) across all 7 global regions, as measured by the Bowley quartile skewness `S_Q = (Q75 + Q25 - 2 * Q50) / (Q75 - Q25)`?
- **Closest prior result & distinguishing observation:** Closest to `T-2972` (ascent vs. descent click-interval jitter on the same `S429C` 118 listed tags across 7 regions) and `T-2973` (dive duration vs. bottom click pace on `S429C`); measuring within-dive quartile skewness of `ln(ICI)` in the bottom phase (and guarding against boundary truncation with `G3` `0.30..1.50 s`) distinguishes a symmetric log-normal search rhythm from a systematically asymmetric long-search-tail (`S_Q > 0`) or short-approach-tail (`S_Q < 0`) distribution.

## 1. Click Filtering and Bottom-Phase Extraction (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Within each dive, retain strictly consecutive full-record click pairs `(i, i+1)` where both clicks are `usual()`, both satisfy `z >= 0.75 * max_dive_z`, and `0.20 < t[i+1] - t[i] <= 2.50 s`.
4. Require `>= 40` valid bottom intervals in a dive and `IQR(ln ICI) = Q75 - Q25 > 0` (linear quantiles).
5. Compute `S_Q = (Q75 + Q25 - 2 * Q50) / (Q75 - Q25)` on `ln(ici)` for each qualifying dive.
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Average `S_Q` across qualifying dives within each tag, then take the **equal-tag mean `s_tag`** and **equal-region mean `s_region`** (7 regions).
2. **Inference (seed `20261224`):** Two-sided tag sign-flip `p_tag` (`10,000` flips), exact `2^7` two-sided region sign-flip `p_region`, and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (moment skewness):** Standard third-moment skewness `mean((x - mu)^3) / sd^3` (`ddof = 0`) on `ln(ici)`.
   - **`G2` (deep core `z >= 0.85 * max_dive_z`):** Bowley `S_Q` restricted to `z >= 0.85 * max_dive_z` (`>= 40` intervals).
   - **`G3` (strict interior band `0.30 <= ICI <= 1.50 s`):** Bowley `S_Q` excluding extreme short (`0.20..0.30 s`) and long (`1.50..2.50 s`) tails to verify skewness is not a window-boundary truncation artifact.
4. **Verification:** `--self-test` (symmetric log-normal ICIs -> `p_tag > 0.10`; right-skewed mixture -> `s_tag > 0.15`, `p_tag < 0.01`; left-skewed mixture -> `s_tag < -0.15`, `p_tag < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `s_tag`, and `s_region` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`BOTTOM_ICI_SKEWED`:** `|s_tag| >= 0.05`, `p_tag <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`) under both `G2` (`z >= 0.85 z_max`) and `G3` (`0.30..1.50 s`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `|s_tag| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
