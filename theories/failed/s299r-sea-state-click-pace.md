# T-2927 · Does Sea State Alter Regular Search-Click Pace or Train Duration? (`S299R` Strictly Pre-Exposure Baseline)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `2,241` strictly pre-exposure deduplicated `RC` trains with finite `SeaState` and `Swell` on `14` tags / `12` Norway day-clusters, adding `SeaState` worsened out-of-day LODCO forecasts of `ln(ICI_med)` by `−1.653%`, `3/12` positive clusters, exact `p_cluster = 0.0215`, `p_perm = 0.6786`, 95% CI `[−3.020%, −0.500%]`; `Swell` gave `−2.159%`, `ln(duration)` gave `−0.375%`, and `depth >= 200 m` gave `−1.335%`). **Power limit:** failing the frozen LODCO rule does **not** exclude a modest sea-state effect (post hoc real-row power is `6.0%` at `+0.10` and `37.0%` at `+0.20` per sea-state unit); the day-clustered partial slope 95% CI is `[−0.0509, +0.0464]` `ln ICI` per sea-state unit.
- **Stage & Reuse:** Stage 3 (across-day / across-whale acoustic pace vs. environmental sea state; zero listener claim). Reuses `14` of the `15` Norway tags (`12` day-clusters; `sw17_186a` is dropped entirely because `SeaState` is missing on all `519` of its otherwise-eligible trains) from [T-2472](../current/s299r-search-to-buzz.md), [T-2674](s299r-post-buzz-recovery.md), and [PR #2743](https://github.com/DenisSergeevitch/whales2human/pull/2743) (still open).
- **Frozen plan:** [experiments/s299r-sea-state-click-pace/plan.md](../../experiments/s299r-sea-state-click-pace/plan.md) (committed at `78437f20c` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s299r-sea-state-click-pace/score.py) (`--self-test` PASS: noise `−0.434%`, planted `+0.15 * SeaState` gives `+36.260%`, `p_perm = 0.0099`) · [check.py](../../experiments/s299r-sea-state-click-pace/check.py) (pure-Python stdlib Gaussian elimination, 4/4 LODCO evaluations verified, max abs diff `1.066e-14 < 1e-9`)

## 1. Method and Prior Published Result

Isojunno et al. (2021) used `SeaState` as an ambient-noise proxy on this same `S299R` dataset, reporting both a tentative `2` to `7 dB` rise in first-click apparent level (§3.3) and **an earlier model of initial inter-click interval and log click rate of regular trains against sea state** (accepted manuscript, lines 169–170, 229–249, 298–307, and Table 2). Because Isojunno et al. define click rate as the inverse of median ICI, their `log(CR)` is the **same quantity** as our primary target `ln(ICI_med)` with the sign reversed (`-ln(ICI_med)`). In that prior model, sea state received support on log click rate at the `0.83%` level with slightly lower rates at shallow surface angles, but the authors noted the model was not robust and saw no clear pattern in the raw data after controlling for depth. Our test differs by restricting to trains **before the first sonar exposure** only (`2,241` deduplicated `RC` trains with finite `SeaState` and `Swell` across `12` day-clusters; each tag cut strictly before its first `CAS`/`HPS`/`MPS` sonar row, deduplicated on `(ind, sfromtot)`), conditioning on a **full 3D body-movement baseline** (`[depth_first, vspeed_mean, pitch_mean, odba_rms, fluken, ln(duration)]`), and evaluating **out-of-day generalization** via Leave-One-Day-Cluster-Out (LODCO) ridge regression (`lambda = 1.0`, unpenalized intercept, fold-internal z-scoring `ddof = 1`), paired with exact `2^12` day-cluster sign-flip `p_cluster` (on `dMSE`) and a `500`-permutation cluster-mean shuffle null (`p_perm`, seed `20261224`).

## 2. Results (LODCO Ridge, `lambda = 1.0`)

| Analysis | Trains | Clusters | `M0` MSE | `M1` MSE | Equal-Cluster `rel_gain` | Pooled `rel_gain` | Positive Clusters | Mean `beta` | Exact `p_cluster` | Perm `p_perm` | 95% Cluster CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1: ln(ICI_med) ~ SeaState`** | 2,241 | 12 | 0.100627 | 0.101905 | **−1.653%** | −1.406% | 3/12 | +0.0046 | 0.0215 | 0.6786 | `[−3.020%, −0.500%]` |
| Secondary `S1: ln(ICI_med) ~ Swell` | 2,241 | 12 | 0.100627 | 0.102959 | −2.159% | −1.702% | 5/12 | +0.0125 | 0.3682 | 0.8104 | `[−5.241%, +0.169%]` |
| Secondary `S2: ln(dur) ~ SeaState` | 2,241 | 12 | 0.996409 | 1.000603 | −0.375% | −0.494% | 3/12 | −0.0271 | 0.0444 | 0.3832 | `[−0.679%, −0.046%]` |
| Guard `G1`: `depth >= 200 m` (`P1`) | 1,298 | 11 | 0.146700 | 0.150003 | −1.335% | −0.462% | 5/11 | +0.0207 | 0.2129 | 0.6028 | `[−3.145%, +0.147%]` |

## 3. Missing `SeaState` Audit by Tag and Post-Hoc Power Check (Added 2026-12-25 After Review)

### Missing `SeaState` on Pre-Exposure `RC` Trains

Across the `3,976` deduplicated strictly pre-exposure `BP` `RC` trains across all `15` tags, `SeaState` is blank/`NA` on `1,204` trains. With every other filter applied (`depth_first`, kinematics, `duration > 0`, `0.20 <= ICI_med <= 2.50`), `3,232` trains drop to `2,241` scored trains across **`14` tags** (`sw17_186a` loses all `519` trains and disappears; `sw17_182a` drops from `160` to `9`):

| Tag | Pre-Exposure `RC` (`miss SeaState`) | Other Filters OK -> Scored |
| --- | ---: | ---: |
| `sw16_126a` | 221 (0) | 130 -> 130 |
| `sw16_130a` | 196 (18) | 140 -> 125 |
| `sw16_131a` | 389 (305) | 261 -> 59 |
| `sw16_134a` | 100 (0) | 66 -> 66 |
| `sw16_134b` | 165 (0) | 137 -> 137 |
| `sw16_135a` | 290 (0) | 246 -> 246 |
| `sw16_136a` | 195 (0) | 148 -> 148 |
| `sw17_180a` | 141 (15) | 129 -> 115 |
| `sw17_182a` | 192 (181) | 160 -> 9 |
| `sw17_182b` | 180 (21) | 155 -> 135 |
| `sw17_184a` | 261 (16) | 229 -> 216 |
| `sw17_186a` | 588 (588) | 519 -> 0 |
| `sw17_186b` | 385 (26) | 283 -> 259 |
| `sw17_188a` | 256 (34) | 242 -> 209 |
| `sw17_191a` | 417 (0) | 387 -> 387 |
| **Total** | **3,976 (1,204)** | **3,232 -> 2,241 (14 tags)** |

### Post-Hoc Power Check on Real Rows and Day-Clustered Slope CI

*Chosen after seeing the frozen results above:* Because LODCO predicts left-out day-clusters (comparing across days/whales where real between-day variance is much larger than in the synthetic `--self-test`), we ran a `200`-run power check on the real `2,241` rows by shuffling day-cluster means of `SeaState`, adding `beta * SeaState_sh` to the real `ln(ICI_med)`, and applying the frozen `P1` conditions (`rel_gain >= 1%`, `p_cluster <= 0.01`, `>= 9/12` positive clusters):

- At `beta = +0.10` per sea-state unit (~`10.5%` longer ICI): passed in **`12/200` (`6.0%`)** of runs.
- At `beta = +0.20` per sea-state unit (~`22%` longer ICI): passed in **`74/200` (`37.0%`)** of runs.
- Day-cluster bootstrap (`2,000` resamples) of the pooled partial OLS slope (`ln(ICI_med) ~ SeaState` controlling kinematics): **`+0.0054`**, 95% CI **`[−0.0509, +0.0464]`** per sea-state unit (bivariate: `−0.0540`, CI `[−0.1060, +0.0234]`).

## 4. Interpretation

Neither `SeaState` nor `Swell` improved out-of-day forecasts of regular search-click pace (`ln ICI_med`) or train duration (`ln duration`) on strictly pre-exposure `S299R` trains beyond concurrent 3D kinematics; all four evaluations worsened held-out MSE (`−0.38%` to `−2.16%`, `p_perm >= 0.38`). Because the LODCO rule has low power on `12` day-clusters (`6%` at `+0.10` and `37%` at `+0.20` per sea-state unit), **failing the frozen rule does not by itself exclude a sea-state effect**; the tighter empirical bound comes from the day-clustered partial slope 95% CI of `[−0.0509, +0.0464]` `ln ICI` (~`±5%`) per sea-state unit. Note also that LODCO and cluster-mean shuffling compare across days and whales rather than purely within one whale.
