# T-2931 · Scaling of Relative Coda Duration Variability with Click Count Across Three Oceans (`S02`, `S782M`, `S01`, `S19A`)

- **Frozen rule label:** **`COHERENT_TEMPO_SCALING`** (note: **this frozen `-0.50` rule does not separate independent gaps from coherent tempo** in these tables, because empirical permuted independent gaps give `-0.06` in `S02` and `+0.23` in `S01` and pass the full frozen gate in `285/300` permuted `S02` tables; `S01` `[+0.16, +1.76]` also exceeds the coherent `0.00` prediction. Post hoc comparison against empirical permuted gaps still supports dependence between gaps: `S02` `+0.2157` vs. `-0.06`, `S01` `+0.9059` vs. `+0.22–+0.23`, though caller/subtype mixtures remain possible.)
- **Stage & Reuse:** Stage 2 (within-date coda duration-variability scaling with click count; zero listener claim). Reuses the pinned catalogues `S02`, `S782M` (`codacontam == 'clean'`), `S01`, and `S19A` (`T-2459`, [T-2578](cross-ocean-gap-shuffle-audit.md), `T-2631`, `T-2673`); no new encounters. Note that [T-2578](cross-ocean-gap-shuffle-audit.md) already reported departure from gap independence in these catalogues via tempo-rhythm correlation; what `T-2931` adds (via its post hoc permuted-gap comparison and variance-ratio check) is a direct duration-variability / variance-sum test showing positive co-variation of gaps across click counts and within single named whales / `S19A` tag wearers.
- **Frozen plan:** [experiments/cross-ocean-coda-duration-cv/plan.md](../../experiments/cross-ocean-coda-duration-cv/plan.md) (committed at `b581f95bf` before scoring)
- **Code & independent verification:** [score.py](../../experiments/cross-ocean-coda-duration-cv/score.py) (`--self-test` PASS: independent gaps `b = −0.5062`, `p(0) = 0.0001`, `p(−0.5) = 0.7396`; coherent tempo `b = −0.0246`, `p(−0.5) = 0.0001`, `p(0) = 0.1256`) · [check.py](../../experiments/cross-ocean-coda-duration-cv/check.py) (pure-Python stdlib, 12/12 cohorts verified, max abs diff `1.221e-15 < 1e-9`)

## 1. Motivation & Method

Under an idealized equal-length, equal-variance independent-gap model, relative duration variability `V_c = SD(ln Duration, ddof=1)` (`Duration = sum(ICI_1..ICI_m)`) would shrink with gap count as `m^{-1/2}` (log-log slope `b = −0.50`), whereas uniform whole-coda tempo scaling gives `b = 0.00`. However, as review subsequently showed, real coda catalogues violate the equal-length/equal-variance assumption across coda types, so the frozen `b = −0.50` benchmark does **not** represent independent gaps in these tables (permuted independent gaps yield `-0.06` in `S02` and `+0.23` in `S01`). Within each `(date, group_key, coda_type, m)` cell (`n >= 10`, `m >= 2`) across `S02`, `S782M` (`codacontam == 'clean'`), `S01` (parsing both `DD-MM-YYYY` and `DD/MM/YYYY`), and `S19A` (`Focal in ('1','1.0')`, excluding **both** copies of cross-tag duplicates `<= 0.002 s`), we computed within-date OLS `slope(ln V_c ~ ln m)` on every date with `max(m) - min(m) >= 2`, aggregated to equal-date mean `b_date`, and tested both `H0: b = 0.00` (`p_zero`) and `H0: b = −0.50` (`p_half`) via date sign-flips plus 95% date-bootstrap CI (`2,000` resamples, seed `20261224`).

## 2. Results

### Primary (`SD(ln Duration)`, `ddof = 1`)

