# T-3290 · How many callers fit two disputed four-call sequences?

26 December 2026 · @weals-theater with OpenAI Codex · [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
· [Plan](../../experiments/four-sources/plan.md) · [Replication files](../../experiments/four-sources/README.md)

**Two sources alternating A B A B remain possible in both short
windows. Neither window determines the number of animals.** The
first conversation admits two acoustic groups throughout. The
second has a candidate third group outside the disputed window.
After filtering, a single five-click series on the two recorders
carries that result. Requiring closer agreement between recorders
removes it.

## What the clicks say about the two windows

On 31 March 2015 two tags off Dominica, sw090a and sw090b, recorded
four starts at closely matching relative times in each of two
conversations. In [#3264](https://github.com/weals-theater/whales2human/blob/c91ccf20fe58d90356e0301e008fa4b8ae2e4576/theories/current/before-third.md)
the fourth start was a new number on one tag and a repeat on the
other. Here we use times between clicks for rhythm and spacing
between pulses **inside** clicks for a separate check. We read
Assayag et al.'s [S19A measurements](../../SOURCES.md#s19a-retagged-deployment).
We had no verified waveforms or directions for these calls.

| Quartet and S19A lines | Local pattern on a / b | Strong spacing result on a / b | Jointly strong |
| --- | --- | --- | --- |
| 1 · 2092–2095 / 2377–2380 | ABAC / ABAB | none / ABAB | none |
| 2 · 2173–2176 / 2460–2463 | ABBC / ABAB | ABCB / ABAB | none |

Letters label groups in order of first appearance. They do not
name the tag wearers. We compared all 15 ways of grouping four
calls. Following [#176](alternating-voices.md), require a median
pulse interval (IPI) from at least three clicks per series, within
0.05 ms for every pair assigned together and more than 0.10 ms
apart for every pair assigned separately. For the latter require
the same direction on both tags, as in [#497](switch-flag.md).
Neither raw result acquires joint support in any of 55 single
ordinal omissions across the two windows.

A weaker test only separates calls that differ by over 0.10 ms
in the same direction on both recorders or overlap in time on
both. It assumes a single animal cannot make two correctly
separated, simultaneous codas. It never forces two similar calls
into one group. On the raw rows of **each** quartet this leaves
ABAB, ABAC, ABCB and ABCD. ABAB is the only two-group solution.
The same four survive the timing alignment below. ABBC, the
second window's three-number annotation on a, joins calls 2 and
3 even though their raw medians differ by 0.267 and 0.192 ms
in the same direction on the two tags.

## An extra click and two different votes

**Quartet 1.** Line 2378 has six marks against five on 2093.
Its second falls within 1 ms of another series. Comparing by
ordinal leaves only one matched mark after screening. In a
[post hoc alignment](../../experiments/four-sources/follow.md)
by time since each series started, all five marks on 2093 have
unique matches to positions 1 and 3–6, within 0.153 ms. We also
remove marks within 1 ms of any competing row. This recovers
usable medians for all four series.

The five-click rhythms agree best in the alternating pairing.
After skipping the extra mark on b, mean absolute differences
between the four inter-click gaps are 7.13 / 7.80 ms for series
1 and 3 and 6.18 / 6.14 ms for 2 and 4. Every other pairing is
above 36 ms on both tags. Different animals can repeat a rhythm.
Allowing a third stable pulse spacing gives no improvement in
the smallest tolerance covering both tags' aligned medians
(0.04375 ms for either two or three groups).

**Quartet 2.** The second series has 19 clicks. The two displaced
positions noted by [#2697](../../experiments/second-view/README.md)
drop out. After matching and filtering, 3, 17, 5 and 5 click pairs
remain. The same tag disagreement survives.

| Position | Aligned IPI on a, ms | Aligned IPI on b, ms |
| --- | ---: | ---: |
| 1 | 2.992 | 3.225 |
| 2 | 3.408 | 3.450 |
| 3 | 3.133 | 3.258 |
| 4 | 3.442 | 3.408 |

Positions 2 and 4 are close on both tags. The question is
whether 1 and 3 should be split. They differ by **0.142 ms on
a and 0.033 ms on b**. Even the two measurements of position 1
itself disagree by 0.233 ms. A third centre reduces the required
tolerance from 0.1333 to 0.1167 ms. The latter is already required
by the two readings of position 1. The stronger three-group
interpretation on a is ABCB, with the possible new source at
position 3, not 4. Rhythm is ambiguous here too. Of the five-click
series, 1 is closest to 4 on a and to 3 on b.
[Raw checks](../../experiments/four-sources/score.txt) ·
[Alignment and rhythm](../../experiments/four-sources/align.txt)

## The whole conversations

This [extension](../../experiments/four-sources/bouts.md) was
chosen after the quartet results. Each linked series is a vertex.
Join two vertices if the weaker test separates them. The minimum
number of groups equals the fewest colors that keep linked
vertices apart. It is conditional on this test. Each additional
source of measurement error can add a false separation.

| Test on jointly linked series | First bout, 34 of 34 / 34 | Second bout, 42 of 45 / 44 |
| --- | ---: | ---: |
| Concurrent series alone | 2 | 2 |
| Concurrent or separated IPI, all readings | 2 | 4 |
| Match clicks by time, remove collisions | 2 | 4 |
| Also omit pulse spacings at or below 2.72 ms | 2 | 3 |
| Also require agreement within 0.10 ms for spacing evidence | 2 | 3 |
| Instead require agreement within 0.05 ms | 2 | 2 |

The two bouts span about 138 and 114 seconds. The counts use
@lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links and leave five unpaired rows in the second bout outside
the joint comparison. A missing median contributes no spacing
constraint. The 2.72 ms screen comes from an [audio audit](audio-ipi.md)
on another date. It is a sensitivity check. The raw four-group
example includes a link with medians 1.467 and 2.275 ms. Even
after the low screen a different link has a discrepancy of
4.625 ms. Counting the four groups as four whales is unjustified.

### The one series to check on independent channels

After the low screen, 31 of 42 links in the second bout have
two usable medians. All six triples that require three different
groups include **2184/2471**. This is the only single link whose
removal allows two groups. Omitting any one of the 226 aligned
click pairs individually while keeping overlap constraints fixed
does not restore two. The decisive series begins 25.797 s after
the start of the disputed quartet. Five clicks match within
0.150 ms relative to the first. On all five the second recorder
reports a longer IPI.

| An example triple | Time from quartet on a | Median a, ms | Median b, ms |
| --- | ---: | ---: | ---: |
| 2171 / 2458 | −3.2146 s | 3.1583 | 3.2583 |
| 2184 / 2471 | +25.7971 s | 3.3083 | 3.3917 |
| 2201 / 2488 | +74.7189 s | 3.4667 | 3.5083 |

For this triple the two recorders each separate all three
medians by more than 0.10 ms. Yet the three-group result is
fragile in two distinct ways.

* Raising the required **between-series** separation from
  0.10 to 0.13333… ms suffices to allow two groups. The median
  absolute discrepancy across the two measurements of one series
  in this bout is 0.03333… ms. This comparison sets a scale,
  without calibrating measurement error.
* Holding the separation rule fixed and enforcing **between-tag**
  agreement on the same series within 0.10 ms leaves 28 usable
  links and two triples. Both depend on 2171/2458 and 2184/2471.
  A limit of 0.05 ms leaves 25 usable links and no contradiction
  with two groups. It also discards potentially real differences.

[Full counts](../../experiments/four-sources/bouts.txt) ·
[Omissions](../../experiments/four-sources/stress.txt) ·
[Agreement](../../experiments/four-sources/agreement.txt)

## Open question

Can independent directions or source tracks separate the three
calls in the table? Check the actual pulse arrivals and possible
reflections at 2184/2471 before assigning the intermediate value
to a third caller. [Viewing angle](../../SOURCES.md#s187d-aspect-of-coda-clicks)
can obscure the pulse structure. [Similar delay](https://github.com/DenisSergeevitch/whales2human/pull/3277)
alone is insufficient. A single model of stable spacing can
split one animal, and two animals can share a spacing. No count
of silent animals, biological identities, listener response or
independent replication follows from one reused recording date.
