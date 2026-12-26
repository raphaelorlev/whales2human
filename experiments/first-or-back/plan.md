# When does earlier history change a forecast?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Parent #3222](https://github.com/weals-theater/whales2human/blob/f9abf53c4de086cfb1e05621ef5d22a08f752cfe/theories/current/cycle-gap.md)
found that delaying FORK's predicted start helped by 286.9 ms at
four first appearances and hurt by 152.5 ms at six repeats on the
same two Dominica dates. If history older than seven seconds carries
the signal, reserving the delay for first appearances must beat both
no delay and delaying every number absent in the last seven seconds.
Repeats may simply include a different recent roster. We will hold
the forecast opportunities fixed and shorten only the accessible
history of X.

## What is known

The FORK outcomes, the ten labels in the parent, both strict
entries, the wider date scores and the singleton in [#3200](https://github.com/DenisSergeevitch/whales2human/pull/3200)
are known. [#3047](../../theories/current/third-entry.md)
already compared first, back and repeats on a recent exchange ending
in B. [#3048](../../theories/current/third-phase.md) found no
local phase matches for six strict entries. This audit tests
incremental timing error on a fixed denominator. [#2595](../../theories/current/one-name.md)
warns of label reuse across bouts. [#3216](https://github.com/DenisSergeevitch/whales2human/pull/3216)
asks which pair order follows a final click. We allow interveners
and do not require two returns. See [shared rhythm](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
No independent trio located through [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Locked frame

Rebuild [#3222](https://github.com/weals-theater/whales2human/blob/c8e7038f78825fe24dffca6f4a5343289be01ba9/experiments/cycle-gap/plan.md).
Use its [pinned inputs](https://github.com/weals-theater/whales2human/blob/f9abf53c4de086cfb1e05621ef5d22a08f752cfe/experiments/cycle-gap/README.md#replay).
S19A all 14 dates, S01 catalogue for modal tag dates by codaNUM2018
(ignore terminal .0, normalize / to -), S01 dialogues for a second
view, S06 via T-1632 for attachment on/off only. All dates spent.
FORK 5151 = sw078a, sw085a, sw090b. Show FORK, all other tags,
all tags, and all except 2 March 2015. Same-date views stay together.
No claim of identity across blocks or hearing. No held-out data.

Within tag × REC × Bout (S01 uses REC only, first six characters
for tag), sort by TsTo seconds then line. For outside number X
(Whale other than B = 1) at t require unique onset on tag, on <=
t−7, t+4 < off, and in (t−7,t) exactly one or two distinct numbers
other than X, including B. Last onset of each such number must
be unique in the block. Allow singletons. Keep first qualifying X
per latest B onset even if only two numbers qualify. Only now
restrict to three numbers, i.e. one further recent number C other
than B and X. No replacement after screening.

Take the last five or fewer completed consecutive B-to-B start
intervals in the block, using starts from on through strictly before t.
Keep those longer than age = t minus latest B start. Forecast p =
their median minus age, capped at 4, using midpoint for even median,
or p = 2 with none. Y = min(4, time to first B onset after t in
this block), 4 for no such mark. Count returned by four inclusive
and uniquely next by four separately. Gain g = |Y−p| minus
|Y−min(4,p+0.5)| seconds. This is a score for annotations only.

## Hypothesis and failure

Group each retained decision by prior X in the same block:

* F, no earlier X since the first row of the block.
* Bk, earlier X, latest at or before t−7.
* R, X in the open preceding seven seconds.

Compare F to Bk. Both require B and C but no X in the short
history. Report R separately and reconstruct the pooled F vs Bk+R
lead. For F and Bk decisions compare delaying F only to (i) never
delay and (ii) delay both. Advantages in each block are sum(g on F)
divided by N and minus sum(g on Bk) divided by N, N = count(F+Bk).
Also report F minus Bk mean gain. **Primary** S19A non-FORK tags,
blocks with both F and Bk only, equal blocks per date then equal dates.
Descriptive pooled scores retain even single-arm blocks. Show dates,
leave-one-date-out scores and support with the same X or same C
in a mixed block. Count F and Bk with identical sequence of recent
numbers within block (ordered by time then line, ignore times).

Require both advantages >= 0.05 s (half the parent target per arm),
at least three mixed dates with both advantages positive, positive
after any one date omission and on S01, and both positive with
lower bounds and after dropping flags. A nonpositive advantage
on supported comparisons defeats that scoring rule. With fewer
than three dates, leave generalization open regardless. Report
the sharp design ceiling on each advantage using maximum possible
gain or loss min(0.5,4−p) for each fixed p. Truncation bounds:
if no return and last block onset L < t+4, let Y range from L−t
through 4. Use the smaller endpoint gain on F and the negative
larger on Bk for lower advantages. Recalculate after requiring
surviving history and separately after excluding S19A missing
Focal in the seven seconds or X, or any X click within 1 ms of a
click of the preceding B or first B by four. Clicks = start and
successive positive ICIs until first missing/nonpositive or nClicks.

## Falsification and attribution

1. Leave anchors, p and Y fixed. Among F+Bk predict delay if
no X in (t−h,t), h >= 7, truncated at the block start. Enumerate
7 and the state immediately after each distinct Bk lag, adding
equal lags together. Show the range of both advantages and how
often a strict improvement over both is even possible, pooled by
decision and on the fixed mixed blocks. No clock refit. This is
a sensitivity curve, not a search for an animal's memory span.
2. Within mixed blocks keep F count and shift its indicator
cyclically over F+Bk decisions in chronological order. Enumerate
the Cartesian product of shifts, including zero. Report distinct
score pairs and the number at least as good on both advantages.
Selection and timing need not be exchangeable. No p-value.
3. Match retained S19A and S01 trials by unique (tag, slot, exact
TsTo). Count class changes, also among identical ordered (time,
slot) histories in the preceding seven seconds. Show what changes
when only the label is replaced on paired decisions. Separately
read X's past on S19A across Bout within tag × REC holding all
else fixed. This is a deliberate stress test of invalid pooling.
4. Using [#3074](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
by @lemonleks, S19A rows in either line column, count X, latest C,
and both with links to the same second tag by class. Drop decisions
with any link for X, latest B or latest C as a sensitivity. Do
not interpret links as independent source verification.

## What could this study detect?

No untouched encounter or evidence of continuous exposure. This
audit can locate precisely where a history-dependent rule differs
from a recent-roster rule, including a ceiling of zero when there
is no decision distinguishing them. It cannot exclude a biological
response. Preserve sparse comparisons, uncertain attribution, later
decisions and negative scores. Recompute independently from the
tables. From the root run
`python3 -IB experiments/first-or-back/score.py "$D"`.
