# Cross-ocean replication and permutation-null audit of within-coda log-ICI profile transfer

Interpretation verdict: **`CANNOT_TELL`** (frozen pre-registered rule met numerically: `overall_verdict = SUPPORTED`, but post-hoc random-centroid and typeless-coda circularity controls added after scoring pass the same rule in 20/20 trials each, so the frozen `SUPPORTED` label does not separate whale structure from the way the labels are made; parent [T-2018](coda-profile-transfer.md) also uses interval-derived forms, and these controls were not run there). This is a reanalysis of familiar, previously examined catalogues (`S782M` and `S01`), not an independent biological replication on new recordings and not evidence of caller intent, listener response, or communication rules.

Follow-up to [T-2018](coda-profile-transfer.md) · @lebedevilya with Antigravity · 2026-12-25 (post-hoc controls added 2026-12-26) · [plan](../../experiments/coda-profile-transfer-cross-ocean/plan.md), frozen in `08470d1c83a8d2dd23d261c25d8b85e95ea35b99` (`08470d1c8`) · [scorer](../../experiments/coda-profile-transfer-cross-ocean/score.py) · [independent check](../../experiments/coda-profile-transfer-cross-ocean/check.py) · [results](../../experiments/coda-profile-transfer-cross-ocean/results.json) · [replay](../../experiments/README.md#cross-ocean-within-coda-profile-transfer).

## Summary across pre-registered subsets (frozen plan)

Using T-2018's exact within-coda log-ICI OLS slope (`b`, invariant to uniform tempo scaling), duplicate ICI collapse within `(date, group, form, nclicks)`, equal-date MAE, 10,000-draw date bootstrap (seed `52052`), and a 199-draw within-`(date, nclicks)` form-label permutation null (seed `52053`):

| Subset | Cells / Dates | Exact-form MAE | Count-only MAE | Zero MAE | Reduction vs count / zero | 95% date-bootstrap CI (count - exact) | Permutation `p_null` | Frozen rule verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `S782M_CLEAN_CONF80` (S782M clean, `codamax >= 0.80` (LODO)) | 701 / 106 | 0.083009 | 0.189007 | 0.340226 | +56.1% / +75.6% | [+0.089045, +0.123250] | 0.0050 (0/199; null mean +0.0489) | **SUPPORTED** |
| `S782M_ALL_CLEAN` (S782M all `clean` (LODO)) | 831 / 110 | 0.086468 | 0.174134 | 0.333827 | +50.3% / +74.1% | [+0.072793, +0.102277] | 0.0050 (0/199; null mean +0.0325) | **SUPPORTED** |
| `S782M_CROSS_DIALECT` (S782M `clean`, `BAL <-> HEL` (LODO + cross-region)) | 701 / 110 | 0.115584 | 0.255092 | 0.344215 | +54.7% / +66.4% | [+0.124232, +0.154576] | 0.0050 (0/199; null mean +0.0413) | **SUPPORTED** |
| `S01_ALL` (S01 non-noise `CodaType` (LODO)) | 604 / 97 | 0.060936 | 0.114664 | 0.151210 | +46.9% / +59.7% | [+0.040758, +0.066813] | 0.0050 (0/199; null mean +0.0180) | **SUPPORTED** |
| `S01_CROSS_CLAN` (S01 non-noise, `EC1 <-> EC2` (LODO + cross-clan)) | 307 / 76 | 0.095356 | 0.083585 | 0.080113 | -14.1% / -19.0% | [-0.024222, +0.000266] | 0.9450 (188/199; null mean -0.0019) | **FAILED_NULL** |

## Post-hoc control suite (added after scoring)

The three controls below were **added after scoring** in response to scientific review without altering the frozen `plan.md` or any primary numbers above. They overturn the naive biological reading of the frozen `SUPPORTED` rule, identify a genuine exploratory day-to-day variation signal within forms, and explain the `S01_CROSS_CLAN` failure.

### 1. Random-centroid and typeless-coda circularity control (20 trials, added after scoring)

For each click count `n`, we pick random codas equal in number to the catalogue's form count for that `n`, assign every coda to its nearest centroid in relative-ICI Euclidean space, and run the exact same `exact_form` vs `count_only` LODO MAE reduction and 199-draw within-`(date, nclicks)` permutation check. We run this both on real codas (seed `52060`) and on **typeless shuffled-interval codas** where each ICI column is independently permuted across codas of the same `nclicks` (seed `52062`), destroying all real coda types:

| Dataset | Synthetic control | Trials | Mean MAE (exact vs count) | Reduction vs count (mean [min, max]) | Mean reduction vs zero | Max `p_null` (199 perms) | Pass 5% & `p <= 0.05` |
| --- | --- | ---: | --- | --- | ---: | --- | ---: |
| `S782M_CLEAN_CONF80` | Real codas + random centroids | 20 | 0.070986 vs 0.184860 | +61.3% ([+52.5%, +67.0%]) | +80.3% | `0.0050` (20/20 at `0.0050`) | 20/20 |
| `S782M_CLEAN_CONF80` | Typeless shuffled-ICI codas + random centroids | 20 | 0.134901 vs 0.367333 | +63.2% ([+51.0%, +68.2%]) | +73.6% | `0.0050` (20/20 at `0.0050`) | 20/20 |
| `S01_ALL` | Real codas + random centroids | 20 | 0.049295 vs 0.109462 | +54.9% ([+47.7%, +62.0%]) | +69.0% | `0.0050` (20/20 at `0.0050`) | 20/20 |
| `S01_ALL` | Typeless shuffled-ICI codas + random centroids | 20 | 0.098465 vs 0.184587 | +46.5% ([+39.6%, +53.1%]) | +54.7% | `0.0050` (20/20 at `0.0050`) | 20/20 |

Even completely **typeless** codas with randomly placed centroids achieve ~47–63% LODO MAE reduction and `p_null = 0.0050` on every single trial (20/20 in both `S782M_CLEAN_CONF80` and `S01_ALL`). Nearest-centroid labels group codas of similar shape, and the log-ICI slope `b` is computed from that same shape, so such labels can forecast `b` on another day without any real coda types. The catalogue labels are also derived from the intervals. A pass therefore fits both whale-specific forms and grouping by shape alone, which makes the biological interpretation ambiguous.

**These trials show that the rule can pass on shuffled data, not that it must pass for every interval-derived partition.** In [review of #3182](https://github.com/DenisSergeevitch/whales2human/pull/3182) the maintainer labelled `S01` codas by the parity of `floor(10000 × first gap / sum of gaps)` and, with the same held-date scoring, got MAE `0.100794` vs `0.101614` across 706 cells, short of the required 5% improvement (reported there, not rerun here). The catalogue's own interval-derived labels also fail in `S01_CROSS_CLAN`.

### 2. Day-shuffle exploratory control (200 draws, added after scoring)

To test whether codas of the same catalogue form vary from day to day beyond chance, we deal the codas of each `(form, nclicks)` anew across the `(date, group)` cells of that form (200 draws, seed `52061`, preserving exact cells and cell sizes) and compare `True days` LODO `exact_form` MAE against `Shuffled days` MAE:

| Dataset | True days MAE | Shuffled days MAE (mean [min, max]) | True - Shuffled | Shuffled `>=` True | Empirical `p` |
| --- | ---: | --- | ---: | ---: | ---: |
| `S782M_CLEAN_CONF80` | 0.083009 | 0.068104 ([0.059470, 0.076920]) | +0.014905 | 0/200 | `0.0050` |
| `S01_ALL` | 0.060936 | 0.039965 ([0.034086, 0.045712]) | +0.020971 | 0/200 | `0.0050` |

In both catalogues, true-day LODO error (`0.083009` in `S782M_CLEAN_CONF80`, `0.060936` in `S01_ALL`) is strictly larger than every single one of 200 day-shuffled draws (`0.068104` and `0.039965`, `0/200`, `p = 0.0050`). This is an **exploratory positive finding** (added after scoring): codas assigned to the same form are more similar within the same recording day than across different days, so within-form day-to-day variation exceeds chance.

### 3. EC1 donor-size subsampling control (300 draws, added after scoring)

In `S01_CROSS_CLAN`, 189/256 `EC1` target cells are predicted from only 2–6 `EC2` donor codas across 2–3 donor days. On those exact same 256 `EC1` target cells, full within-`EC1` LODO achieves `exact_form` MAE `0.075954` vs `0.096409` count-only (+21.2%) and `0.083590` zero (+9.1%). When we subsample donors **within `EC1` itself** (300 draws, seed `52063`) to match `EC2`'s exact donor-day counts and codas-per-day per `(form, nclicks)`:

- Mean subsampled within-`EC1` MAE is `0.089861` vs `0.099093` count-only (+9.0%) and `0.083360` zero (-7.8%).
- The frozen 5% rule (`>= 5%` reduction vs both `count_only` and `zero`) passes in only **27/300 (9.0%)** of within-`EC1` draws (216/300 vs count-only, 27/300 vs zero).
- Thus, the `S01_CROSS_CLAN` `FAILED_NULL` result is primarily a **low donor-power** artifact driven by tiny `EC2` donor samples rather than proven cross-clan non-transfer.

## Key findings (frozen primary audit + post-hoc interpretation)

1. **Frozen primary rule met numerically in both catalogues, but the circularity controls pass too, so the interpretation is `CANNOT_TELL`.**
   - **`S782M_CLEAN_CONF80`** (3487 unique vectors from 5291 rows after excluding 412 contaminated, 1380 with `codamax < 0.80`, 1 bad-interval, and 11 duplicate vectors): across 701 cells on 106 dates (16 years), `exact_form` equal-date MAE is **0.083009** vs **0.189007** (`count_only`, +56.1%) and **0.340226** (`zero`, +75.6%). Date-bootstrap 95% CIs are [+0.089045, +0.123250] vs count-only and [+0.232772, +0.281639] vs zero. Exact-form wins 567/701 cells vs count-only and 599/701 vs zero, passes all 16 year and 106 date omissions (min gain vs count-only 0.101822), and beats all 199 within-`(date, nclicks)` permutations (`p_null = 0.0050`). However, the post-hoc random-centroid circularity control reproduces comparable reductions even on typeless shuffled-ICI codas.
   - **`S01_ALL`** (8117 unique vectors from 8719 rows after excluding 600 `-NOISE` rows and 2 duplicate vectors, with mixed `dd/mm/yyyy` and `dd-mm-yyyy` dates parsed): across 604 cells on 97 dates (10 years), `exact_form` equal-date MAE is **0.060936** vs **0.114664** (`count_only`, +46.9%) and **0.151210** (`zero`, +59.7%). Date-bootstrap 95% CIs are [+0.040758, +0.066813] vs count-only and [+0.074044, +0.107859] vs zero. Exact-form wins 418/604 cells vs count-only, has sign agreement 81.5% vs 68.0%, passes all 10 year and 97 date omissions, and beats all 199 permutations (`p_null = 0.0050`). Again, typeless shuffled-ICI codas with random centroids pass the same rule on 20/20 trials.

2. **Label-quality audit (`S782M_CLEAN_CONF80` vs `S782M_ALL_CLEAN`).**
   - Retaining lower-confidence clean rows (`codamax < 0.80`) increases coverage from 701 to 831 cells (106 to 110 dates) while slightly degrading `exact_form` MAE from 0.083009 to 0.086468 and reducing the relative gain over `count_only` from +56.1% to +50.3%. Both meet the frozen rule numerically (`p_null = 0.0050`), consistent with higher-confidence cluster assignments lying closer to their cluster centroids.

3. **Cross-group splits (`S782M_CROSS_DIALECT` vs `S01_CROSS_CLAN`).**
   - **`S782M_CROSS_DIALECT` (`BAL <-> HEL`):** Across 701 cells on 110 dates, predicting Balearic from Hellenic donors (and vice versa, with same-date exclusion) achieves `exact_form` MAE **0.115584** vs **0.255092** (+54.7%) and **0.344215** (+66.4%), `p_null = 0.0050`. Both directions gain: `BAL` targets (331 cells, 71 dates) gain 0.141415 vs count-only; `HEL` targets (370 cells, 41 dates) gain 0.134634.
   - **`S01_CROSS_CLAN` (`EC1 <-> EC2`):** **`FAILED_NULL`**. Across 307 cells on 76 dates, `exact_form` MAE (**0.095356**) is *worse* than both `count_only` (**0.083585**, -14.1%) and `zero` (**0.080113**, -19.0%), with 95% CIs [-0.024222, +0.000266] vs count-only and [-0.028838, -0.001804] vs zero, and `p_null = 0.9450` (188/199 permutations beat or matched observed). Breakdown shows an asymmetry: predicting `EC1` from `EC2` (256 cells across 70 dates, drawn from only 6 `EC2` donor dates) loses against both baselines (`gain_vs_count = -0.015541`, `gain_vs_zero = -0.015107`), while predicting `EC2` from `EC1` (51 cells across 6 dates) beats `count_only` (+0.032210) but still loses to `zero` (-0.016823). As shown by the post-hoc `EC1` donor-size subsampling control above, this failure is primarily explained by low donor power (`189/256` `EC1` cells have only 2–6 `EC2` donor codas on 2–3 days; matching that sample size within `EC1` passes the 5% rule in only `9.0%` of draws).

4. **Why the permutation null alone was insufficient.**
   - Under within-`(date, nclicks)` form-label permutation, the mean null `gain_vs_count` is positive in `S782M_CLEAN_CONF80` (+0.048919), `S782M_ALL_CLEAN` (+0.032520), `S782M_CROSS_DIALECT` (+0.041282), and `S01_ALL` (+0.017984) because equal-date averaging over the subset of donor dates where a form appears differs structurally from taking the median across all forms on all donor dates. Although observed gains beat all 199 permutations (`p_null = 0.0050`), random centroids on typeless codas *also* beat all 199 permutations (`p_null = 0.0050`) because permuting labels breaks the geometric link between centroid assignment and slope `b`, whereas any unpermuted ICI-space partition preserves it.

## Limits and next test

- **Circularity leaves the frozen transfer claim ambiguous (`CANNOT_TELL`).** Both `S782M` (`codatype`, model-based clustering of relative ICIs) and `S01` (`CodaType`, catalogue classification from relative click timing) derive form labels from the same inter-click intervals whose log-slope is scored. The post-hoc random-centroid labels passed on real and on typeless shuffled-ICI codas in 20/20 trials each, so a pass alone cannot show whale-specific form structure. Not every interval-derived partition passes (see the parity labels above and `S01_CROSS_CLAN`). Parent [T-2018](coda-profile-transfer.md) also uses interval-derived forms; these controls were not run there.
- **Low donor power in `S01_CROSS_CLAN`.** With only 6 `EC2` dates (and 2–6 donor codas on 2–3 days for 189/256 `EC1` target cells), even within-`EC1` prediction fails the 5% rule in most subsampled draws, so `S01_CROSS_CLAN` cannot distinguish cross-clan non-transfer from sparse-donor noise.
- **Exploratory day-to-day variation and next test.** The post-hoc day-shuffle control shows genuine day-to-day variation in slope `b` within a catalogue form (`p = 0.0050` in both catalogues). Testing whether that variation reflects caller identity, social context, or recording conditions — or testing profile transfer non-circularly — requires new recordings with independent non-acoustic labels (e.g., caller-grouped longitudinal sequences or contextual/behavioral tags) fixed independently of the scored intervals.

## Data

- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, OSF CC BY-SA 4.0), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, Project CETI / DSWP), SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- No source rows or coordinates are included; only code and aggregate summary JSON are published.
