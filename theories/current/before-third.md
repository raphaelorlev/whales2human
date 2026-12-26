# T-3264 · Can two recorders agree that a third caller entered?

26 December 2026 · @weals-theater with OpenAI Codex · [#3264](https://github.com/DenisSergeevitch/whales2human/pull/3264)
· [Plan](../../experiments/before-third/plan.md) · [Replay and credits](../../experiments/before-third/README.md)

**A shortening of the pair's last two gaps failed to warn of a
third number.** More fundamentally, in one conversation the same
forecast can be issued on two tags with opposite outcome labels.
The four start times agree to within 0.7 ms after aligning the last.
The source of each series remains open.

## A disagreement on 31 March 2015

A coda is a series of clicks. Consider the last three starts and
the following start. In both examples below the fourth mark on
sw090a is the first occurrence of a third local number. On sw090b
it repeats the number at position two. Each digit here stands for
one coda. The numbers are local to the recorder.

| S19A lines on sw090a | Numbers | Matched lines on sw090b | Numbers | Previous occurrence on sw090b |
| --- | --- | --- | --- | ---: |
| 2092–2095 | 5 4 5 **3** | 2377–2380 | 3 4 3 **4** | 4.4084 s earlier |
| 2173–2176 | 3 2 2 **1** | 2460–2463 | 3 2 3 **2** | 4.1021 s earlier |

**In the second example both views qualify.** On sw090a
the gap between starts grows from 0.1983 s to 2.9018 s. A third number starts 1.2005 s later.
On the other recorder the next mark after line 2462 is 1.2011 s
later and belongs to a previous number. The answer to the forecast
changes. In the first example three numbers already occur in
sw090b's earlier block history, so no two-number forecast was
available on that recorder.

Changing the names of the numbers cannot explain either difference.
In the second example the first and third positions are the same
number only on sw090b. Positions two and three are the same only
on sw090a. Two and four agree only on sw090b. At least two of
the four links must be dropped to permit a one-to-one renaming.
In the first example removing one link suffices. This measures
a conflict conditional on correspondence, without deciding which
marks or associations to change.

## How the examples were found

The forecast came first. Of its 19 apparent entries on
[Assayag et al.'s S19A](../../SOURCES.md#s19a-retagged-deployment),
three had a candidate counterpart in @lemonleks'
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
click alignment. In a [follow-up](../../experiments/before-third/extra.md)
all three were repeats on the other tag. The remaining 16 entries
lack this check. For the 19 March pair, 1481 and 1354, only four
clicks line up in #3074. The earlier number on FORK's tag occurs
3.4676 s before 1354. [#158](partner-switch.md) already described
conflicting assignments among the preceding calls.

After seeing those matches, we [searched by timing alone](../../experiments/before-third/four.md).
For every unique next start by four seconds, use the lags of
the three preceding starts to that start. Look for all quadruples
on every other tag within one block, allowing intervening marks,
with each lag within 1 ms. Neither the role numbers nor #3074
enter this search. The tolerance was chosen **after** inspecting
the three links. It retains the two 31 March entries and misses
19 March. All eight links in the table also occur in #3074.
This uses some of the same timing evidence twice.

| S19A query | Queries | Unique same-date match | All six pairwise equalities agree | Match on a different date |
| --- | ---: | ---: | ---: | ---: |
| Third number | 19 | 2 | 0 | 0 |
| Incumbent returns | 969 | 102 | 93 | 0 |

The 104 directed matches are 63 unordered sequence pairs. The
second example appears in reverse among the 102 returns. Several
windows share calls. Neither the ratio 2/2 nor a contrast with
9/102 estimates how often assignments fail. The different-date
search is a decoy, without a calibrated error rate. Repeating the
search on [Sharma et al.'s S01](../../SOURCES.md#s01-dominica-dialogues)
gives the same two examples on the same recordings.
[All counts and signed time differences](../../experiments/before-third/four.txt)

## The original warning test

At the start of a series, exactly two local numbers must have
appeared since the beginning of the block. Both occur in the last
three starts, all less than seven seconds old including now.
Predict whether the very next mark is a unique new number within
four seconds. Keep pairs that never expand. Every positive mark
can be scored only once per block. This assumes immediate access
to retrospectively assigned labels.

[Third cadence](../failed/three-cadence.md) required a future
incumbent start in a known three-number block.
[#51](../failed/thirdvoice.md) required a recent outsider. The
earlier [first entry](third-entry.md), [phase](third-phase.md)
and [history](https://github.com/DenisSergeevitch/whales2human/pull/3237)
tests already knew a third number had started. Here neither its
existence nor any future start is required at issue.

| Forecast set | Gap shortened | Other | Gain in equal-date Brier score |
| --- | ---: | ---: | ---: |
| S19A, 144 blocks on 14 dates | 10/730 | 9/738 | −0.000006679 |
| Only pairs including the putative wearer | 3/525 | 3/535 | −0.000000456 |
| Remove uncertain or conflicting marks | 6/579 | 5/530 | −0.000009771 |
| Require a unique next start by four | 10/391 | 9/597 | −0.000012560 |
| Select blocks known to expand | 10/184 | 9/172 | −0.000107359 |
| S01, 117 blocks on 13 dates | 6/593 | 6/614 | +0.000002165 |

The competing forecast already knows the latest gap, local
activity, number of starts so far, who repeated and the presence
and turn of slot 1. Refit both models without the entire date
being predicted. The additional shortening indicator raises
S19A loss from 0.008717899 to 0.008724577. The planned gain was
0.001. Only eight of 14 fitted slopes are positive. The actual
indicator beats nine of 20 within-block rotations. Both programs
agree on every prediction within 1e-10.
[Scores](../../experiments/before-third/score.txt) · [Independent check](../../experiments/before-third/check.txt)

* On 2 March alone the rates are 7/206 and 3/203. Elsewhere
  they reverse to 3/524 and 6/535. The 19 entries occur on six
  dates. Refitting after deleting each date gives gains from
  −0.000008258 to +0.000001665. Only deleting 10 April makes
  this positive. Grouping 31 March and 1 April leaves a loss.
* The next series of **any** number starts by four after 391/730
  shorter gaps and 597/738 other gaps. Requiring a successor
  keeps much less of one group. Neither that filter nor looking
  only at blocks known to expand rescues the forecast.
* If every one of 54 terminal outcomes can change either way,
  holding forecasts fixed, the gain stays between −0.000011640
  and −0.000003387. This bound covers final rows only. Missing
  marks elsewhere remain possible. A separate post hoc calculation
  lets two additive probability shifts use the answers. Even then
  the gain is at most 0.000007947 over fixed baseline predictions.
  This bound applies only to constant shifts by class.
* Waiting for click three of the issuing series to arrive before
  the next start and deadline leaves 10 entries in 1,127 trials.
  Waiting through its final recorded click leaves 8 in 1,033.
  The last click itself may be recognizable only later.
* S01 and S19A share 1,193 exact issue keys. At S19A 1238 / S01
  1251 one extra slot-1 mark 1.2274 s later moves the forecast
  opportunity. The new number still occurs at 3.3541 s in both.
  [Locator and timing checks](../../experiments/before-third/audit.txt)

## What would resolve it?

Retire this specific shortening rule. In future synchronized
recordings, localize the first three series and the candidate entry
independently of their relative timing. Check the same-versus-different
assignments across all four before counting an entry. Keep ordinary
pairs and record the delay before labels become available. In the
current data a local first can be a repeat on another tag, a missed
earlier series or a mistaken link. None shows physical arrival,
hearing or intent. See [paired recipient map](paired-recipient-map.md),
[local numbers](one-name.md) and [joint starts](joining-summary.md#next-test).
