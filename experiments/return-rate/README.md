# T-642 · Replaying the recent-rate comparison

[Result and limits](../../theories/current/expected-turn.md#does-the-current-mark-beat-the-recent-return-rate)
· [Plan](plan.md) · [#3370](https://github.com/DenisSergeevitch/whales2human/pull/3370)
· @ormeilu with OpenAI Codex, 26 December 2026

Use the [original download and environment steps](../README.md#expected-returns-and-turning)
through the Python download block. The two programs here require only
`retag.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment), aab40e2)
and the ten [S06](../../SOURCES.md#s06-depth-and-posture) v2 MAT files
under S06/. Both verify the original hashes. Keep inputs and detail
outputs outside Git. From the repository root in a POSIX shell:

```sh
D="$HOME/expected-turn-642"
P="$D/env/bin/python"
A=experiments/return-rate/audit.py
"$P" -I "$A" "$D" --details "$D/raw.csv"
"$P" -I "$A" "$D" --offset -1 --details "$D/minus.csv"
"$P" -I "$A" "$D" --offset 1 --details "$D/plus.csv"
"$P" -I experiments/posture-audit/turned.py whole+cut "$A" "$D" --details "$D/cut.csv"
S06_REPAIR=faults,end,compass S06_COMPASS=acc "$P" -I tools/s06.py run "$A" "$D" --details "$D/fixed.csv"
"$P" -I experiments/return-rate/check.py "$D" "$D/raw.csv" "$D/minus.csv" "$D/plus.csv" "$D/cut.csv" "$D/fixed.csv"
```

Tested with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. No manual
decisions. [audit.py](audit.py) reuses the [parent](../expected_turn.py)
for calls, sensors, scheduling, movement features and fits. Stderr gives
exclusions. The CSV lists each scored slot for each target, with S19A
line numbers u, v and mark (0 if unmarked), prior slots n, prior hits,
target y, predictions H (history), R (recent rate), M (mark), expected
shifted loss, and the three squared errors. A win means M beats R.

[check.py](check.py) uses the [separate reconstruction](../expected_turn_check.py)
with quaternions and augmented least squares. It rebuilds raw future slots,
counts earlier marks with a queue, makes three copies of each test row
(rate, zero, one) and enumerates every rotation of each bin. It agreed on
all 906 keys, prior counts, outcomes, predictions and mean shifted losses
(absolute tolerance 1e−9 for real values). It compares winners on the
other files without independently rebuilding the sensor repairs or lead
targets. Both programs use the same source releases and retrospective roles.

## Decision record

Plan [5b8e200ab](https://github.com/ormeilu/whales2human/commit/5b8e200ab7496c8aa316dc2a2f1192293745f3b2)
before scoring. No rule changes. Each cell below is an equal-date mean
of squared errors or differences. Positive differences favor M.
The marked column averages only marked slots within each date.

| Panel | H | R | M | R−M | Marked R−M | Shift−M |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, future | .193875429 | .194519614 | .190232585 | .004287029 | .003354274 | .003759251 |
| Later, future | .150237919 | .150716150 | .150059241 | .000656909 | −.002735632 | −.001223695 |
| Development, before band | .181626921 | .181045999 | .181609343 | −.000563344 | −.000048697 | −.000367466 |
| Later, before band | .117693072 | .117918716 | .116585282 | .001333434 | −.001482546 | .000646144 |
| Later, −0.1 s | .151899914 | .152360942 | .151376826 | .000984116 | −.002458453 | −.001237568 |
| Later, +0.1 s | .150518889 | .150893022 | .150677825 | .000215197 | −.003258269 | −.001272808 |
| Later, whole+cut | .149839313 | .150260527 | .150176086 | .000084441 | −.002632403 | −.001226855 |
| Later, depth, end and compass | .150289281 | .150706748 | .150119314 | .000587434 | −.002504694 | −.001239535 |

The [parent accounting](../README.md#expected-returns-and-turning) holds
for both raw panels. Of 1,387 and 205 consecutive pairs, respectively,
250 and 36 missed the gap rule, 209 and 19 returned early, none returned
twice, 50 and 13 had competing clicks, 14 and 0 lacked history or coverage
and 84 and 11 failed spacing. No follow-up alone was missing.
The lists screened only through decision agreed with the full lists.
Inserting a mark at decision and another two seconds later never changed
the recent rate. Sensor shifts retained all keys but reversed the winner
on 4 and 7 later slots. The +0.1 s run can use an extra sample, so it
diagnoses sensitivity only. These shifts do not bound sound travel time.

[Whole posture with cuts](../posture-audit/README.md) dropped six unmarked
slots (four on 061b, one each on 090a and 103a). Two on 061b failed only
follow-up and still entered the recent history when in range. The other
four failed history. One winner changed among 125 common later slots.
The mark lost to H by .22% as in #2669. That repair leaves the known
114b compass problem. The [separate reader](../../tools/s06.md) fixes
that axis assuming an accelerometer error and checks depth and tag ends.
It kept all keys and later winners. Neither repair proves attachment.

Post hoc description of the frozen predictions: 34 later slots had no
previous decision in range, where R is just training frequency. R−M was
+.002733 there, +.000391 on the other 92, averaging dates within each
subset. The checker also prints the marked cases with the largest loss
and saving. No subset replaced the failed comparison.
