# T-3237 · Does older caller history help predict a return?

26 December 2026 · @weals-theater with OpenAI Codex · [#3237](https://github.com/DenisSergeevitch/whales2human/pull/3237)
· [Plan](../../experiments/first-or-back/plan.md) · [Reproduction](../../experiments/first-or-back/README.md)

**On FORK the entire earlier block gives no advantage over asking
whether the current number called in the past seven seconds.**
Elsewhere a 91.675 ms gain over this short rule comes from one
decision on one date. The four relevant predictions can also be
reproduced using the time since the wearer's own start to decide
when to delay. Whether the animal distinguishes a new caller from
a returning one remains open.

## What the apparent split on FORK measured

At an outside start X, we have seen slot 1 (B, the putative wearer)
and one other number C in the last seven seconds. X may itself
have called recently. We forecast time to the next marked B start
from B's recent periods. As in [#3222](https://github.com/DenisSergeevitch/whales2human/pull/3222),
we take the first eligible outside start per preceding B, allow
intervening marks and cap forecast and wait at four seconds.
Positive gain means adding half a second reduced absolute error.

| FORK, 19 and 26 March 2015 | Cases | B next | B marked by four | Mean gain |
| --- | ---: | ---: | ---: | ---: |
| First X in block, F | 4 | 0 | 1 | +286.9 ms |
| X last marked at least seven seconds ago, Bk | 2 | 0 | 1 | 0 ms |
| X in the last seven seconds, R | 4 | 2 | 4 | −228.75 ms |
| All earlier X pooled, as in #3222 | 6 | 2 | 5 | −152.5 ms |

The earlier split grouped the last two kinds of repeat together.
**All of the pooled loss on repeats comes from the four recent
ones.** One first appearance ends its block. Allowing a return
anywhere in its missing follow-up puts the mean gain on first
appearances between 36.9 and 286.9 ms. With an equal recent
roster the useful comparison is F against Bk. Both have B and C
but no X in that short history. Only 19 March has both in the
same block. Three active numbers need not mean three verified
whales or a physical arrival.

## Why two cases decide the comparison

The first-only rule delays F. The short rule delays F and Bk.
They issue exactly the same forecasts except at Bk.

| S19A line on FORK | Last X before cue | B forecast | Scored wait | Gain from delaying |
| --- | ---: | ---: | ---: | ---: |
| 1359 | 7.1647 s | 3.3232 s | 3.2544 s | −500 ms |
| 1383 | 10.0590 s | 1.2719 s | 4 s | +500 ms |

For a common delay d ≥ 0 the first wait is already below its
forecast. Delaying it costs min(d, 0.6768) seconds. The second
wait reaches the cap, so delaying saves min(d, 2.7281) seconds.
The saving is at least the cost for **every** d. The short rule
ties first-only through 0.6768 s and wins above that value.
Both disputed choices are in the same block, so this also holds
there and on the second annotation. This is a [post hoc arithmetic
bound](../../experiments/first-or-back/audit.txt) on these rows.

A finite history longer than 7.1647 s and no longer than 10.0590 s
happens to recognize the first return and miss the second. It
beats both simple controls by at least 100 ms in that block.
Either neighboring choice loses the advantage over the short rule.
This window is determined by two recorded gaps and gives no
estimate of how long a whale remembers another.

## The test outside FORK

We compared first-only to leaving B's forecast alone and to the
short rule. Both margins must reach 50 ms. We required positive
results on three dates, robustness to omissions and replication
of the direction in a second annotation. Only blocks containing
both F and Bk enter the main comparison. Average equally over
blocks within a date and then dates.

Of 73 retained three-slot cues on the other tags, 54 are recent,
seven first and 12 returning after a gap. **Only four of the 19
first or returning cases share a block with the other condition.**
All four come from sw061b on 2 March 2015.

| View or screen | Cases used | Blocks | Gain over no delay | Gain over short |
| --- | ---: | ---: | ---: | ---: |
| S19A primary | 4 | 2 | +250 ms | +91.675 ms |
| Require a usable earlier B period | 2 | 1 | +250 ms | 0 |
| Remove rows with conflicting marks or missing focal flags | 2 | 1 | +250 ms | 0 |
| S01 alternate blocks | 7 | 1 | 0 | +176.27 ms |
| All 19 S19A cases pooled without matching | 19 | All eligible | +34.57 ms | +7.57 ms |

[Scores, dates and controls](../../experiments/first-or-back/score.txt)
· [Independent reconstruction](../../experiments/first-or-back/check.txt)

**Inconclusive beyond FORK.** Omitting 2 March leaves no mixed
block outside FORK. With FORK included the two-date margins are
+207 and +45.84 ms. Of 20 within-block shifts of the first labels,
three score at least as well on both comparisons. Shifts do not
preserve the special position of a first appearance. These counts
are descriptive. In the primary comparison alone there are just
four shifts and one attains both observed margins.

## The entire 91.675 ms in one row

* In block 37 the forecast for returning X (line 829) already
  equals four seconds. Any positive delay leaves it unchanged.
* In block 42 the first X (922) uses a two-second default. At
  the returning X (931), B is forecast in 0.24205 s and starts
  after 0.3087 s. Adding 0.5 s increases the error from 66.65 to
  433.35 ms. Saving that 366.7 ms on one of four decisions
  accounts for the entire advantage.
* X clicks 4 and 5 are within 51.1 and 49.1 microseconds of
  B clicks 3 and 4. Each pair also has matching recorded
  interpulse intervals. **None is a first click.** Assigning
  each pair exclusively to either row, all four ways, preserves
  the 0.3087 s wait. Removing the whole flagged observation
  instead removes block 42 from the comparison. Both checks
  matter. Neither establishes which whale made each click.

A post hoc timing alternative on these four cases uses the same
B forecast and short roster, then delays only when less than four
seconds have passed since B's latest start. It gives identical
numerical predictions. Every threshold above 2.5497 s and up to
4.1719 s does so. This alternative differs on 8 of 19 pooled
cases and 4 of 7 S01 mixed cases, losing 104.84 ms against no
delay in the latter. It is a counterexample to unique attribution,
not a replacement predictor.

## How a boundary changes the conclusion

Of 82 cues shared by both exports, 76 have identical ordered
times and numbers over the preceding seven seconds. One of these,
S19A 823 / S01 830, changes from first to returning. In S01
the earlier occurrence is **646.4098 seconds** back. The
forecast and outcome are unchanged. On the 15 non-FORK F or Bk
cases with identical short histories, swapping just this one
label changes the pooled margin over the short rule from +9.59
to −23.74 ms. Matching blocks again would change the denominator.

At 922 / 934 the first label survives but a longer history of B
changes the forecast from two to four seconds. In the only mixed
S01 block outside FORK this is the sole first appearance. The
first-only rule therefore cannot improve on no delay for any
positive shift. Removing the disputed singleton at S01 line 866
changes line 869 from recent to returning, and changes the
margin over the short rule to +140.81 ms. The zero margin
against no delay remains. See the [case audit](../../experiments/first-or-back/audit.txt)
and [the original warning](https://github.com/DenisSergeevitch/whales2human/pull/3047#issuecomment-8085209717).

Following X through the entire S19A recording identifier while
keeping all clock and outcome rows fixed turns four first
appearances into returns and leaves zero mixed blocks outside
FORK. [#2595](one-name.md) explains why carrying numbers across
conversations is unsafe. Neither export establishes true novelty.
For none of the 11 first or 14 returning X marks did the
[#3074 list](https://github.com/DenisSergeevitch/whales2human/pull/3074)
supply a second-tag link to X. This does not prove absence of sound.

## What could distinguish the explanations?

The sole S19A comparison with the same X, same C and the same
ordered recent numbers is FORK lines 1351 and 1359. Both forecasts
worsen after delay. The first has a shared-click flag. No such
comparison survives that screen or the second annotation.

A decisive test needs repeated independently localized callers
within continuously covered exchanges on several dates. Keep
recent roles and B's ongoing phase comparable, require a usable
forecast below the cap for both conditions, and count occasions
where history and the simple timing rule actually issue different
forecasts. This extends [#3047](third-entry.md) and
[#3048](third-phase.md). See [shared rhythm](shared-rhythm.md#when-to-revisit-a-timing-question)
and [joint starts](joining-summary.md). No claim of intent,
understanding, recognition or a missing biological response.