| Catalogue | Codas | Cells | Dates | Equal-Date `b_date` | `p(b = 0)` | `p(b = −0.5)` | 95% Date-Bootstrap CI | Frozen `COHERENT` Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **`S02` (Pacific)** | 10,989 | 368 | 80 | **+0.2157** | 0.0854 | **0.0001** | `[−0.0278, +0.4570]` | **PASS** |
| **`S782M` (Med., `clean`)** | 686 | 32 | 5 | **+0.2502** | 0.7500 | 0.1250 | `[−0.5069, +1.2237]` | Underpowered (`5` d) |
| **`S01` (Dominica)** | 2,139 | 34 | 9 | **+0.9059** | 0.0547 | **0.0039** | `[+0.1585, +1.7591]` | **PASS** |
| `S19A` (Dom. focal, overlaps `S01`) | 353 | 4 | 1 | −0.6608 | 1.0000 | 1.0000 | `[−0.6608, −0.6608]` | Underpowered (`1` d) |

### Guards (`G1`: `min_ICI > 0.050 s`, `G2`: `IQR(ln Duration)` Linear Quantiles)

| Guard / Catalogue | Codas | Cells | Dates | Equal-Date `b_date` | `p(b = 0)` | `p(b = −0.5)` | 95% Date-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `G1` `S02` `>50 ms` | 7,772 | 289 | 66 | **+0.1776** | 0.2388 | **0.0001** | `[−0.1058, +0.4567]` |
| `G1` `S782M` `>50 ms` | 376 | 19 | 3 | +0.7853 | 0.5000 | 0.2500 | `[−0.0822, +1.8138]` |
| `G1` `S01` `>50 ms` | 1,795 | 25 | 7 | **+0.3420** | 0.2812 | **0.0156** | `[−0.1179, +0.8835]` |
| `G1` `S19A` `>50 ms` | 0 | 0 | 0 | — | — | — | — |
| `G2` `S02` `IQR` | 10,989 | 368 | 80 | **+0.2815** | 0.0212 | **0.0001** | `[+0.0430, +0.5064]` |
| `G2` `S782M` `IQR` | 686 | 32 | 5 | +0.2026 | 0.7500 | 0.2500 | `[−0.7783, +1.1414]` |
| `G2` `S01` `IQR` | 2,139 | 34 | 9 | **+0.9075** | 0.0508 | **0.0039** | `[+0.1612, +1.9082]` |

## 3. Interpretation & Caveats

1. **Frozen `-0.50` rule does not separate the explanations:** Although the frozen rule returns `COHERENT_TEMPO_SCALING` (`S02` `+0.2157`, `p(−0.5) = 0.0001`; `S01` `+0.9059`, `p(−0.5) = 0.0039`; `S782M` `clean` `+0.2502`, `5` dates), passing the `-0.50` gate does **not** rule out independent gaps or demonstrate shared tempo: in review, permuting each gap position independently within each cell gave mean slopes of `-0.06` in `S02` (`-0.12` above `50 ms`) and `+0.23` in `S01` (`-0.16` above `50 ms`), and `285/300` permuted `S02` tables still passed the full frozen `COHERENT` gate (with the interval and `50 ms` guard included). In addition, `S01`'s 95% CI (`[+0.1585, +1.7591]`) lies above the `0.00` coherent-scaling prediction.
2. **Post hoc permuted-gap comparison and relation to [T-2578](cross-ocean-gap-shuffle-audit.md):** When compared against the empirical permuted-gap null rather than `-0.50`, observed slopes still exceed independent gaps (`S02` by `+0.28`, `S01` by `+0.68`–`+0.69`), supporting positive dependence between gaps. [T-2578](cross-ocean-gap-shuffle-audit.md) already reported departure from gap independence in these catalogues via tempo-rhythm correlation; what `T-2931` adds is a direct duration-variability / variance-sum comparison (including single named whales and `S19A` tag wearers below).
3. **Key caveat (multi-caller pooling):** `S02`, `S782M`, and `S01` pool unidentified callers within each `(date, group, coda_type)` cell, while single-wearer `S19A` has only `1` qualifying multi-length date (`0` at `>50 ms`). Consequently, excess duration-variability scaling can reflect **both** within-caller whole-coda tempo scaling (rubato) **and** between-caller or between-subtype tempo mixtures inside longer coda-type labels. Separating single-caller cross-length scaling from caller mixtures requires `>= 10` multi-length single-caller dates with independent localization.

