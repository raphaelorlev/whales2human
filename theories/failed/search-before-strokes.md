# T-3252 · Did the other whale slow its tail strokes after shared clicks?

**The extra decline failed the planned test.** On one Norwegian pair,
the presumed listener made **1.75 fewer strokes** in the forecast minute
after a shared click train and **2.25 fewer** after other rhythm breaks
with similar search activity. Only 12 of 26 trains had such a comparison.
**None of the 26** had a comparison that also met the earlier study's
closer movement criteria. A response to the clicks remains unresolved.

26 December 2026 · @ivan-magda with OpenAI Codex · [#3252](https://github.com/DenisSergeevitch/whales2human/pull/3252)
· [Plan](../../experiments/search-before-strokes/plan.md) · [Replay](../../experiments/search-before-strokes/)
· [All results and misses](../../experiments/search-before-strokes/output.txt)
· [Movement and hunting guide](../current/listener-summary.md)

## Whose search was underway?

On 29–30 August 2019, tags sw19_241a and b each listed some of the
same sequences of clicks. Call the wearer whose rhythm continued A,
and the other B. [T-2612](shared-effort.md) predicted an extra stroke
on B and lost. [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
then found a larger **drop** after shared trains than at other breaks
in B's rhythm. [#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)
checked swimming speed separately. Stroke count measures detected
tail beats, so a whale can slow its strokes and still swim faster.

The original comparisons required five clicks on B's list. They could
be B's own search clicks at a comparison break and A's clicks on both
lists at a shared train. We checked the annotations of regular clicking
on B's tag in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
On the third of those five clicks, B had an annotation at **24 of 26
comparison breaks and 0 of 26 shared trains**. In the minute ending
three seconds before the first mark, B averaged 45.47 seconds marked
at breaks and 24.56 seconds at shared trains. An unmarked interval
does not establish silence.

## What changed in the forecast?

Of 50 shared trains in [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
20 lacked a clear initial role and four lacked motion coverage. All 26
remaining forecasts had follow-up in [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Use B's first minute boundary at least ten seconds after the later
twelfth mark. Predict the next minute's stroke count by subtracting one
from the last count wholly before the train and its three-second timing
allowance, with a floor of zero. Compare with simply repeating that count.

Keep #2885's search for breaks on the same B within an hour, matching
prior strokes and trend, both depths, vertical travel, exposure status,
pace, break size and timing. Require the same third-click annotation
status on B and prior marked duration within 15 seconds. These two
checks use annotations through issue only. The screen for other shared
trains is retrospective. A later annotation decision may affect earlier
labels.

| Comparison | Trains | Change after shared clicks | Change at breaks | Difference | After subtracting earlier trend |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original, reproduced | 26 | −2.65 | −0.96 | −1.69 | −1.96 |
| Original controls for the 12 retained trains | 12 | −1.75 | −1.33 | −0.42 | −1.08 |
| **Both search checks** | **12** | **−1.75** | **−2.25** | **+0.50** | **+0.58** |
| Prior duration alone | 20 | −1.60 | −1.95 | +0.35 | −0.10 |
| Third click alone | 17 | −2.82 | −1.65 | −1.18 | −1.12 |

The subset alone accounts for much of the change. With both checks,
B averaged 27.83 versus 28.91 marked seconds. The forecast needed at
least one extra stroke lost, both before and after subtracting the
previous minute-to-minute change. It also needed to improve on repetition
more after shared trains. Mean absolute error fell from 2.92 to 2.75
strokes there, against 3.42 to 2.92 at breaks. Counts fell, tied or rose
in 7, 2 and 3 shared cases against 9, 0 and 3 controls. In train 23 B
lost seven strokes while the comparison gained one. In train 37 B
gained two while the comparison lost five.

The 12 cases occupied 12 time blocks. Dropping one at a time gave
−0.09 to +1.27 strokes. With tag a as A the difference was −1.00
(four cases), with b as A +1.25 (eight). For the ten with A's first
mark earlier it was +0.60. Only matching the third click gave a result
in the proposed direction that cleared the planned margins. Matching
both checks and also elapsed minutes and search activity up to issue
left six cases (+0.33), below the 12 required. Moving annotation
intervals by −1 or +1 second gave −0.76 or 0.00 on 17 cases each.
Restricting them to the original code `soc` gave the primary result.

## Could another control choice reverse the result?

[Two checks planned after the score](../../experiments/search-before-strokes/challenge.md)
show why this comparison cannot isolate listening.

**Choice matters.** Five of the 12 trains had just one eligible break.
Trains 21 and 25 used the same comparison minute. Across all 5,184
ways of choosing eligible reference and target row pairs, the difference
ranged from −4.08 to +1.92 strokes. In hindsight 1,877 choices passed
all four criteria, including a negative difference after dropping any
one block. Requiring distinct control targets gave 1,631 of 4,320,
range −3.75 to +1.42. These counts describe possible choices. They
supply no probabilities.

**Search and movement could not both be matched closely.** On the same
12 trains the median absolute difference in prior marked seconds fell
from 7.83 to 2.04. But B's median depth mismatch rose from 110 to 295 m
and its mismatch in vertical travel from 28 to 56 m. Across all 26,
[#2885's closer screen](https://github.com/alexalexalex333000-ctrl/whales2human/blob/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/challenge.md)
kept 105 of 1,743 candidate comparisons for 12 trains. It required
equal elapsed minutes, depth within 100 m and vertical travel within
20 m. **All 105** differed on the third click. None of the 48 candidate
comparisons passing both search checks passed the closer screen.
These counts allow reuse. Moving the intervals by −1 or +1 second
left joint support for one or two trains.

**A later reference still favors a drop.** Up to the minute immediately
before issue, the count had already fallen by 1.33 after shared trains
and 4.67 at the chosen breaks. From that minute to the target it changed
by −0.42 and +2.42. The latter contrast favors the shared trains across
all assignments (−3.33 to −0.75). Much of that difference comes from
a rebound at controls. The later reference can already include the
shared train and a response to it.

## What would settle it?

The tags identify different wearers. The [annotation comparison](../../experiments/click-imprint/intervals.md)
can share processing with the click lists. A third whale, echoes,
missed detections, sonar and shared dive phase remain plausible.
[No sequence](shared-effort.md#which-animal-and-when) kept A first
through all twelve marks under the earlier clock stress test. We lack
verified direct arrivals and continuous confirmation of attachment.
There is one previously studied deployment, with no independent group
left on omission.

On new pairs, identify A from independent bearings and timestamp direct
arrivals and individual strokes. Compare breaks with similar depth,
travel and B's own verified search state, with and without A's clicks.
A decline already underway before arrival would count against a response.
