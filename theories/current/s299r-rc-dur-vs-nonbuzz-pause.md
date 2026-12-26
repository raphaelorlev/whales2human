# T-2982 · Longer unfiltered regular click trains precede slightly longer non-buzz search pauses across 12 day-clusters (`S299R`, just below frozen 0.08 threshold)

- **Verdict:** `INCONCLUSIVE` (Stage 3; zero listener claim — positive across `12/12` **unfiltered** clusters at `p_cluster = 0.0005`, `p_shift = 0.0020`, but `b_cluster = +0.0799` misses the frozen `>= 0.08` magnitude gate by `0.00009`, and removing `415` unreliable short/high-rate trains leaves `11/12` in `P1` and `5/9` in deep `G1`)
- **PR:** [#2982](https://github.com/DenisSergeevitch/whales2human/pull/2982)
- **Frozen plan:** [`experiments/s299r-rc-dur-vs-nonbuzz-pause/plan.md`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/plan.md)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py) · [`check.py`](../../experiments/s299r-rc-dur-vs-nonbuzz-pause/check.py) (pure Python stdlib, max diff `2.907e-15`)
- **Dataset:** `S299R` (`s299r_supplement.csv`, deduplicated baseline **before the first sonar** `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `nextLabel == RC`, `0 < pausedur <= 60.0 s`, `12` day-clusters, `1,957` trains, of which `666` follow a no-sonar ship approach `NS`; SHA-256 verified at runtime; Isojunno et al. / 3S northern Norway DTAG archive cited in [`SOURCES.md`](../../SOURCES.md#s299r-regular-search-trains))

## Plain-language summary

In contrast to post-buzz silences (examined in open PR [#2981](https://github.com/DenisSergeevitch/whales2human/pull/2981)), regular search-click trains (`RC -> RC`, with in-dive pauses `<= 60 s`) before the first sonar show a consistent positive coupling between bout duration and subsequent pause duration across all `12/12` day-clusters in `S299R`. Controlling for depth (`depth_km`), vertical speed (`vspeed_mean`), body pitch (`pitch_mean`), and dynamic body acceleration (`odba_rms`), the frozen unfiltered equal-cluster elasticity is **`b_cluster = +0.0799`** (`12/12` positive, exact `2^12` `p_cluster = 0.0005`, `500`-shift `p_shift = 0.0020`, 95% cluster-bootstrap CI `[+0.0569, +0.1044]`; dropping the `666` post-`NS` trains gives `+0.078`, `12/12`). Similar unfiltered estimates appear in `G1` (`depth_last >= 200 m`: `+0.0777`, `9/9`, `p_cluster = 0.0039`), `G2` (`ln(ClickN)`: `+0.0591`, `11/12`, `p_cluster = 0.0010`), and `G3` (all-`BP`: `+0.0773`, `12/12`, `p_cluster = 0.0005`). Because `+0.079908` falls `0.000092` below the pre-registered `0.08` effect-size threshold, the frozen verdict is strictly **`INCONCLUSIVE`**. **Post hoc reliability check:** `415` of the `1,957` trains fail Isojunno et al.'s (2021) detector-reliability rule (`< 5` clicks or `> 5` clicks/s; `186` last `< 1 s` and `79` have `0` detected clicks). Removing those fragments raises `P1` to **`+0.154`** (`11/12` positive, `p = 0.001`), but weakens deep `G1` to **`+0.080`** with only `5/9` clusters positive (`p = 0.18`), showing that both the unfiltered `+0.08` magnitude and the `9/9` deep-cluster consistency depend on those short fragments.

## Observed results vs. guards

All rows are deduplicated on `(ind, sfromtot)` (keeping first), restricted to `Focal == TRUE`, `ExposureType == BP`, `label == RC`, `nextLabel == RC`, `0 < pausedur <= 60.0 s`, and (except `G3`) cut **before each tag's first `CAS`/`HPS`/`MPS` sonar row** (`666` of `1,957` trains follow a no-sonar ship approach `NS`; dropping post-`NS` trains gives `+0.078`, `12/12`).

| Spec | Model & cohort | Clusters | Trains | `b_cluster` | `p_cluster` | `p_shift` | Pos clusters | 95% boot CI |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (primary)** | Partial OLS on `ln(duration)` (given depth, vspeed, pitch, ODBA) | 12 | 1,957 | `+0.0799` | `0.0005` | `0.0020` | `12/12` | `[+0.0569, +0.1044]` |
| **`G1` (deep >= 200 m)** | Partial OLS on `ln(duration)`, `depth_last >= 200 m` | 9 | 1,127 | `+0.0777` | `0.0039` | `0.0020` | `9/9` | `[+0.0554, +0.1017]` |
| **`G2` (`ln(ClickN)`)** | Partial OLS on `ln(ClickN)` replacing `ln(duration)` | 12 | 1,878 | `+0.0591` | `0.0010` | `0.0020` | `11/12` | `[+0.0359, +0.0843]` |
| **`G3` (all-`BP`)** | Partial OLS on `ln(duration)`, all deduplicated `BP` rows | 12 | 3,282 | `+0.0773` | `0.0005` | `0.0020` | `12/12` | `[+0.0583, +0.0996]` |

### Post-Hoc Detection-Reliability Check (Added 2026-12-25 After Review)

*Chosen after seeing the frozen results above (values from the maintainer's review; no committed script computes this post hoc cut, whereas `score.py` and `check.py` reproduce and verify only the frozen unfiltered `P1`, `G1`, `G2`, and `G3` results):* Isojunno et al. (2021, §2.3, §3.1) excluded regular trains with `< 5` detected clicks or `> 5` clicks/s where the detector is unreliable. In `P1`, **`415` of `1,957` trains** fail that rule (`186` last `< 1 s`, `79` have `0` detected clicks). Excluding those unreliable fragments:
- `P1` increases to **`+0.154`** (`11/12` clusters positive, `p = 0.001`).
- Deep `G1` (`depth_last >= 200 m`) stays at **`+0.080`** (vs. `+0.0777` unfiltered), while its cluster consistency weakens from `9/9` to **`5/9` clusters positive (`p = 0.18`)**.
- Thus both the unfiltered `+0.08` slope magnitude and the apparent `9/9` deep-cluster consistency depend on those short fragments; the frozen verdict remains **`INCONCLUSIVE`**.

## Strongest limitation & next decisive test

- **Strongest limitation:** `415/1,957` unfiltered trains are unreliable short/high-rate fragments (`< 5` clicks or `> 5/s`), and removing them leaves deep foraging (`G1`, `>= 200 m`) non-significant (`5/9` positive, `p = 0.18`); furthermore, `RC -> RC` pause durations depend on the annotator's minimum pause cutoff defining separate `RC` bouts, and `S299R` covers only northern Norway.
- **Next decisive test:** Replicate the exact `RC` bout-length vs. pause-length elasticity (`ln(pause) ~ ln(bout_dur)`) directly from raw click timestamps in `S429C` across all 7 global regions under multiple fixed pause thresholds (`> 3 s`, `> 5 s`, `> 10 s`) to test whether pneumatic air-recycling recovery scales universally with bout length.

## Reproduction

```bash
python experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py --self-test
python experiments/s299r-rc-dur-vs-nonbuzz-pause/score.py --data-dir /path/to/s299r --json-out t2982.json
python experiments/s299r-rc-dur-vs-nonbuzz-pause/check.py --data-dir /path/to/s299r --score-json t2982.json
```
