# Can a test see a click shift and still underestimate its size?

T-3145 · [#3515](https://github.com/DenisSergeevitch/whales2human/pull/3515) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Public plan](https://github.com/raphaelorlev/whales2human/blob/f31cd8259f8be1ede6bc925e51094d55c7809879/experiments/heard-prefix/plan.md)

**Yes.** With a 2.2 ms shift timed from past assigned clicks, the all-pairs score reached uncorrected p ≤ .05 in **63 of 64** simulations. Its 95% upper limit fell **below 2.2 ms in all 64**. With the original model of the response the same limit covered 2.2 ms every time. This qualifies how far we can apply the numerical limit. The real-pair finding remains unchanged.

## What a simulated listener can know

[T-3145](../../theories/failed/heard-click.md) asked if one hunting whale shifts its next click with the beat of another. It used clicks recorded off Florida and estimated how long sound would take to travel. Its test found no clear shift in the real pairs. The 1.25 ms upper limit for a shift from every neighbour came from a particular model of the response.

Suppose B clicks a quarter of a second after an A click reaches it. If A's next click comes half a second after its last, B was halfway through that cycle. If it takes a full second, B was only a quarter of the way through. The scorer can see the next arrival. B cannot yet use it when making a decision at its own click.

We kept the scorer unchanged. We paired B with tracks from **other dates** on the same recorder and planted the same nominal shift with two different timing rules.

* **Completed cycle** uses the parent's reconstructed beat. It includes beats fitted retrospectively between marked clicks and uses the length of the interval containing B's click.
* **Past assigned clicks** starts at the latest A mark available by the modeled decision time. Estimate the period from the median of the seven preceding gaps in the assigned, non-echo click list. Let it run for one predicted period. No contribution if that period has expired or cannot be estimated.

For example, the 2.2 ms plant adds up to 2.06 ms per active neighbour to the next interval in the table, allowing for the original model's attenuation. Its sign and size depend on phase. The rules can differ in which moments receive a contribution, the last beat they use and the period. Neither is a claim about how a whale times its response. A whale could adjust later. The track labels, positions and eligibility of B's clicks still use retrospective information.

## What the upper limit covers

The [original calculation](../heard-click/plan.md#two-questions-corrected-together-holm) takes the excess squared shift E over the time slides and their standard deviation SD. It reports U = √(max(0, E + 1.645 SD) / 0.50) in milliseconds, with no limit below −2 SD. We ask whether U is below the known amplitude. A useful 95% upper limit should rarely do that. We set the decision at seven misses in 64 simulations, probability .0403 at a 5% miss rate. Separately we count p ≤ .05 on the all-pairs score, before the parent's two-test correction. Detection and size answer different questions.

| Timing rule | Nominal shift | Mean E (ms²) | p ≤ .05 | Median U (ms) | U below shift |
| --- | ---: | ---: | ---: | ---: | ---: |
| No shift | 0 | +0.113 | 3/64 | 1.037 | 0/64 |
| Completed cycle | 2.20 ms | +2.964 | 64/64 | 2.628 | 0/64 |
| **Past assigned clicks** | **2.20 ms** | **+1.042** | **63/64** | **1.749** | **64/64** |
| Completed cycle | 1.25 ms | +1.021 | 64/64 | 1.701 | 0/64 |
| Past assigned clicks | 1.25 ms | +0.403 | 31/64 | 1.275 | 28/64 |

All sets scored and all produced limits. In the primary 2.2 ms comparison, U ran from 1.323 to 2.125 ms for past clicks against 2.306 to 2.893 ms for completed cycles. Every paired change in coverage went the same way. The paired mean change in E was −1.922 ± 0.062 ms² (1.96 standard errors across seeds). At 1.25 ms it was −0.618 ± 0.033 ms². This uncertainty covers simulation draws **on these same tracks**. It cannot describe variation between populations or animals.

Removing the heaviest encounter separately in each simulation still gave 64/64 misses for past clicks at 2.2 ms versus 0/64 for completed cycles. The heaviest group usually began on 9 September 2018. The [summary](summary.txt) includes both analyses and every failure count.

![The 64 upper limits for past clicks are all below the 2.2 ms planted shift. Those for completed cycles and for the denominator-only diagnostic are all above it.](limits.png)

## Is the next interval alone responsible?

**It cannot explain this difference on its own.** After inspecting the first nine pairs of 2.2 ms simulations we [specified a diagnostic](diagnostic-plan.md). Keep the original reconstructed beats and the original times when a phase is available. Change just the period used inside the cosine to the median of seven prior beat lengths in that run, falling back to the original at the start. The limit still covered 2.2 ms in 64/64 simulations. Mean E fell by only 0.206 ± 0.027 ms². This control still uses hindsight.

Even on the same unperturbed B times the two main clocks often give different inputs. With nominal travel times, the completed cycle was available at 58.3% of 76,397,337 simulated queries, the past estimate at 62.2%, and both at 48.9%. Where both were present the mean cosine of the phase difference was 0.623 (1 means identical). The past estimate was available more often overall. It followed a different set of arrivals. We have not isolated the contributions of missed beats, stray marks and run selection.

## What is left of the real result?

The [real score](../heard-click/results/score.txt) is still +0.343 ms² with p = .104. Even the lowest E from a 2.2 ms past-click simulation was larger (+0.422 ms², seed 351434, p = .067). At 1.25 ms, **25/64** past-click simulations scored at or below +0.343, against **0/64** for completed cycles. These are descriptive checks. The planted sets have about 13,400 pair-minutes against 10,981 real ones and their partners came from different days.

Thus the 1.25 ms figure is conditional on how the response was modeled. This exercise neither demonstrates a real response nor supplies a replacement limit. A new limit needs calibration with a specified model of which clicks reach B and which ones the analysis retains. See the [guide to chance and power](../../theories/current/chance-summary.md).

## Replay and checks

The [saved worlds](worlds.csv) and [period diagnostic](divisor.csv) contain only simulation summaries. Reproduce the counts, paired differences and omissions with Python 3.11+ from the repository root. [Independent check](check.py) also requires NumPy. The optional plot uses Matplotlib.

```sh
E=experiments/heard-prefix
python3 -I "$E/summary.py"
python3 -I "$E/check.py"
python3 -I "$E/plot.py" "$D/limits.png"
```

For the full run place the four original Parquet files from [@lemonleks's T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in an external directory `$D`. Use BLE2017-501, BLE2018-508, BLE2018-384 and BLE2019-705. Both generators verify [13 SHA-256 values](../heard-click/inputs.csv) and the original code and exclusion lists. Tested with Python 3.13.15, NumPy 2.3.5 and DuckDB 2.0.1. The full commands below write to your external directory. Omit `--last` to try one seed. No manual choices.

```sh
python3 -I "$E/run.py" "$D" --verify
python3 -I "$E/run.py" "$D" --seed 351400 --last 351463 > "$D/worlds.csv"
python3 -I "$E/diagnostic.py" "$D" --seed 351400 --last 351463 > "$D/divisor.csv"
```

The [parent replay](baseline.txt) checks all four deployment counts and the first no-shift and 2.2 ms runs of seeds 300 and 400. Our first inventory mistakenly counted 766 minutes with positions on BLE2017-501. The parent counts 731 with usable changes. We corrected the count before either gate or any new simulation. Both gate results agree with the published values to four decimal places.

An independent Codex agent computed the phase from the literal prefix of a synthetic train and reconstructed the displaced times. Changing future A clicks left earlier decisions unchanged. On seed 351400 a separate scalar implementation of the past-click plant, using the same loader and downstream scorer, also recovered 13,439 pair-minutes, E = 1.412800 ms² and U = 1.930133 ms. Dropping the heaviest encounter left 9,297 pair-minutes and U = 2.008486 ms. The [diagnostic](diagnostic.py) checks that disabling its denominator change recovers all 2,018 displaced B tracks of that seed exactly.

The original recordings are [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by the University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI. We use @lemonleks's derived [minute and click tables](../../tools/whale-minutes.md) with @abarsegov's tracking and @sergey-nechaev's [simulation and scorer](../heard-click/heard.py). These tables incorporate the orientation corrections and omit flagged days here. We excluded the T-1545 reserve, the listed coda files and the duplicate recorder period before selecting click rows. The [nearby dates caveat](../heard-click/results/reserve.txt) remains. No source clicks, new encounters or real pair scores.

### Metadata update on 26 December 2026

[T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) corrected nine `jasco_dolphin` values for Virginia Canyons. The site used here is Blake Escarpment and the day filter uses only `kind`. We retain the original manifest and accept the exact updated `days.csv` at 62bb1fb3d too. The parent counts and both calibration checks reproduced unchanged. [#3637](https://github.com/DenisSergeevitch/whales2human/pull/3637) keeps the original 13-file manifest and adds a verified snapshot fallback to the parent fetch routine. The scorer and the independent arithmetic check share the same two exact program pins. Running both branches together exposed an older single-version check in check.py, now corrected. No fetching is needed here.
