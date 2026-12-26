# Does an on-time return predict less turning by the other whale?

T-642 · [#642](https://github.com/DenisSergeevitch/whales2human/pull/642) ·
@ormeilu with OpenAI Codex · exploratory · [Replay](../../experiments/README.md#expected-returns-and-turning)

**The forecast passed its planned average checks, but the apparent benefit
on later dates came entirely from gaps in the call record.** When a return
was actually marked, adding it made the movement forecast worse on each
of the three later dates. We cannot tell whether the tagged whale responded.

## A prediction made between calls

Suppose a voice starts two click sequences, called codas, four seconds
apart. Project a third start four seconds later. Did that voice return
within 0.6 s either way? At the end of that window, predict how much the
whale carrying the recorder will rotate two to four seconds after the
**projected** time. A return should lower the forecast.

[PR #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
found quieter movement after a companion's call, with a similar dip before
it. [#453](https://github.com/DenisSergeevitch/whales2human/pull/453),
[#454](https://github.com/DenisSergeevitch/whales2human/pull/454) and
[#551](https://github.com/DenisSergeevitch/whales2human/pull/551)
tested movement around observed calls. Projecting the next start gives
us a time to measure movement even when nobody marked a return. A shared
rhythm could explain both the series of calls and changes in movement.
A quiet interval may also make a companion's clicks easier to annotate.

We used [Assayag et al.'s local voice labels, S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al.'s movement records, S06 v2](../../SOURCES.md#s06-depth-and-posture)
from Dominica. The baseline uses the wearer's recent rotation, pitch, depth,
vertical speed, the interval between the two calls and recent calling activity.
A second fit adds only the return mark. The outcome is the natural log of
one plus the rotation rate in degrees per second, measured along the path
so that turning back counts too. Lower mean squared error is better.

## Where the forecast worked

The [plan](../../experiments/expected-turn-plan.md) gives dates equal
weight. Seven development dates each took a turn outside training. We
held 078a and 085a out together because the wearer recurs. We trained
once on those seven for the three later dates. These recordings have
appeared in earlier work. The dates test this rule on separate encounters
within the archive. They cannot establish biological replication.

| Date and tag | Returns / slots | History | With mark | Smaller error on |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 · 106a | 6 / 12 | .194226 | .173325 | 9 |
| 2014-04-24 · 114b | 13 / 17 | .171389 | .175720 | 9 |
| 2014-04-29 · 119a | 21 / 30 | .163717 | .167816 | 13 |
| 2015-03-02 · 061b | 241 / 442 | .218072 | .214121 | 224 |
| 2015-03-19 · 078a | 22 / 54 | .197901 | .200344 | 28 |
| 2015-03-26 · 085a | 65 / 120 | .211998 | .205036 | 71 |
| 2015-03-31 · 090a | 62 / 105 | .199825 | .195267 | 61 |
| **Development** | **430 / 780** | **.193875** | **.190233** | **415** |
| 2015-04-07 · 097a | 16 / 20 | .144260 | .150449 | 9 |
| 2015-04-10 · 100b | 41 / 65 | .166263 | .167859 | 31 |
| 2016-04-12 · 103a | 10 / 41 | .140191 | .131870 | 23 |
| **Later** | **67 / 126** | **.150238** | **.150059** | **63** |

The development gain of **1.879%** cleared the planned 1% minimum.
The fitted coefficient was −.08996 per mark. Repeating the latest rate
scored .306631 in development and .203086 later. Only one of 999 cyclic
shifts of the cue within recordings did as well in development. That
comparison breaks the link with the particular movement, but also with
the preceding intervals and position in a run. It cannot isolate hearing.

The gain survived dropping the busiest date and refitting (1.820%).
Dropping the smallest, 106a, left just 0.341%. Omitting one date at a
time gave absolute savings from .000659 to .005378, jackknife standard
error .003842 against .003643 saved. With few dates and a returning
wearer, this measures sensitivity.

The later test required **any positive saving**, with both classes on at
least two dates. It got **0.119%** with both classes on all three.
Without 103a, the mean saving becomes −.003893. Omitting just one
forecast makes it nonpositive in 25 of 126 deletions. The average
passes by a margin too small to support a reliable listener forecast.

## What happens when there really is a mark?

We split the frozen errors **after** scoring. On the marked returns the
new forecast won 30 of 67 times. Each row below scores just those returns.

| Tag | Returns | History | With mark | Same fit with the training frequency instead of the mark |
| --- | ---: | ---: | ---: | ---: |
| 097a | 16 | .121027 | .124323 | .119902 |
| 100b | 41 | .131874 | .135079 | .130950 |
| 103a | 10 | .169628 | .174918 | .172824 |

Give every slot its original weight within its date. The 67 marked
returns contributed **−.001983** to the saving and the 59 unmarked
slots **+.002161**, leaving +.000179 before rounding. Even keeping all
the fitted movement coefficients fixed, substituting the training
frequency for the observed mark helped on marked slots on every later
date. This split describes where the errors fell. A binary predictor
can help overall without improving both classes.

For example, after S19A lines 2831 and 2833, line 2835 arrived in the
window. The forecast fell from 6.21 to 5.92°/s, but the tag rotated at
17.22°/s. The same adjustment helped after lines 3028 and 3029. With
3030 marked, it fell from 7.72 to 7.34°/s against 3.44°/s observed.
These values invert the log scale for readability.

## Could the change have started earlier?

On **all ten dates**, the mean log rotation rate over the two seconds
ending at decision was higher in marked slots. That interval includes
the possible arrival. On five dates the marked group still had higher
average rotation during the outcome. A fitted reduction relative to
movement history need not mean slower absolute motion.

| Check | Development saving | Later saving |
| --- | ---: | ---: |
| Original future movement, 2 to 4 s | +.003643 | +.000179 |
| Planned earlier movement, −4 to −2 s | −.000275 | −.000085 |
| Immediately before the band, −2.6 to −0.6 s | +.000018 | +.001108 |
| Future movement with motion history ending at −0.6 s | +.000279 | −.002704 |
| Future movement with richer call history | +.003436 | −.000921 |
| Richer history plus half-second rotation rates | +.002040 | +.000488 |

The earlier comparisons use the same slots and slide the sensor history
back with the target. They diagnose timing, since the mark itself was
still in the future. The closer one improved more on later dates than
the actual forecast did. Ending motion history before the possible
arrival also erased most of the development gain and reversed the later
result. A shared activity cycle or a return toward typical movement
after faster rotation remains plausible. See the [decision log](../../experiments/expected-turn-checks.md)
for when the added checks were chosen.

## Who called, and what was observable?

We use the first click's arrival at the wearer's tag. We never convert
it into an emission time or assume the whale heard it. A is one local
non-wearer role within a recording label, B the wearer. These labels
were assigned retrospectively. They do not prove a continuing caller,
a direct path or independent identification. We cannot rule out echoes,
tag motion, a third animal, noise or unmeasured changes in the caller.

- Matching the deployment and exact start against [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues)
  confirmed the same local role for 1,276 of 1,342 distinct lines.
  The remaining 66 are on 103a outside S01. This checks overlapping
  annotations. Only one view per date enters the score.
- We screened other clicks within 5 ms at each start. Widening that
  screen to 20 ms removed 11 later slots and reversed the saving to
  −.000302. Dropping every slot with a possible copy on another tag
  removed two later slots and left +.000434.
- Using the [pulse-spacing check](../../SOURCES.md#sp3-attribution-methods),
  39 later returns differed from the wearer's reference by more than
  0.10 ms, 19 were near it and nine lacked a comparison. Even 20 of
  40 checkable **wearer** calls on 106a failed that tolerance. None
  of its six returns was clearly separated by this check. Removing
  slots with any near match left 72 later slots and −.000175 saved.
- Only 44 of 67 later returns had three distinct opening clicks marked
  by decision. Keeping these and all 59 unmarked slots left +.000470.
  Even then the source label may use later information. The forecast
  assumes a supplied onset label, not a working live detector.
- With no repeated anchor or return line, 71 later slots remained and
  the gain became −.001494. Requiring a later start by the same role
  within 10 seconds of decision left 90 slots and +.001224. This last
  filter looks ahead. Neither it nor a gap in the annotation can
  certify continuous acoustic coverage. These checks keep the fits fixed.

**Next test.** On new synchronized pairs, identify the caller independently
and mark arrivals from continuous audio blind to movement. Match the
wearer's rotation up to the opening of the band and record both animals'
activity. Separate verified returns from verified missed beats and unreadable
audio. Require a gain on verified returns across dates before interpreting
an average improvement as evidence about a listener.

## Does the current mark beat the recent return rate?

[T-642 follow-up #3370](https://github.com/DenisSergeevitch/whales2human/pull/3370)
· @ormeilu with OpenAI Codex · 26 December 2026 · [Plan](../../experiments/return-rate/plan.md)
· [Replay, exclusions and independent check](../../experiments/return-rate/README.md)

**Moving the marks within short stretches gave lower average error on
the three later dates.** The original small gain over movement history
does not show that the particular return helped. This is an exploratory
audit of the same observations. The [movement question](listener-summary.md)
remains open.

At 0.6 seconds after the projected start, both forecasts use the same
fitted coefficients for the wearer's recent motion, calling activity
and the gap between the two starts. M uses the observed return mark.
R substitutes the fraction of earlier slots marked in the last 20 seconds
for the same local voice and recording, adding one observation at the
training rate. This lets a run of activity or annotation persist without
telling R whether this particular coda was listed. Both predict the log
rotation rate two to four seconds after the projected start.

| Tag | Marks / slots | M wins vs R | Error R | Error M | Shifted error minus M |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 6 / 12 | 9 | .199668 | .173325 | +.011641 |
| 114b | 13 / 17 | 9 | .174553 | .175720 | +.003973 |
| 119a | 21 / 30 | 13 | .170147 | .167816 | +.002239 |
| 061b | 241 / 442 | 223 | .213458 | .214121 | +.000211 |
| 078a | 22 / 54 | 28 | .196705 | .200344 | +.000479 |
| 085a | 65 / 120 | 71 | .208227 | .205036 | +.004647 |
| 090a | 62 / 105 | 61 | .198879 | .195267 | +.003126 |
| **Development** | **430 / 780** | **414** | **.194520** | **.190233** | **+.003759** |
| 097a | 16 / 20 | 9 | .142390 | .150449 | −.008003 |
| 100b | 41 / 65 | 32 | .166231 | .167859 | −.002511 |
| 103a | 10 / 41 | 23 | .143527 | .131870 | +.006844 |
| **Later** | **67 / 126** | **64** | **.150716** | **.150059** | **−.001224** |

The later saving against R was .000657, with dates weighted equally.
It ranged from −.004844 without 103a to +.005015 without 097a.
On marked slots M won 30 of 67 times and **raised** mean error by
.002736. Both checks failed. For [S19A](../../SOURCES.md#s19a-retagged-deployment)
line 2970 after 2968 and 2969, two of three recent slots were marked.
M lowered the prediction from 2.577 to 2.545 when the observed value
was 3.534. On line 3190 after 3187 and 3188, one of three was marked.
Lowering 1.973 to 1.918 helped against 1.267. Values are log(1 + °/s).

To check timing, shift the marks cyclically within each voice's 20 s
bins, holding movement and fits fixed. Only 22 of 55 later bins mixed
marks and gaps (64 slots). The mean over every shift including zero
was .148836 against M's .150059. Substituting each bin's fraction
saved .002183, and using a shifted binary mark added .000960 back.
The fractions use future information. This diagnostic keeps local
counts but can break the sequence of anchors. It provides no live
forecast or significance test.

The same update saved more against R for movement just **before** the
possible arrival (.001333). The failure on marked slots also survived
[posture and clock checks](../../experiments/return-rate/README.md#decision-record)
on [S06](../../SOURCES.md#s06-depth-and-posture). It remains possible
that annotation gaps or activity explain the difference. These assigned
roles cannot establish who heard whom. On the new pairs described above,
keep the local rate as a comparator and check whether real arrivals
beat both prior activity and shifted arrivals on multiple dates.
