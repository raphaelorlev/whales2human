# Which weak peaks should we keep?

**Recent direction did not reliably beat taking the loudest peaks.** In the first 18 mixtures, it selected 396 peaks also detected in the original clips. Taking the same number by level found 410. In nine Cape Hatteras mixtures the order reversed (115 to 108), but recent direction won in only four pairs. Adding an extra peak could also break several otherwise intact runs of six clicks.

T-3645 · [#3645](https://github.com/DenisSergeevitch/whales2human/pull/3645) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [First plan](../../experiments/weaker-arrivals/plan.md) · [Replay](../../experiments/weaker-arrivals/README.md) · [Chance and power](../current/chance-summary.md)

## Why look below the usual threshold?

In [#3615](https://github.com/DenisSergeevitch/whales2human/pull/3615), we added the sound of two different weeks recorded by the same four microphones. Some of the original marks disappeared. In an [initial check](../../experiments/weaker-arrivals/diagnostic.md) on the first three sites, 455 of 614 lost marks had no nearby peak even before checking direction. Lowering the energy threshold by half, about 3 dB, could bring back 249 of the 614. It also produced many weak peaks without a match in the unmixed sound.

We kept every strong mark. We accepted a weak peak if at least three strong detections came from within 3° of its direction in the previous eight seconds. The spacing check excludes a weak peak within 8 ms of a strong one, including a later one. Only the direction test itself uses the past alone. We did not use a regular rhythm or a known target in choosing peaks.

## Spend the same number of extra marks

The original detector sees each clip alone. An addition has support if it matches a detection in **either** original to within 1 ms and 3°, across all directions. Such a match may be an echo, another animal or noise. An unsupported peak may be a genuine click missed in isolation.

| Selector | First three sites, 18 pairs | Hatteras, 9 pairs |
| --- | ---: | ---: |
| Recent direction | 396/490 | 115/132 |
| Loudest first | 410/490 | 108/132 |
| Best agreement across microphones | 410/490 | 107/132 |
| Expected, matched by 1 dB band in each pair | 369.2/490 | 95.4/132 |
| Keep all weak candidates | 905/1,264 | 348/501 |

Against the loudest, the mean difference in supported additions per mixture was **−0.78** (95% range −1.72 to +0.17) in the first panel and **+0.78** (−0.33 to +2.00) at Hatteras. We resampled pairs within station. Neither met the required +1 or the positive lower limit. The within-band comparison suggests direction contains information beyond coarse level. It still did not justify choosing this rule over the strongest peaks. [Pair counts](../../experiments/weaker-arrivals/counts.csv) · [All controls and omissions](../../experiments/weaker-arrivals/result.txt).

## What a recovered peak can cost

A clean history preserves all six marks **and** has no intervening detection along the interpolated reference direction. On the first 18 mixtures, adding by direction recovered 122 clean histories but interrupted 72. Choosing by level recovered 117 and interrupted 32. At Hatteras these counts were 51 and 17 for direction, 28 and 5 for level.

All 17 interruptions at Hatteras were in the second clip of pair 25, beginning 360 s into the file of 10 August 2020 at 16:21:03 UTC. The five extra peaks each followed a mark by **30.44 to 31.63 ms**. Three had support even in that clip alone. The original track did not include them. A supported detection can still insert an unwelcome short interval.

![The five peaks occur at different times in the clip. Their 24 memberships overlap across 17 interrupted runs.](../../experiments/weaker-arrivals/overlap.png)

Across both panels, 33 added peaks interrupted 89 histories. Of these peaks, 21 had a corresponding detection in the original clip containing the history and none had a match in the other clip. Thirty followed an original mark within 120 ms. [Trace by peak](../../experiments/weaker-arrivals/inserts.txt). This pattern alone cannot identify an echo.

## A check on 12 further weeks

After inspecting the failures we tried excluding additions within 120 ms after a strong peak from the same direction, adapting an existing [tracker rule](../../experiments/whale-minutes/listen.py). It cut interruptions from 89 to 16 on the same mixtures. That prompted a [separate plan](../../experiments/weaker-arrivals/held-plan.md) for 12 other recordings on four different deployments.

| Added to the default detector | Added peaks | Supported | Restored clean histories | Interrupted | Final clean histories |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0 | 0 | 0 | 0 | 466/749 |
| Recent direction | 103 | 83 | 18 | 26 | 458/749 |
| Recent direction with exclusion | 92 | 77 | 18 | 2 | 482/749 |
| Loudest with the same exclusion and count | 92 | 83 | 7 | 0 | 473/749 |

**The additional rule failed its own criterion.** Compared with the original 466 clean histories, the mean gain with the exclusion was +2.96 percentage points, giving each of six pairs equal weight (pair bootstrap +0.62 to +5.41). But the plan required improvement on every pair. At Wilmington, 158 clean histories fell to 156. In one Hatteras pair, 187 stayed 187. Removing all three Hatteras pairs gave +3.80 points on the remaining three. The level comparison favoured direction for clean histories in three of six pairs, even though level recovered more individually supported peaks overall. [Every pair and omission](../../experiments/weaker-arrivals/held-results.txt).

Do not automatically insert a peak just because the direction was active. For tests of regular intervals, count the sequences broken by extra marks alongside the ones recovered. A next check needs independently labelled weak arrivals and track assignments before and after inserting them. These are controlled digital mixtures of unusually clear tracks. They cannot establish the true source, a listener's action or a field false-alarm rate.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences and ADEON, NOAA NCEI · [T-2986](../../tools/whale-minutes.md) by @lemonleks, detector and geometry by @abarsegov · [Waveform controls](../current/id-weakarray.md) by @alitsvin
