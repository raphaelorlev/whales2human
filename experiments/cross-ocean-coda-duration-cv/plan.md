# Frozen Plan · Scaling of Relative Coda Duration Variability with Click Count Across Three Oceans (`S02`, `S782M`, `S01`, `S19A`)

- **Branch:** `research/cross-ocean-coda-duration-cv`
- **Stage:** Stage 2 (within-date coda timing precision vs. click count; zero listener claim)
- **Sources:** All four pinned CSVs verified by SHA-256 at runtime (never committed to Git):
  - [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` (`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`)
  - [S782M](../../SOURCES.md#s782m-mediterranean-dialects) `med.csv` (`67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`, restricted to `codacontam == 'clean'`)
  - [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` (`53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, parsing both `DD-MM-YYYY` and `DD/MM/YYYY`)
  - [S19A](../../SOURCES.md#s19a-retagged-deployment) `S19A.csv` (`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, overlaps `S01`, `Focal in ('1', '1.0')`, excluding **both** copies whenever two tags claim one coda within `(date, m)` at `<= 0.002 s`)
- **Question:** If a coda's `m` inter-click intervals varied independently around their template, relative duration variability `V = SD(ln Duration)` would shrink with gap count as `m^{-1/2}` (log-log slope `beta = -0.50`). Conversely, if a coherent whole-coda tempo parameter scales all gaps together, `V` stays approximately invariant with `m` (`beta = 0.00`). What is the within-date log-log scaling exponent `slope(ln V ~ ln m)` across `S02`, `S782M`, `S01`, and `S19A`?

## 1. Eligibility and Cell Construction (Frozen)

1. Retain codas with `m >= 2` positive finite gaps (`nClicks >= 3`), valid normalized date, and non-empty `coda_type` excluding `*NOISE*`/`NOISE`/`#N/A`/`NA`. On `S782M`, retain only `codacontam == 'clean'`.
2. Group into `(date, group_key, coda_type, m)` cells with `n >= 10` codas:
   - `S02`: `group_key = clan_name`, `coda_type = coda_type`.
   - `S782M`: `group_key = date`, `coda_type = codatype`.
   - `S01`: `group_key = Unit` (or `date` if empty), `coda_type = CodaType`.
   - `S19A`: `Focal in ('1', '1.0')`, matched to `S01` modal tag date via `codaNUM2018`, excluding **both** copies of cross-tag duplicates within `(date, m)` at `max|ICI_a - ICI_b| <= 0.002 s`, `group_key = Tag`, `coda_type = guy_coda_type`.
3. For each cell `c`, compute `D_i = sum(ICI_i)` and relative duration spread `V_c = SD(ln D, ddof=1)` (require `V_c > 0`).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. Within each date `d` that has `>= 2` eligible cells spanning `max(m) - min(m) >= 2`, compute the within-date OLS slope `b_d = slope(ln V_c ~ ln m_c)`.
2. Aggregate to **equal-date mean `b_date`** across all qualifying dates in each catalogue.
3. **Inference (seed `20261224`):**
   - Two-sided date sign-flip `p_zero` testing `H0: b = 0.00` (coherent whole-coda tempo) AND `p_half` testing `H0: b = -0.50` (independent-gap averaging; exact `2^D` if `D <= 16`, else `10,000` flips).
   - 95% date-bootstrap CI (`2,000` resamples, linear quantiles).
4. **Guards:**
   - **`G1` (`min_ICI > 0.050 s`):** Exclude codas with any gap `<= 0.050 s`.
   - **`G2` (`IQR(ln D)`):** Replace `SD(ln D, ddof=1)` with `IQR(ln D)` (linear quantiles, requiring `IQR > 0`) to rule out outlier-duration leverage.
5. **Verification:** `--self-test` (independent log-normal gaps yield `b ≈ -0.50`, `p_zero < 0.01`, `p_half > 0.10`; coherent whole-coda tempo yields `b ≈ 0.00`, `p_half < 0.01`, `p_zero > 0.10`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and all `b_date` values across all 4 catalogues and both guards to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated Across the 3 Independent Oceans `S02`, `S782M`, `S01`)

- **`INDEPENDENT_GAP_AVERAGING`:** In `>= 2/3` oceans, `b_date <= -0.25`, `p_zero <= 0.0125`, 95% CI includes `-0.50`, AND persists (`b <= -0.25`, `p_zero <= 0.025`) under `G1` (`min_ICI > 0.050 s`).
- **`COHERENT_TEMPO_SCALING`:** In `>= 2/3` oceans, `b_date > -0.25`, `p_half <= 0.0125`, 95% CI excludes `-0.50`, AND persists (`b > -0.25`, `p_half <= 0.025`) under `G1` (`min_ICI > 0.050 s`).
- **`MIXED_OR_INCONCLUSIVE`:** Otherwise.
