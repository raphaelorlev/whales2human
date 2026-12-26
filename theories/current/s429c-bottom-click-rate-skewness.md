# T-2974 · Bottom-phase search-click interval skewness splits by region rather than holding universally (`S429C`)

- **Verdict:** `INCONCLUSIVE` (Stage 3; zero listener claim)
- **PR:** [#2974](https://github.com/DenisSergeevitch/whales2human/pull/2974)
- **Frozen plan:** [`experiments/s429c-bottom-click-rate-skewness/plan.md`](../../experiments/s429c-bottom-click-rate-skewness/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-bottom-click-rate-skewness/score.py) · [`check.py`](../../experiments/s429c-bottom-click-rate-skewness/check.py) (pure Python stdlib, max diff `1.110e-16`)
- **Dataset:** `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 regions; SHA-256 verified at runtime; Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project, cited in [`SOURCES.md`](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales); note that `T-2677` already used these tags and bottom-phase intervals)

## Plain-language summary

When a sperm whale reaches the bottom phase of a deep foraging dive (`z >= 0.75 * max_dive_z`), are its regular search-click intervals (`ln(ICI)`) systematically right-skewed (occasional long search gaps) or left-skewed (frequent short approach accelerations) everywhere in the world? Across all `118` listed tags (`838` deep dives) in `S429C` (reusing the same tags and bottom-phase intervals examined in `T-2677`), the equal-tag average Bowley quartile skewness is mildly positive (`s_tag = +0.0477`, `74/118` tags positive, `p_tag = 0.0004`, 95% CI `[+0.0235, +0.0726]`), while the equal-region mean across all 7 regions is essentially zero (`s_region = +0.0030`, `p_region = 0.9531`, only `3/7` regions positive). Because the frozen global rule requires both `|s_tag| >= 0.05` and the same sign in at least `5/7` regions, the global universality hypothesis is **`INCONCLUSIVE`**. **Noticed after scoring (not pre-registered in the plan):** the regional means split sharply between Dominica (`+0.1100`, `29/32` pos), Gulf of Mexico (`+0.0769`, `20/26` pos), and Azores (`+0.0655`, `19/30` pos) on the positive side vs. Mediterranean (`-0.1018`, `0/8` pos), Norway (`-0.0838`, `2/9` pos), Kaikoura (`-0.0307`, `1/6` pos), and Delaware (`-0.0152`, `3/7` pos) on the negative side.

## Observed results vs. guards

All intervals are strictly consecutive click pairs `(i, i+1)` from the full sorted dive record (never depth-filtered before `diff(t)`) where both clicks pass `usual()` (`g_prev > 0.2 s` and `g_next > 0.2 s`) and both lie in the target depth band (`>= 40` valid intervals per dive, `IQR > 0`).

| Spec | Cohort | Tags | Dives | `s_tag` | `s_region` | `p_tag` | `p_region` | Pos tags | Pos regions | 95% tag-boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Bowley `S_Q`, `z >= 0.75 z_max`, `(0.20, 2.50] s` | 118 | 838 | `+0.0477` | `+0.0030` | `0.0004` | `0.9531` | `74/118` | `3/7` | `[+0.0235, +0.0726]` |
| **`G1` (moment)** | Third-moment skewness, `z >= 0.75 z_max` | 118 | 838 | `+0.5699` | `+0.2056` | `0.0001` | `0.4844` | `80/118` | `3/7` | `[+0.3998, +0.7312]` |
| **`G2` (deep core)** | Bowley `S_Q`, `z >= 0.85 z_max`, `(0.20, 2.50] s` | 118 | 837 | `+0.0470` | `+0.0020` | `0.0014` | `0.9844` | `76/118` | `3/7` | `[+0.0206, +0.0735]` |
| **`G3` (interior band)** | Bowley `S_Q`, `z >= 0.75 z_max`, `0.30..1.50 s` | 118 | 838 | `+0.0701` | `+0.0318` | `0.0001` | `0.2969` | `86/118` | `4/7` | `[+0.0476, +0.0925]` |

### Regional breakdown (`P1` primary Bowley `S_Q`, noticed after scoring)

| Region | Tags | Dives | Recorded Sex Codes (`ListOfTagsUsed.txt`) | Mean `S_Q` | Pos tags |
| :--- | ---: | ---: | :--- | ---: | ---: |
| Dominica | 32 | 224 | `25 F, 4 AF, 2 JM, 1 UN` | `+0.1100` | `29/32` |
| GoM | 26 | 141 | `17 UN, 8 F, 1 M` | `+0.0769` | `20/26` |
| Azores | 30 | 313 | `29 UN, 1 F` | `+0.0655` | `19/30` |
| Delaware | 7 | 20 | `7 M` | `-0.0152` | `3/7` |
| Kaikoura | 6 | 24 | `6 PM` | `-0.0307` | `1/6` |
| Norway | 9 | 67 | `9 M` | `-0.0838` | `2/9` |
| Mediterranean | 8 | 49 | `8 UN` | `-0.1018` | `0/8` |

## Strongest limitation & next decisive test

- **Strongest limitation:** The regional split was noticed after scoring (the frozen plan had no test for between-region differences), and the three right-skewed regions (`Dominica`, `GoM`, `Azores`) account for `88/118` listed tags (`74.6%`), pulling the pooled equal-tag mean positive even when `4/7` regions are negative. Sex is recorded as `UN` (unknown) for all `8` Mediterranean tags and `29/30` Azores tags (`ListOfTagsUsed.txt`), and Kaikoura's typical bottom interval (`0.52 s`) is shorter than Azores' (`0.55 s`), so any body-size or baseline-click-rate explanation remains an **untested idea**.
- **Next decisive test:** Pre-register a test of regional differences on independent deployments or test within-region body size (via measured IPI) and dive depth as predictors of bottom-phase `S_Q`.

## Reproduction

```bash
python experiments/s429c-bottom-click-rate-skewness/score.py --self-test
python experiments/s429c-bottom-click-rate-skewness/score.py --data-dir /path/to/s429c --json-out t2974.json
python experiments/s429c-bottom-click-rate-skewness/check.py --data-dir /path/to/s429c --score-json t2974.json
```
