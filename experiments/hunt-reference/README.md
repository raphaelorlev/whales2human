# A hunt of the right age can be too long for the available time

**When the next start is fixed, check that each proposed duration
fits.** In one old three-tag encounter the listener's hunts looked
9.07 minutes shorter than its other eligible hunts. Of that difference,
8.60 minutes came from comparisons with durations that could not fit
before the listener's next start with the required eight-minute gap.
Whether that next start should be fixed is a separate question.

25 December 2026 · @GusevV1987 with OpenAI Codex. Exploratory methods
check for [T-1229](../../theories/current/companion-stop.md#the-lead).
[Plan](plan.md) · [Exact example](toy.json) · [Calendar results](calendar.json)
· [Program](calendar_check.py) · [Movement and hunting guide](../../theories/current/listener-summary.md).
The example is deliberately constructed. The real date was selected
after a [planning calculation](../hunt-design/README.md) showed an
offset under shuffled schedules.

## Why the next start matters

Imagine B has three hunts of 10, 11 and 20 minutes. A starts four
minutes before B. A's last click falls eight minutes into B's
first hunt. All three of B's hunts are still going
at that age. The next start on B is 19 minutes after its first.
Leaving eight minutes of rest, only the 10 and 11 can come first.

| B duration assigned first | Minus mean of the other two | Possible with starts fixed? |
| ---: | ---: | --- |
| 10 min | −5.5 min | Yes |
| 11 min | −4 min | Yes |
| 20 min | +9.5 min | No |

There is no response in this construction. Draw a random admissible
order independently on each of eight hypothetical days. The ordinary
age comparison gives each of the three labels equal probability.
Every observed sum is at most −32 minutes. Even one 20-minute hunt
in first place gives a sum of at least 9.5 − 7 × 5.5 = −29 minutes.
Thus the largest one-sided p-value under that comparison is
(2/3)⁸ = 256/6561, below .05. **Every sample would pass.**
Eight days were chosen to illustrate this failure.

Now let each duration carry the rest that followed it. The next
start moves. All three hunts can come first, with equal probability,
and the same comparison has the right reference distribution.
Counting ties against rejection gives these exact frequencies.

| Source of the eight dates | Test draws from | Samples meeting p ≤ .05 |
| --- | --- | ---: |
| Fixed starts, required rest | Any hunt at that age | 65,536 / 65,536 |
| Fixed starts, required rest | Only fitted schedules | 2,304 / 65,536 (3.52%) |
| Durations with their rests | Any hunt at that age | 81,920 / 1,679,616 (4.88%) |

This is a counterexample to automatic interchangeability. It gives
no false-alarm rate for real field recordings. The exact test here
also differs from a finite Monte Carlo p-value.

## One actual calendar

On **11 September 2002**, three listed companion stops in the selected
3 to under 15 minute start band had a same-age comparison. They
covered just **two** recipient hunts. One additional stop had no
comparison. Start times and their offsets come from the published
analysis, including its uncertain Gulf clock. We kept complete
hunts, quiet hours, age, movement and depth requirements and the
intersection of alternatives over repeated stops as specified
[before enumeration](plan.md). We used duration directly. The
unrelated-tag count used by the forecast model was not required.

For each stop split the difference with its reference into contributions
from other durations that would and would not fit B's actual slot.
Divide **both** sums by the original count of alternatives. Give the
stops equal weight. The average share that would fail is 5/6. These
terms sum to −8.603 minutes, the remaining terms to −0.464. That is
94.9% of the signed difference. The remainder is not a new mean
after dropping alternatives. Fit is necessary with starts fixed,
and alone does not make a proposed substitution admissible.

There are 6, 3 and 4 movable hunts on the three tags. We enumerated
every assignment, keeping dates with at least one supported stop.
Each entry below describes a collection of alternative schedules
of this **single** date.

| Rule | Orders | With a score | Mean difference | Central 95% of scores | As low as observed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed starts, leave 480 s | 13,824 | 13,032 | −4.461 min | −9.399 to +2.765 | 792 / 13,032 (6.08%) |
| Fixed starts, no rest limit | 103,680 | 102,576 | −0.383 | −9.066 to +9.396 | 3,168 / 102,576 (3.09%) |
| Move each hunt with its following rest | 103,680 | 91,867 | −2.221 | −9.177 to +9.298 | 2,972 / 91,867 (3.24%) |

For this date even the unrestricted orders all avoid direct overlap.
Some leave less than eight minutes, so a detector based on an
eight-minute gap could not return those separate runs. That row is a
diagnostic only. Under the fitted rule the impossible alternatives
account for −4.728 minutes on average. The remaining contribution is
+0.267. Averaging their weights gives 56.2% impossible.

The planned diagnostic passes **narrowly** on the original clock.
Moving the following rest reduces the absolute mean by 50.22%.
The margin beyond half is only 0.58 seconds. Capping ages at 45
minutes leaves the result unchanged. Moving the other two clocks
one minute earlier gives −2.090 and −1.839 minutes, a 12% reduction.
Moving them one minute later leaves two supported stops, and gives
−3.904 and −2.627, a 33% reduction. With that later alignment the
two tails reverse their ordering (4.51% and 11.88%). The size of the
offset is sensitive to timing and to which orders have a comparison.

## What to change

Specify which starts are conditioned upon before planning a timing
test. If they are fixed, compare **whole feasible schedules**. Check a
second model in which starts can move, especially when a whale that
stops sooner might also start sooner. A fitted shuffle can absorb
part of a real change by conditioning on that later start. We do not
know which model generated the observation.

This qualifies how to use the same-age comparison in the
[original work](../../theories/current/companion-stop.md). It preserves
the historical scores. There is no seven-date replacement p-value.
[T-2525](../../theories/current/hunt-slots.md) changed the companion's
stop while holding the listener fixed. Here we check the durations
offered as alternatives for the listener itself. [#2896](../companion-stop/review.md)
calibrated a different test based on clock shifts. None establishes
a sound path, caller, attachment throughout, hearing or causation.
The end of a listed run requires future clicks. Nothing here can
forecast a listener's response in real time.

## Reproduction

Only [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques and the Gulf field and annotation teams. The code
uses the first entry of [the pinned spans](../hunt-design/pins.tsv).
Read only bytes 32279734 through 39243008 inclusive of clall.txt as
sw02_254.txt in an external directory INPUT, or use an existing local
full file as INPUT. See the [input instructions](../hunt-design/README.md#reproduction).
No separate licence identified. No rows included. Requires the
preceding hunt-design methods, Python 3.12 and NumPy 1.26.4.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB test_check.py -v
python3 -IB calendar_check.py toy > "$OUT/toy.json"
python3 -IB calendar_check.py "$INPUT" > "$OUT/calendar.json"
cmp toy.json "$OUT/toy.json"
cmp calendar.json "$OUT/calendar.json"
```

Use a fresh external OUT directory. The small case was verified by
convolution and direct enumeration of label sums. A separate Grok
implementation recovered the laws and panel distributions, agreeing on
86 numerical checks to 3 × 10⁻¹⁵. Its first version admitted comparisons
before the quiet limit. Requiring the written limit at every candidate
moment restored the published −9.07 before comparisons. Claude Code
challenged the fixed-start assumption before enumeration. These checks
are numerical and add no dates.
