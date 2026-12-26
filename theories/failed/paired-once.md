# Braking after a stretched ending lost to repeating the last movement

T-3336 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3336)

**Retire the forecast.** When the final gap in a five-click call
lengthened, we predicted that the listener would travel 10 cm less
in its current vertical direction. This saved 8.76 mm of absolute
error over a trend forecast (2.38%). Simply repeating the listener's
last depth change beat the adjusted forecast by 72.37 mm under the
[frozen equal-date rule](../../experiments/paired-once-plan.md).

In [T-2989](../current/paired-increment.md) one call could influence
18 rankings. Here each retained call gets one forecast with no overlap
between target windows on the same tag. This tests how far the whale
moves, including reversals. It leaves that earlier ranking result intact.

## Why the date matters

Mean absolute error in metres, smaller is better. H extrapolates half
the change between the last two five-second displacements. At one
second after the listener mark ends, rounded down to a tenth, predict
the next five seconds using H minus 0.10 times the sign of the latest
displacement if gap four exceeds gap three. Depth increases downward.
Each displacement compares median depth in the first and last seconds.

| 2015 | Calls | Stretched | H | With timing | Repeat last | Wins / ties / losses vs H |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 | 1 | .676395 | .651395 | .314751 | 1 / 3 / 0 |
| March 31 | 50 | 24 | .212033 | .210749 | .243790 | 13 / 26 / 11 |
| April 1 | 27 | 4 | .216682 | .216682 | .303182 | 2 / 23 / 2 |
| Equal dates | 81 | 29 | .368370 | .359609 | .287241 | 16 / 52 / 13 |

March 19 gets one third of the weight. Its only stretch supplied
8.33 of the 8.76 mm gain. Dropping that date leaves 0.64 mm and
reverses the comparison with persistence. **Post hoc**, weighting
all calls equally also reverses it (timing .234487, repeat .267091,
H .236514, always adjust .239385). These answer different questions
when one date supplies 50 calls. Neither establishes general superiority.

On March 31, S19A lines 2030 → 2315, the listener descended 1.047 m.
Adjusting 1.206 to 1.106 helped. At 2040 → 2325 it rose 0.117 m.
The adjustment overshot, moving −.084 to −.184 m. Even within this
date the gain differed between listener tags (−66.15 mm on 090a
and +10.48 mm on 090b).

## Attempts to disprove it

Always adjusting beat timing (.357933 m). Adjusting only without
stretch scored .366695, reversing the correction .385307 and shifting
the label one call within tag .363218. Moving the target back one
window still saved 7.69 mm over its own trend. That target includes
the call. Ordinary changes in speed could explain much of the gain.

Two of eight date sign flips reached the observed gain, the April
contrast effectively zero. This describes three dates, with dependent
calls. Gains ranged from 0.64 to 13.14 mm dropping one date and
0.43 to 11.54 mm dropping one retained call without replacement.

| Single change | Gain over corresponding trend, mm |
| --- | ---: |
| Means | 7.29 |
| Issue half a second earlier / later | −2.78 / 9.82 |
| Clock tolerance 0.10 s | 8.76 |
| Correction 5 / 20 cm | 5.88 / 10.25 |
| Trend multiplier 0 / 1 | 7.65 / 4.24 |
| Ten-second spacing / no thinning | 9.17 / 5.67 |

Only spacing changed membership. Ten seconds dropped 33 and added
12, no thinning added 42. Earlier issue alone reversed the gain.
Before scoring, planting H and the adjusted forecast as targets
gave the predicted extremes of −29.27 and +29.27 mm. Shifting
observed outcomes against motion by 10 and 20 cm on stretches
gave gains of 16.94 and 22.71 mm. These check sensitivity only.

## Which recordings support this?

The [Southern Ocean search](../../experiments/paired-once-archive.md)
identified no new qualifying pair. This exploratory replay uses
Dominica Sperm Whale Project observations via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06](../../SOURCES.md#s06-depth-and-posture) v2 on six tags.
We knew previous outcomes. S01 and simultaneous views share dates.
No training or holdout. The plan stayed unchanged.

Using [T-2670](paired-context.md), 245 clock and gap matches lost
107 to roles, four to disputed attribution and 11 to click count.
All 123 passed gap-label and sensor checks. Spacing removed 42.
Another mark started on the listener tag in 65 of 81 targets.
Wearer credit and a compatible nonfocal annotation on the other tag
cannot verify caller identity, direct arrival, hearing or causation.

[Replay and individual evidence](../../experiments/README.md#paired-once).
An independent calculation matched all 81 line pairs, issue ticks,
histories, flags, outcomes, forecasts and corresponding absolute errors
including the earlier H and timing controls within 1e-10.
Following the [listener guide](../current/listener-summary.md), keep
the persistence control and seek both endings on unused paired dives
across more dates with continuous raw audio, synchronized depth and
verified callers and arrivals. This test cannot rule out a response.
