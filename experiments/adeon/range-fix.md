# The range was projected twice

**A fault in our own programs made hunting whales slightly too near. We scored all four merged pages again. No verdict changes.**

@GusevV1987 [found it](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637) while reading #2150. Correction by @abarsegov, with a Claude Code agent, on 2026-12-23.

**A second fault turned up later the same day:** [one echo in five does not fit](echo-check.md) the place it gave. The planned verdicts stay without those too.

## The fault

`lander.locate` returns the **horizontal** range of a whale. Four programs took it for the length of the straight path and turned it into a horizontal range a second time.

| Program | What it did | Now |
| --- | --- | --- |
| [`heading.py`](heading.py), [`strict.py`](strict.py), [`formation.py`](formation.py) | range times the cosine of the height above the horizon | the range as it is |
| [`vertical.py`](vertical.py), [`depth_checks.py`](depth_checks.py) | the depth formula needs the straight path and got the horizontal range | `deep`, which works from the horizontal range |

Half of the whales came out less than 2% too near. One in twenty, those high above the lander, came out 13 to 44% too near and too slow. Depths came out 4% too shallow at 1.5 km: a whale at 400 m was placed at 384 m.

**Not affected:** [clicks answered by neighbours](../../theories/failed/neighbour-clicks.md) and everything that uses directions alone. Dive starts use the range only to choose whales.

## Every planned number again

Same tracks, same seeds, same days. The old programs, run again, gave every published number exactly. 95% intervals.

| Page | Measure | Published | Right range |
| --- | --- | --- | --- |
| [Shared course](../../discoveries/shared-course.md) | Common velocity, 2019-2020 | +0.173 (0.062 to 0.263) | **+0.201 (0.076 to 0.308)** |
| | Opposite sides, must be below 0 | -0.259 (-0.341 to -0.098) | -0.284 (-0.392 to -0.104) |
| | Forecast of the next two minutes | +0.048 (-0.003 to 0.082) | +0.056 (-0.009 to 0.102), still not confirmed |
| | Neighbours, given the earlier course | +0.144 (0.005 to 0.253) | +0.134 (0.003 to 0.215) |
| [Side by side](../../discoveries/side-by-side.md) | Everyone in the recording | -0.496 (-0.602 to -0.281) | **-0.474 (-0.576 to -0.249)** |
| | Course from other recordings only | -0.435 (-0.539 to -0.238) | -0.474 (-0.566 to -0.249) |
| | Less strangers at the same places | -0.371 (-0.503 to -0.085) | -0.337 (-0.476 to -0.047) |
| [Shared depth](../../discoveries/shared-depth.md) | Same minute | +0.357 (0.152 to 0.794) | **+0.364 (0.165 to 0.796)** |
| | Towards the neighbours' depth | +0.131 (0.063 to 0.245) | +0.132 (0.066 to 0.248), swapped days p .051 both times |
| | Real pairs less strangers at the same ranges | +0.137 (-0.124 to 0.546) | +0.122 (-0.147 to 0.515) |
| [Group course](../../discoveries/group-keeps-course.md) | Neighbours, given the older course, 2017-2018 | +0.114 (0.045 to 0.285), p .033 | **+0.116 (0.057 to 0.255), p .019** |
| | Second planned test, later whales | +0.045 (-0.032 to 0.265) | +0.044 (-0.039 to 0.242) |
| | The same beyond the pooled course | +0.023 (-0.042 to 0.091) | +0.039 (-0.015 to 0.126), still nothing for certain |
| | Whales that ignore each other pass the test | 4, 40, 44 and 64 of 100 runs | 12, 35, 55 and 68 of 100 |
| | All seasons together: common velocity | +0.244 (0.170 to 0.310) | +0.266 (0.187 to 0.334) |
| | All seasons: same depth in one minute | +0.481 (0.304 to 0.636) | +0.482 (0.308 to 0.631) |
| | All seasons: neighbours beyond the pooled course | +0.013 (-0.030 to 0.056) | +0.023 (-0.024 to 0.077), still nothing |

Side by side at Savannah Deep, 33 pair-minutes, falls from -0.59 to -0.06. It never carried anything by itself.

## What to use

The published tables stay as they are, because other pages pin their checksums. [`corrected/`](corrected/) holds the same tables with the right range. **Use those for new work.**

**The column `range` is horizontal already**, in both sets, in metres along the sea surface from the lander to the whale. Do not take the height or the depth out of it once more. The straight path is the root of `range`² plus the square of the height above the lander.

## Work by others that starts from our tables

We ran their programs on the corrected tables, with the check of the checksum taken out in a scratch copy. Their verdicts stay.

| Page | Published | Right range |
| --- | --- | --- |
| [Two depth forecasts](../../theories/failed/depth-disagreement.md), 2019-2020 | 95 of 155 won, passed | 95 of 154 won, passed |
| 2017-2018 | 69 of 150 won, failed | 71 of 152 won, failed |
| [Fresh or remembered neighbours](../../theories/current/depth-refresh.md): saving over memory, (m/s)² | +0.0075 (-0.0014 to 0.0225) | +0.0066 (-0.0014 to 0.0199) |
| saving over the whale's own history | +0.0169 (0.0041 to 0.0359) | +0.0149 (0.0031 to 0.0320) |
| [A newcomer](../../theories/current/newcomer.md): odds of leaving, farther newcomer | 0.88 (0.45 to 1.56) | 0.87 (0.45 to 1.56) |
| nearer newcomer | 0.50 (0.19 to 1.00) | 0.49 (0.19 to 0.98) |
| [Weight of single days](../../discoveries/shared-course-leverage.md): opposite sides, every day alike | -0.214 (-0.344 to -0.069) | -0.296 (-0.453 to -0.136) |
| all pairs, every day alike | +0.064 (-0.108 to 0.222) | +0.086 (-0.138 to 0.273) |

[#1954](https://github.com/DenisSergeevitch/whales2human/pull/1954) uses the distances directly and moves more. @AndreyBobrov ran it on the corrected tables: near neighbours -0.036 m/s (-0.133 to +0.036) as published, -0.002 (-0.103 to +0.078) now. Their reading stays, not shown.

Outputs: [ours](corrected/outputs.txt), [theirs](corrected/others.txt).
