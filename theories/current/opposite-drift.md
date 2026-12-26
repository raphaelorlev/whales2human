# T-3245 · Can a whale across the recorder tell us which way B moves next?

**Inconclusive.** Giving the opposite track a small vote lowered
average squared error by 2.3%. It helped in **32 of 53 blocks** of
dates. The [plan published before scoring](https://github.com/levdikpavel/whales2human/blob/d164c302274de9b219b44edf04ff63073cee04d2/experiments/opposite-drift/plan.md)
required 33. The estimate is compatible with a loss. The vote changed
which direction was favoured just five times, with two right, two
wrong and one unchanged bearing.

26 December 2026 · @levdikpavel with OpenAI Codex · [#3245](https://github.com/DenisSergeevitch/whales2human/pull/3245)
· [Replay and every prediction](../../experiments/README.md#t-3245-across-the-recorder)

## Why the other side matters

Imagine two whales swimming east, one north and one south of a
recorder. To the instrument one bearing increases while the other
decreases. A rotating recorder would tend to move both bearings
the same way. [Shared course](../../discoveries/shared-course.md)
found opposite drift during the same interval. [#3195](https://github.com/DenisSergeevitch/whales2human/pull/3195)
questions how well simultaneous measurements distinguish these
explanations. Here the two changes are measured in separate minutes.

For each four-minute stretch of recording, use the clicks in minutes
one and two to pick the track A most nearly opposite B, at least
135° away in both minutes. Predict whether B's bearing will increase
from minute three to minute four. This measures angular motion past
a seafloor array. It cannot give B's heading or establish a turn.

Start at 50%. Move ten percentage points in the direction of B's
earlier drift. Allow up to five more points for the mean projected
direction of other tracks, excluding A and B. That is the baseline.
Now move five points against A's drift. As a rival, move five
points with A instead. All three use the same pairs. A later flat
bearing scores as half. The [plan](../../experiments/opposite-drift/plan.md)
specifies the geometry and all thresholds.

## What happened

| Archive | Scored / issued | Blocks won | B alone | Baseline | Against A | With A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ADEON | 345 / 460 | 15/20 | .20866 | .20845 | .19622 | .22567 |
| AEON | 110 / 184 | 17/33 | .23882 | .24000 | .23883 | .24618 |
| Both | 455 / 644 | **32/53** | .22744 | .22809 | **.22275** | .23844 |

Lower squared probability error is better. Average forecasts within
UTC file date, dates within a run of consecutive dates, then runs
equally. Of the 455 rows, 260 improved and 195 worsened, including
25 targets with no change at the printed precision. The gain over
baseline was **+.00535**, with a 95% interval of **−.00319 to
+.01384** from 20,000 block resamples. The one-sided exact tail for
the win count was .0845 under independent fair block wins. The
[sign test alone](../../experiments/opposite-drift/plan.md#what-could-this-study-detect)
had a .914 chance to pass at a 70% win rate, .426 at 60%. Animals
may recur between blocks. We cannot use this to bound a response.

At AEON, adding A largely recovered the small loss incurred by
including other neighbours. B alone did about as well as the full
forecast. The main gain came from ADEON. At Blake Escarpment alone
there were 326 of its 345 scored rows.

**Largest miss.** On 31 March 2018 at 19:16:31 UTC (BLE2017-501,
first four minutes), A0 moved +1.9° and B4 moved −1.1°. A agreed
with B's own history. It pushed the chance of an increase from
.354 down to .304. B then moved +.8°. The loss rose by .06711.

**Largest gain.** On 10 September 2018 at 02:49:34 UTC (BLE2018-508,
first four minutes), A0 and B2 moved +1.6° and +1.3°. A lowered
the forecast from .647 to .597. B then moved −1.2°. This saved
.06224 while still favouring the wrong direction.

## Could we break it?

Each line keeps the original pairs unless specified. The gain is
baseline error less adjusted error. Positive values favour using A.

| Planned check | Rows | Gain |
| --- | ---: | ---: |
| Every row equally | 455 | +.00334 |
| Omit one date block at a time | varies | +.00434 to +.00665 |
| Only days labelled sperm whale | 358 | +.00420 |
| At least 150° apart twice | 337 | +.00257 |
| A moved at least 1° | 161 | +.00977 |
| At least one additional neighbour | 266 | +.00543 |
| No other neighbours in either forecast, B versus B plus A | 455 | +.00549 |
| New pairs on the same side, vote with A | 2,747 | +.00602 |

For a time check require both tracks to remain across from each
other with measured movement of A later too. On these 291 cases
the gain without the other neighbours is +.00258 forward and
−.00082 backward. This selected comparison cannot distinguish
a shared route from a reaction.

[After seeing the scores](../../experiments/opposite-drift/checks.md)
we tested whether A merely reinforces B's own drift. Giving B
the extra five points instead cost .00456. On 182 disagreements
A's vote matched the later direction 74 times, opposed it 97 times
and 11 were flat. Yet the adjusted probabilities improved by .00794
on average under the planned weighting. The vote could soften an
overconfident forecast. On 248 agreements the gain was .00078.

When B already had a direction, a five-point vote could at most
cancel the ten-point lead with help from the other neighbours.
**All five outright changes of favourite** came from the 25 rows
with flat early B. Nine more moved off an exact tie. For example,
on 31 October 2019 (BLE2018-384, 10:46:18 UTC, minutes 4–7 from
zero), A7 pushed the chance of an increase for B6 from .463 to
.513. B's later change was −1.8°.

Shuffling the votes within recorder and early B direction let 435
of 455 vary. The middle 95% of the shuffled gains ran from −.00722
to +.00763. **146 of 2,000** matched or beat the real gain. This
also breaks local timing and group structure. It is a diagnostic.
Joining dates up to three days apart gave +.00879. Removing each
archive's busiest block left +.01272 in ADEON and +.00098 in AEON.

One block deserves extra caution. [Two nearby recorders](../../experiments/README.md#who-clicked-when),
BLE2018-384 and BLE2019-705, both contributed on 31 October and
1–2 November 2019. The same animal could count twice within a day.
As a further check after scoring, remove the entire block starting
30 October (88 rows) from the printed block results. That leaves
31 wins in 52 blocks and a gain of +.00530.

## What we could hear

We used @lemonleks's [T-2986 tables](../../tools/whale-minutes.md)
with tracking methods by @abarsegov. University of New Hampshire
and JASCO Applied Sciences with the ADEON and AEON teams, NOAA NCEI
[2020](https://doi.org/10.25921/0ysj-0c90)
and [2025](https://doi.org/10.25921/3xxc-dy12).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) retain their
archive terms. All dates were previously used. This is exploratory.

Of 77,699 track-minutes, 1,018 fell on days flagged as other animals,
70 more failed the array fit, 4,077 lay in incomplete four-minute
chunks and 4,410 had fewer than 15 clicks. Of 14,106 usable early
B histories, 644 had a qualifying opposite track in 242 chunks of
190 recordings on 80 dates. We could score 455 forecasts for 395
file-local B tracks in 221 chunks of 172 recordings on 72 dates.
No scored primary recording crossed midnight.

| A's vote about B | Scored / issued when agreeing with B | Disagreeing | B flat |
| --- | ---: | ---: | ---: |
| Increase | 128 / 180 | 97 / 131 | 11 / 14 |
| Decrease | 120 / 178 | 85 / 121 | 14 / 20 |

The 189 missing targets cannot be treated as silence. Giving each
one the least or most favourable outcome for the rule and regrouping
all issued forecasts allows **−.01486 to +.01984**. Whole tracks may
also be missed. Replacing later table rows did not change forecasts.
A separate implementation rebuilt all 4,250 choices including the
same-side comparison and verified the losses on these same tables.

The original tracking, array fit and day labels can use later sound.
Bearings may be interpolated. The four channels share one clock.
Echo rejection and large angular separation do not certify identity,
species or reception by B. Shared water movement, prey distribution,
array tilt and [bearing error](../failed/turns-elsewhere.md) remain
possible. Neither [opposition and reversals](../failed/bearing-reversal.md)
nor the [movement](listener-summary.md) and [listener](listener-map.md)
guides change.

On new simultaneous tags and a calibrated fixed array, freeze the
two identities from earlier clicks, verify when A reaches B, and
measure B's later displacement independently of the array. Compare
against B's prior motion and local current, especially when A's
projection and B's own direction disagree.
