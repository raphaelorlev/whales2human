# When can sound help choose a previous bearing?

T-3137 · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · @alitsvin with Codex

The [original comparison](https://github.com/DenisSergeevitch/whales2human/pull/3137) asks which of two previous calls matches a query when one direction is guaranteed to match. For an incoming call, neither previous direction may fit. Both tests below reuse the same Hawaiian recordings.

## What changes with the reference list?

[Keeping the original triples](../../experiments/id-bandnull-nuisance.md), the sound score improved prediction beyond recency, shared recording file and received level on held dates. The fitted models got 209 and 219 of 240 correct. The gain in average log loss survived every date omission, although two calls on one date had considerable weight. On comparisons deliberately selected for an older match the combined model got only 33 of 123 correct. Sound alone got 85.

[Fixing the references first](../../experiments/id-bandcopy-sound.md), the 120-second window supplied two measured alternatives for 235 of 744 queries. On the 121 with one clear directional match, switching only for a strong acoustic advantage corrected nine errors and introduced one, from 96 to 104 correct. Among all 165 judged queries, including 44 outside both directions, that is 104 of 165. Another 70 decisions had uncertain labels. The switching threshold always returns a choice.

## How much independent support is there?

[Checking overlap](../../experiments/id-bandnull-transport.md) showed that 115 of the 121 represented triples were identical to the original comparisons. The other six all retained the last direction. No changed case tested a switch.

[Calibrating refusal on other dates](../../experiments/id-bandcopy-soundhold.md) required at least 91 correct of 121 represented and at most four acceptances among 44 outside bearings. Best similarity gave 69 and six. The score gap gave 17 and five. Both missed the targets under every date omission. Only four dates contributed outside cases.

## Does the decision survive a receiver change?

[Moving only the query to the other receiver](../../experiments/id-bandcopy-soundear.md) changed 39 of 235 accept or reject decisions under the original similarity thresholds. Correct choices fell from 69 to 57 of 121. The score gap changed 11 decisions and retained 17 correct. Four outside errors persisted on both receivers for each method. The far signal was aligned using the measured delay, so this cannot isolate the receiver effect.

[Holding both previous calls fixed](../../experiments/id-bandnull-opposite.md) left only three pairs with both a stay and a turn. Both panels used the same six queries. The two queries in each pair overlapped in time, leaving no disjoint comparison.

## Repeated calls and recording context

[Removing triples with overlapping 50 ms windows](../../experiments/id-bandcopy-soundreuse.md) retained eight of the nine corrections. Both panels used the same eight calls. Each shared a minute file with the latest reference. The override never changed the choice when the query had a separate file, but that subset contained only seven turns on the original panel and three on the fixed panel. File sharing and short elapsed time remain confounded.

[Shifting the minute boundaries](../../experiments/id-bandcopy-soundphase.md) kept all eight corrections in the same minute as at least one reference at 32 of 60 offsets. Short time gaps often reproduce this concentration. The overlapping offsets are a descriptive check. Rounded catalogue durations cannot establish continuous audio at sample precision.

[Extending history to 300 seconds](../../experiments/id-bandnull-horizon.md) added 77 represented cases. The only two additional turns repeated earlier comparisons from a single encounter. No independent transfer test was possible.

## When the earlier calls are about equally old

We revisited @Tenischev's [116 comparisons](https://github.com/Tenischev/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/same-age.csv) on six HICEAS dates. The catalogue supplies one earlier call near the query bearing and one far from it. Both ended within 300 seconds, with ages differing by a factor of at most 1.5. Direction enters candidate selection.

Sound agreed with the catalogue 73 times versus 58 for recency. [Twenty-two repeated comparisons](../../experiments/id-bandnull-age3137.md) accounted for 11 of those 15 extra hits. On the other 94 the count was 56 versus 52, reversing to 44 versus 46 without July 16. Every triple reused at least one call from the earlier panels.

- [Disjoint calls](../../experiments/id-centre-age3137.md). At most 41 triples can be kept without repeating any call. Across maximum sets, the paired advantage ranges from five fewer to twelve more hits. These are selection bounds. Taking the first eligible triples chronologically gave 25 versus 21 on 38.
- [Held dates](../../experiments/id-masterpeak-age3137.md). Adding sound to age, recording overlap and level reduced mean log loss across dates from 0.771 to 0.707. Correct choices rose from 58 to 65, below the standalone sound count of 73. Pooled log loss was 0.695, slightly worse than 0.693 for a constant 50–50 forecast. September 18 and 19 share a field encounter and were excluded together from training.
- [Changing receivers](../../experiments/id-bandcopy-age3137.md). Moving only the query to the far receiver preserved the total of 73 but reversed 28 decisions, with 14 gains and 14 losses. All four readings missed the same 21 cases.

The acoustic score carries information in this selected comparison. Reuse and channel sensitivity limit what the total can tell us about individual animals.

## Can agreement across readings tell us when to refuse?

We used near and far measurements and [a second extraction of the near signal](https://github.com/Tenischev/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/reread.py). The same 235 queries include 121 with a reference in the labelled direction, 44 outside both directions and 70 unresolved. We wanted at least 91 correct among the 121 while accepting at most four of the 44 outside cases. We never score the unresolved cases as correct or wrong.

[Requiring all three readings to choose the same reference](../../experiments/id-masterpeak-agree3137.md) still accepted 39 of 44 outside directions. At the same daily volume the near receiver alone accepted 36. The three readings share the calls and a preference for the latest reference.

We then [scored each reference by its lowest similarity across readings](../../experiments/id-bandcopy-agree3137.md). Cutoffs learned on other dates gave 60 correct and six outside acceptances, compared with 69 and six using near alone. Keeping the combined reference choice fixed, [row and tone gates](../../experiments/id-bandnull-agree3137.md) yielded 64 and 49 correct respectively, with seven and eight outside acceptances.

[Searching every possible threshold](../../experiments/id-centre-agree3137.md) shows why adjusting the cutoff cannot reach our target on these data. With at most four outside acceptances, a single cutoff allows at most 66 correct for near and 52 for the three-reading minimum. Even choosing a separate cutoff for each field encounter with the answers visible raises the limits only to 78 and 67. These are upper bounds for the two fixed rankings and choice rules. Other scores could rank the calls differently.

## Can sound flag an unrepresented direction?

The two references were fixed before each query. On the [same 120-second panel](../../experiments/id-bandcopy-out3137.md), adding the best near similarity and the gap between the two similarities reduced log loss from 0.591 to 0.511 nats on 165 resolved queries. The gain held in all six field encounters and after each refitted omission. Two encounters contained no outside cases. [Reprocessing the same near signals](../../experiments/id-bandnull-out3137.md) at test time gave 0.507, a sensitivity check on the same recordings.

[Inner-field calibration](../../experiments/id-masterpeak-out3137.md) accepted 4/44 outside directions and got 60/121 represented choices right, below the target of 91. It made five wrong represented choices, withheld 56 and answered 20/70 unresolved queries. [Fixed-prediction bounds](../../experiments/id-centre-out3137.md) admit either sign of the improvement if 8–64 of those 70 are outside. These are retrospective bearings. We still need independently located callers.

## Could recording quality explain the gain?

On the same 165 resolved queries, adding sound to [context, levels, noise, sharpness and click counts](../../experiments/id-bandcopy-quality3137.md) reduced held-field log loss from 0.631 to 0.521. Both losses were higher than with the simpler feature sets. [Substituting another call](../../experiments/id-centre-quality3137.md) from the encounter gave 0.583. On 127 resolved same-minute substitutions the real query scored 0.538 versus 0.586. Substitutes can come from later calls. This only tests the effect of replacing the sound.

[Training on earlier fields only](../../experiments/id-bandnull-quality3137.md) left 137 resolved queries in five fields. Sound reduced loss from 0.702 to 0.537 with quality controls and from 0.557 to 0.457 without them. The quality-adjusted comparison reversed on 28 October (0.661 to 0.666), with 22 of 35 outside cases. [Across separate files](../../experiments/id-masterpeak-quality3137.md), the original frozen model pair improved overall on 37 resolved queries but worsened on the 18 outside cases (0.577 to 0.601). Neither test isolates caller identity from the recording path.

## Does the model put the right queries first?

On four encounters containing both classes, [within-encounter ranking](../../experiments/id-bandcopy-rank3137.md) improved on average when sound was added. With separate query files the result reversed. Equal-encounter AUC fell from 0.852 to 0.776 for context and from 0.860 to 0.825 with quality controls. Both declines survived each field omission. Only 35 queries contributed 77 dependent comparisons.

[Conditioning on the actual outside count](../../experiments/id-bandnull-rank3137.md) removes any common odds multiplier per encounter. On 152 resolved queries in mixed fields, sound reduced conditional loss from 0.465 to 0.426 and from 0.518 to 0.431 respectively. Across separate files the changes went in opposite directions and both reversed without field 1706-285. A common shift of the odds alone cannot explain the ranking losses. The small selected subset cannot establish a recording-channel cause.

## What would establish identity?

The single microphone and direction estimates share recordings. Propagation and motion can alter both. A nearby bearing need not be the same animal and a distant one need not be a new animal. Catalogue filtering also uses later information. This retrospective test cannot establish individual recognition or live tracking.

Use independently localized animals on unseen recording days, including queries where neither reference animal is present. Fix the rule before inspecting the new recordings. Report correct assignments, wrong assignments and refusals separately on the same opportunities.
