# Pacific 4-click codas replicate the Mediterranean fixed-ms advantage, carried by uneven 4-click rhythms (`T-2124` follow-up)

- **Status:** Pre-registered exploratory follow-up to [T-1427](weber.md), [T-1843](../failed/weber-all-clans.md), and [T-2124](weber-mediterranean.md) on untouched `S02` 4-click Pacific codas ([S02](../../SOURCES.md#s02-pacific-codas)) and `S19A` Dominica DTAG codas carrying the `Focal == 1` tag label ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Plan:** Pre-registered and frozen in [plan.md](../../experiments/weber-4click-audit/plan.md) (`a2870ba40`) before scoring.
- **Verdict:** **`REPLICATES_FIXED_MS_4CLICK`** (meets all pre-registered replication criteria on `S02` 4-click codas, with important rhythm-evenness and per-clan caveats detailed below).
- **Owner:** @lebedevilya with Antigravity · 2026-12-25.

## Question

In the Mediterranean catalogue (`S782M`, [T-2124](weber-mediterranean.md)), as-marked timing scatter favoured fixed milliseconds (`M_ms`) over fixed percentage (`M_pct`) on 4-click codas (`+0.34815 [+0.21694, +0.53688]`, `beta_fit = +0.3560`, or `+0.27097 [+0.19287, +0.35249]` without `2006-08-09`), whereas 5–10-click codas reversed to `-0.05795 [-0.13464, +0.02274]` (`beta_fit = +0.6019`). Because [T-1843](../failed/weber-all-clans.md) scored Pacific `S02` strictly on 5–10-click codas, all **4-click** `S02` codas across the 7 Pacific clans remained untouched. Here we test whether `T-2124`'s 4-click fixed-ms advantage (`delta_nll > +0.02`, 95% CI `> 0`, lower `beta_fit` than 5–10 clicks) replicates in `S02` 4-click codas and examine 4-click vs 5–10-click scaling in `S19A` Dominica codas labelled `Focal == 1` under the exact `T-2124` LODO Gaussian NLL framework.

## Result (`REPLICATES_FIXED_MS_4CLICK`)

1. **Untouched `S02` 4-click codas replicate `T-2124`'s fixed-ms advantage and lower `beta_fit`:**
   - Across all 7 Pacific clans (`S02_NC4_ALL`: `104` dates, `172` groups, `2,576` calls, `7,728` gaps), fixed-ms beats fixed-% by **`delta_nll = +0.22734 [+0.13101, +0.35553]`** (`81/104` dates, equal-date `+0.20665`, LODO `beta_fit = +0.2720` vs `T-1843`'s 5–10-click `+0.422`).
   - Excluding Regular (`S02_NC4_NON_REG`: `97` dates, `165` groups, `2,516` calls), fixed-ms still beats fixed-% by **`delta_nll = +0.22996 [+0.12740, +0.35031]`** (`75/97` dates) with **`beta_fit = +0.2699`** — sharply below `T-1843`'s 5–10-click non-`REG` result (`delta_nll = +0.00201 [-0.09302, +0.10622]`, `beta_fit = +0.489`). Tightening the group threshold to `T-1843`'s `n >= 8` (`S02_NC4_MIN8`, `2,253` calls) strengthens the advantage to `+0.27865 [+0.16978, +0.40145]` (`beta_fit = +0.2217`).
2. **Crucial mechanistic caveat — uneven vs even 4-click split and within-clan heterogeneity:**
   - The Pacific 4-click fixed-ms advantage is carried by **uneven 4-click rhythms** (`S02_NC4_UNEVEN`, `ratio >= 1.3`, `2,052` calls: `+0.29536 [+0.17964, +0.43344]`, `66/81` dates, `beta_fit = +0.2112`, uneven `pos_beta = +0.3885`).
   - **Even 4-click codas lean the other way, but this is not settled:** `S02_NC4_EVEN` (`ratio < 1.3`, `43` dates, `49` groups, `524` calls) gives **`-0.13194 [-0.25717, -0.00615]`** (`15/43` dates, `beta_fit = +0.8895`) as planned. That interval ends just below zero, and it crosses zero once the coarsely timed 1992–93 calls are left out: `-0.07220 [-0.16682, +0.02052]` ([timing-grid sensitivity](#timing-grid-sensitivity-added-after-scoring)).
   - **Within individual clans**, `S02_NC4_PALI` is the only non-`REG` clan whose 95% CI clears zero (`+0.08968 [+0.05654, +0.12123]`, `12/13` dates, `beta_fit = +0.0849`); `REG` leans strongly fixed-ms (`+0.40399 [-0.01014, +1.27608]`, `6/7` dates) while `FP`, `SH`, `SI`, `RI`, and `PO` all span zero individually. The pooled `S02_NC4_NON_REG` gain (`+0.22996`) exceeds every individual non-`REG` clan because pooling wide-ratio uneven 4-click rhythms across clans widens the predicted-gap dynamic range, where `M_pct` heavily penalizes residuals on short gaps (mirroring Mediterranean `3+1` codas in `T-2124`).
3. **Dominica DTAG codas labelled `Focal == 1` (`S19A`):**
   - `Focal` is a label in the tag table. The flag alone cannot establish that one whale made every call: `109` flagged rows match a flagged row on another tag within 2 ms. The frozen plan calls these rows single-caller.
   - `S19A_FOCAL_NC4` is underpowered (`2` dates, `3` groups, `34` calls; descriptive point estimate `+0.74180`, `2/2` dates, `beta_fit = -0.3740`, identical under `DROPBOTH`), so `S19A` cannot independently confirm or refute a 4-click vs 5–10-click contrast.
   - Powered `S19A_FOCAL_NC5_10` (`13` dates, `38` groups, `1,121` calls) shows a modest, non-significant fixed-ms lean (`+0.05940 [-0.08002, +0.15266]`, `8/13` dates, `beta_fit = +0.3962`, median RMS `11.56 ms`, MAD `8.26 ms`, uneven `pos_beta = +0.6031`), consistent with `S19A_FOCAL_ALL_4_10` (`+0.07207 [-0.05885, +0.16332]`) and virtually unchanged when dropping both rows of all cross-tag `<= 2 ms` duplicate pairs (`S19A_FOCAL_NC5_10_DROPBOTH`: `+0.06667 [-0.06719, +0.15769]`; `S19A_FOCAL_ALL_4_10_DROPBOTH`: `+0.07981 [-0.04403, +0.17204]`).

| Subset | Dates | Groups | Calls | Gaps | `NLL(M_ms)` | `NLL(M_pct)` | `NLL(M_fit)` | `delta_nll` (`pct - ms`) [95% CI] | Equal-date `delta_nll` (dates `> 0`) | LODO `beta_fit` | Median RMS / MAD | Uneven `pos_beta` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| **`S02_NC4_ALL`** (primary, all 7 clans) | 104 | 172 | 2,576 | 7,728 | 4.70531 | 4.93265 | 4.68114 | **`+0.22734 [+0.13101, +0.35553]`** | `+0.20665` (`81/104`) | `+0.2720` | `19.37 / 13.63 ms` | `+0.3885` |
| **`S02_NC4_NON_REG`** (6 non-`REG` clans) | 97 | 165 | 2,516 | 7,548 | 4.71448 | 4.94444 | 4.69077 | **`+0.22996 [+0.12740, +0.35031]`** | `+0.21004` (`75/97`) | `+0.2699` | `20.39 / 14.56 ms` | `+0.3885` |
| `S02_NC4_MIN8` (`n >= 8`, `T-1843` cutoff) | 84 | 117 | 2,253 | 6,759 | 4.63111 | 4.90976 | 4.61549 | `+0.27865 [+0.16978, +0.40145]` | `+0.27259` (`72/84`) | `+0.2217` | `18.40 / 12.84 ms` | `+0.2538` |
| `S02_NC4_UNEVEN` (`ratio >= 1.3`) | 81 | 123 | 2,052 | 6,156 | 4.70152 | 4.99688 | 4.68771 | `+0.29536 [+0.17964, +0.43344]` | `+0.32295` (`66/81`) | `+0.2112` | `21.10 / 15.02 ms` | `+0.3885` |
| `S02_NC4_EVEN` (`ratio < 1.3`) | 43 | 49 | 524 | 1,572 | 4.75116 | 4.61921 | 4.62212 | `-0.13194 [-0.25717, -0.00615]` | `-0.15265` (`15/43`) | `+0.8895` | `16.05 / 10.72 ms` | — |
| `S02_NC4_REG` (Regular) | 7 | 7 | 60 | 180 | 3.98554 | 4.38953 | 4.08629 | `+0.40399 [-0.01014, +1.27608]` | `+0.64781` (`6/7`) | `-0.0493` | `12.88 / 9.62 ms` | — |
| `S02_NC4_FP` (Four-Plus) | 18 | 32 | 446 | 1,338 | 4.83839 | 5.00591 | 4.83841 | `+0.16752 [-0.19034, +0.70307]` | `+0.13321` (`8/18`) | `+0.3807` | `20.08 / 14.80 ms` | `+0.5259` |
| `S02_NC4_PALI` (Palindrome) | 13 | 27 | 612 | 1,836 | 4.61196 | 4.70165 | 4.61201 | `+0.08968 [+0.05654, +0.12123]` | `+0.09472` (`12/13`) | `+0.0849` | `24.09 / 16.68 ms` | `-0.0955` |
| `S02_NC4_PO` (Plus-One) | 9 | 14 | 199 | 597 | 4.57278 | 4.50346 | 4.50001 | `-0.06932 [-0.32073, +0.08508]` | `-0.11743` (`1/9`) | `+0.6866` | `17.33 / 12.34 ms` | `+0.4805` |
| `S02_NC4_RI` (Rapid Increasing) | 18 | 31 | 433 | 1,299 | 4.92084 | 4.91793 | 4.80497 | `-0.00291 [-0.17906, +0.17918]` | `-0.02692` (`11/18`) | `+0.5098` | `25.75 / 18.02 ms` | `+0.4299` |
| `S02_NC4_SH` (Short) | 26 | 45 | 605 | 1,815 | 4.73999 | 4.75964 | 4.66064 | `+0.01965 [-0.10941, +0.22389]` | `-0.07206` (`18/26`) | `+0.5124` | `17.05 / 12.35 ms` | `+0.7295` |
| `S02_NC4_SI` (Slow Increasing) | 13 | 16 | 221 | 663 | 4.38773 | 4.38921 | 4.38641 | `+0.00149 [-0.04284, +0.04553]` | `+0.00439` (`11/13`) | `+0.4930` | `11.77 / 9.12 ms` | `-0.0258` |
| `S19A_FOCAL_NC4` (`Focal == 1`, 4-click, `< 5` dates) | 2 | 3 | 34 | 102 | 4.42039 | 5.16219 | 4.35013 | `+0.74180` *(underpowered, `< 5` dates)* | `+0.53547` (`2/2`) | `-0.3740` | `12.03 / 13.86 ms` | — |
| `S19A_FOCAL_NC5_10` (`Focal == 1`, 5–10 clicks) | 13 | 38 | 1,121 | 4,584 | 4.54058 | 4.59998 | 4.50922 | `+0.05940 [-0.08002, +0.15266]` | `-0.01672` (`8/13`) | `+0.3962` | `11.56 / 8.26 ms` | `+0.6031` |
| `S19A_FOCAL_ALL_4_10` (`Focal == 1`, 4–10 clicks) | 13 | 41 | 1,155 | 4,686 | 4.53436 | 4.60643 | 4.50768 | `+0.07207 [-0.05885, +0.16332]` | `+0.00227` (`9/13`) | `+0.3776` | `11.76 / 8.29 ms` | `+0.6031` |
| `S19A_FOCAL_NC4_DROPBOTH` (drop-both sensitivity) | 2 | 3 | 34 | 102 | 4.42039 | 5.16219 | 4.35013 | `+0.74180` *(underpowered, `< 5` dates)* | `+0.53547` (`2/2`) | `-0.3740` | `12.03 / 13.86 ms` | — |
| `S19A_FOCAL_NC5_10_DROPBOTH` (drop-both sensitivity) | 13 | 37 | 1,073 | 4,392 | 4.55292 | 4.61958 | 4.52406 | `+0.06667 [-0.06719, +0.15769]` | `-0.00643` (`8/13`) | `+0.3777` | `11.76 / 8.29 ms` | `+0.5253` |
| `S19A_FOCAL_ALL_4_10_DROPBOTH` (drop-both sensitivity) | 13 | 40 | 1,107 | 4,494 | 4.54651 | 4.62632 | 4.52226 | `+0.07981 [-0.04403, +0.17204]` | `+0.01270` (`9/13`) | `+0.3589` | `11.90 / 8.70 ms` | `+0.5253` |

## Timing-grid sensitivity (added after scoring)

On dates from June 1992 to April 1993, `2,276` `S02` rows have gaps in steps of 12.5 ms rounded to 5 ms, `386` of them 4-click. @sergey-nechaev found this (draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)), and the maintainer asked for the check in review. The same scorer runs on the table without:

- **Coarse rows:** dated 1 June 1992 to 30 April 1993, with every positive gap within 0.051 ms of a multiple of 5 ms.
- **All rows of those months:** `2,632` rows, `443` of them 4-click.

Rows are removed before the other filters. Duplicates, groups and the even/uneven split are then worked out again.

| `delta_nll` [95% CI], calls / dates | As planned | Without coarse rows | Without June 1992–April 1993 |
| --- | --- | --- | --- |
| All 7 clans | `+0.22734 [+0.13101, +0.35553]`, 2,576 / 104 | `+0.25595 [+0.15225, +0.37486]`, 2,347 / 95 | `+0.25488 [+0.16141, +0.37779]`, 2,301 / 92 |
| Without Regular | `+0.22996 [+0.12740, +0.35031]`, 2,516 / 97 | `+0.25876 [+0.15166, +0.38389]`, 2,287 / 88 | `+0.25769 [+0.15277, +0.37808]`, 2,241 / 85 |
| Uneven | `+0.29536 [+0.17964, +0.43344]`, 2,052 / 81 | `+0.31142 [+0.19618, +0.44199]`, 1,928 / 76 | `+0.31084 [+0.19513, +0.44893]`, 1,923 / 75 |
| Even | `-0.13194 [-0.25717, -0.00615]`, 524 / 43 | `-0.07220 [-0.16682, +0.02052]`, 419 / 38 | `-0.08301 [-0.18097, +0.01503]`, 378 / 35 |

The planned verdict does not depend on these rows: both exclusions keep the fixed-ms advantage overall, without Regular and in uneven calls. The even result is a lean toward fixed-% whose interval crosses zero under both.

## Limits & Interpretation

- **Row hygiene:**
  - `S02` 4-click: `24,237` total rows → `3,277` eligible 4-click calls (`19,419` non-4-click, `726` missing type, `682` missing clan, `95` `<= 2 ms` duplicates, `36` bad date, `2` short/bad gap) → `2,576` calls in `172` groups of `>= 5` calls (`701` calls in smaller groups).
  - `S19A` (`Focal == 1` label, primary tag-day dedup): `3,933` total rows → `1,273` eligible calls (`2,510` non-focal, `72` tag-day `<= 2 ms` duplicates, `67` outside 4–10 clicks, `11` short/bad gap) → `1,155` calls in `41` groups (`118` in smaller groups). Under `DROPBOTH` sensitivity, `109` cross-tag duplicate rows and `15` within-tag duplicates are dropped (`1,107` calls in `40` groups).
- **Fitted power law still beats both extremes:** On `S02_NC4_ALL` (`4.68114` vs `4.70531` / `4.93265`, `beta_fit = +0.2720`) and `S02_NC4_NON_REG` (`4.69077` vs `4.71448` / `4.94444`, `beta_fit = +0.2699`), an intermediate sub-linear exponent (`~0.27`, uneven `pos_beta = +0.3885`) outperforms pure constant-ms and pure fixed-%.
- **As-marked catalogue scatter only:** Like `T-1427`, `T-1843`, and `T-2124`, these tables cannot separate biological timing noise from annotation/marking error or within-label subtype mixing (especially on short gaps of uneven 4-click codas) without sub-millisecond audio re-marking.
- **Next step:** Re-mark raw multi-sensor audio (Dominica/Mediterranean/Pacific) at sub-millisecond precision to test whether the uneven 4-click fixed-ms advantage (`beta_fit ~ 0.21–0.36`) reflects an additive click-marking floor on short gaps or genuine biological timing precision, and compare 4-click even vs uneven rhythms on fresh datasets with verified callers and `>= 10` dates of 4-click codas.

## Reproduce

Python 3.11+, standard library only. Obtain `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)) and `dswp-2014-2016-retagged-maor-2025.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment)) separately.

```sh
python3 -I experiments/weber-4click-audit/score.py \
  --s02 "$D/S02/pacific_coda_data.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --out experiments/weber-4click-audit/results.json

python3 -I experiments/weber-4click-audit/check.py \
  --s02 "$D/S02/pacific_coda_data.csv" \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