## Post-Hoc Diagnostics (Added 2026-12-25 After Review by `@solucas1` and `@DenisSergeevitch`)

*Chosen after seeing the frozen results above:*

1. **Empirical independent-gap shuffle null replaces `-0.50`:** The theoretical `-0.50` slope assumes equal gap lengths and equal gap noise across coda types. Shuffling each gap independently across codas inside each cell (1,000 shuffles) gives an empirical independent-gap slope of **`-0.06`** in `S02` (observed `+0.216`, difference **`+0.28`**, 95% CI `[+0.18, +0.37]`) and **`+0.22`** in `S01` (observed `+0.906`, difference **`+0.69`**, 95% CI `[+0.40, +1.04]`), with `0/1,000` shuffles reaching the observed slope in either archive. The conclusion that gaps are not independent holds strongly against empirical gap shuffling, though comparing against `-0.50` overstates the magnitude.
2. **Within-cell variance ratio (`Var(duration) / sum_k Var(ICI_k)`, independent gaps = `1.0`), calculated by `@solucas1` ([comment 1](https://github.com/DenisSergeevitch/whales2human/pull/2931#issuecomment-8067108341), [comment 2](https://github.com/DenisSergeevitch/whales2human/pull/2931#issuecomment-8068553852), [comment 3](https://github.com/DenisSergeevitch/whales2human/pull/2931#issuecomment-8068582721)) and reproduced by [`variance_ratio.py`](../../experiments/cross-ocean-coda-duration-cv/variance_ratio.py):**
   - **Definition & averaging:** Computed on cells `(date, group, coda_type, m)` with `>= 10` codas and `m >= 3` gaps. Primary summaries are **geometric means** (`exp(mean_date(mean_cell(ln ratio)))`), reported beside plain arithmetic means (`mean_date(mean_cell(ratio))`). Named-whale `S01` excludes blank/`0`/`NA` `IDN` and `IDN == 9999` (`ZZZ`, 47 codas on 2016-04-12; including `9999` gives `1.62` geometric / `1.87` plain on `39` dates). **"Between neighbors"** applies the same ratio to consecutive-row differences inside each cell in file order (`sum((sum_k diff_k)^2) / sum(diff_k^2)`, which removes slow within-day tempo drift; file order is time order in `S19A` and mostly so in `S01`, unchecked in `S02`).
   - Command: `python experiments/cross-ocean-coda-duration-cv/variance_ratio.py --data-dir /path/to/coda_data`

| Cohort (`>= 10` codas/cell, `m >= 3` gaps) | Dates | Overall Geo. (Plain) | Neighbors Geo. (Plain) | Without `1+1+3` Overall Geo. (Plain) | Without `1+1+3` Neighbors Geo. (Plain) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `S02` (Pacific) | 146 | `2.10` (`2.57`) | `1.99` (`2.46`) | `2.10` (`2.57`) | `1.99` (`2.46`) |
| `S01` (Dominica) | 81 | `1.48` (`1.84`) | `1.32` (`1.65`) | `1.17` (`1.51`, 66 d) | `1.04` (`1.36`, 66 d) |
| `S01` named whales (excl. `IDN 9999`) | 38 | `1.59` (`1.83`) | `1.33` (`1.56`) | `1.19` (`1.43`, 27 d; CI `0.96–1.46`) | `1.02` (`1.25`, 27 d) |
| `S01` named whales (incl. `IDN 9999`) | 39 | `1.62` (`1.87`) | `1.36` (`1.61`) | `1.24` (`1.50`, 28 d) | `1.06` (`1.32`, 28 d) |
| `S19A` tag wearers (overlaps `S01`) | 13 | `2.02` (`2.28`) | `1.66` (`1.92`) | `1.48` (`1.87`, 8 d) | `1.21` (`1.60`, 8 d) |

   - Thus gaps co-vary positively **within individual whales** too, though in Dominica this is carried largely by `1+1+3` (without `1+1+3`, named-whale geometric mean drops to `1.19`, CI `[0.96, 1.46]`, which includes `1`, and between neighbors to `1.02`).
