# Frozen Plan · Within-Whale Coupling Between Dive Duration and Bottom-Phase Click Pace Beyond Max Depth (`S429C`)

- **Branch:** `research/s429c-dive-duration-vs-bottom-pace`
- **Stage:** Stage 3 (within-whale dive-level foraging pace vs. dive duration across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
- **Question:** Within a single tagged sperm whale (`>= 6` qualifying deep dives), do longer foraging dives (`ln dive_dur`, measured from first to last click of the dive) have systematically slower (`+`) or faster (`−`) bottom-phase regular search clicks (`mean_ln_ici_bot`), controlling for maximum dive depth (`max_dive_z_km`) via within-tag partial OLS (`mean_ln_ici_bot ~ 1 + ln_dive_dur + max_dive_z_km`)?

## 1. Click Filtering and Dive-Level Extraction (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Retain deep dives with `max_dive_z >= 200.0 m`, `dive_dur = t[-1] - t[0] >= 300.0 s`, and `>= 20` valid consecutive full-record `usual()` bottom intervals (clicks `i` and `i+1` consecutive in the full dive record, both `usual()`, both `z >= 0.75 * max_dive_z`, and `0.20 < t[i+1] - t[i] <= 2.50 s`).
4. For each qualifying dive, record `ln_dive_dur = ln(dive_dur)`, `max_dive_z_km = max_dive_z / 1000.0`, and `mean_ln_ici_bot = mean(ln(ici))`.
5. Retain tags with `>= 6` qualifying dives, `SD(ln_dive_dur) > 1e-6`, `SD(max_dive_z_km) > 1e-6`, and within-tag `R^2(ln_dive_dur, max_dive_z_km) < 0.95` (preventing near-collinearity blowup).
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each qualifying tag, fit OLS `mean_ln_ici_bot ~ 1 + ln_dive_dur + max_dive_z_km` and extract the partial slope `b_tag_i` on `ln_dive_dur`. Aggregate to **equal-tag mean `b_tag`** and **equal-region mean `b_region`**.
2. **Inference (seed `20261224`):** Two-sided tag sign-flip `p_tag` (`10,000` flips), `500`-shift within-tag circular-shift null (`p_shift`, circularly shifting `mean_ln_ici_bot` against `(ln_dive_dur, max_dive_z_km)` inside each tag's time-ordered dive sequence), exact `2^R` region sign-flip `p_region`, and 95% tag-bootstrap CI (`2,000` resamples).
3. **Guards:**
   - **`G1` (bivariate OLS):** Unadjusted `mean_ln_ici_bot ~ 1 + ln_dive_dur` (no depth covariate).
   - **`G2` (Spearman rank `rho`):** Within-tag Spearman `rho(ln_dive_dur, mean_ln_ici_bot)` (inputs rounded to `1e-12`).
   - **`G3` (all `clall.txt` tags):** Include unlisted tags (explicitly noting that unlisted `S429C` tags include the 32 sonar-exposed tags).
4. **Verification:** `--self-test` (AR(1) dive null -> `p_shift > 0.10`; planted `+0.25` slope -> recovers `~+0.25`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `b_tag`, and `b_region` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`DIVE_DUR_PACE_COUPLED`:** `|b_tag| >= 0.05`, `p_tag <= 0.01`, `p_shift <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`) under `G1` (bivariate).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `p_shift > 0.05` OR `|b_tag| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
