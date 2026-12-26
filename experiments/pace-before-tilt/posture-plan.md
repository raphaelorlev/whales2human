# T-509 · Which warnings survive a different reading of posture?

2026-12-26 · @ormeilu · exploratory measurement audit

On the same five Dominica dates as [#1798](../../theories/current/pace-before-tilt.md),
a gain from A's fast search clicks that survives a change of B's pitch
screen **and** beats displaced labels within A could distinguish a timely
forecast of B's departure from selection on posture and shared dive phase.
The [movement guide](../../theories/current/listener-summary.md) and
[listener map](../../theories/current/listener-map.md) caution against another
effect search here. This checks the published comparison itself.

I have read the original scores and examples including the only two first
warnings with departures, both on 078c. [#2669](../posture-audit/decisions.csv)
reports 134 → 121 before the clock, wear and continuous motion screens
and .001716 → .001939 saved in development. Its main audit run stopped
at the old reference scores. I suspect at least one of the **15 first**
warnings changes too. Same set of (B, native issue second) refutes that.
Check separately whether the direction of the development saving changes
and whether the within-A control can ever distinguish cue timing.
No new records, requests or reservations from
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No progress check is at stake. The correction uses whole dives, including
later observations. It tests sensitivity and cannot supply a live feature.

## Rebuild before changing pitch

Rules from the [original plan](plan.md), [clock audit](audit.py) and
[T-509](../shallow-search/score.py). Use the [eleven pins](../shallow-search/files.sha256)
for S06 v2 and S429C via S509C, plus S1639B deployments.csv as in audit.py.
Use both directions, adding the following seconds to the second tag to
align with the first. All dates spent. Group simultaneous recordings, 078b,
excerpts, S01 and S19A by whole date. No other tags, partial dates or
annotations enter. Repeated wearers across days remain possible.

| Date | First | Second | Add |
| --- | --- | --- | ---: |
| 2014-04-29 | 119a | 119b | 1870.17 |
| 2015-03-02 | 061b | 061c | 3833.84 |
| 2015-03-19 | 078a | 078c | 2466.84 |
| 2015-03-31 | 090a | 090b | 1449.72 |
| 2015-04-01 | 091a | 091b | 2011.47 |

* Floor sensor times to tenths from zero. Require finite p and pitch
  at 10 Hz. Stop exclusively 30 s before the earlier of integer file
  duration and these caps in s (119a 33470, 119b 31620, 061b 26830,
  078a 35600, 090b 32485). D is trailing ten-sample median pressure
  depth in m including endpoint, V its difference from five seconds
  earlier divided by five, P trailing ten-sample mean pitch in degrees.
* First reproduce the unstepped grid. Issue at native B minutes from
  600 s with A also in record from 600 s. B raw depth ≤10 throughout
  [−30,0], V <.2 and P ≥−5 at −25 and 0, A D ≥30 at −5, B through
  +190 s. A is the provisional maker. Unique listed times per tag rounded
  to ns. In (−25,−5] require ≥8 consecutive-mark gaps in [.25,1.50] s.
  Fast if their median <.50 s. Reject a match of five consecutive
  A marks there to five consecutive B marks in (−60,0] within 2.5 s
  at start and .002 s each gap. Five seconds allows 7500 m at 1500 m/s
  with perfect clocks. No direct arrival, identity, echo rejection,
  filtering delay, audibility or absence of clicks can be certified.
* Rebuild with +11.23 s from native 16345.6 on 078c pressure and
  clicks, from 6432.4 on 091a pressure alone. Reject intersections
  of A [−45,0] or B [−600,+190] with the open interval between
  samples across a skip. Require those spans inside native S1639B
  [on_whale_s,off_whale_s). These are retrospective estimates.
  Drop post-skip 078c in either direction at issue. Check B's P and
  V gates every tenth from −25 through 0. Take the first surviving
  minute by B and last raw >10 m tick since file start (or none).
  Repeat with April step 11.268 s. No later March segment qualifies.
* Outcome is first raw B ≥30 in (0,180] followed by 100 samples all
  >20 m. History distance is Euclidean on B D/3,V/.2,P/15 at issue,
  seconds since last >10 m capped at 600 (600 if none) /180, B count
  (−60,0]/20, A D/200,V,P/30 at −5, A count (−45,−25]/20,
  (median regular gap there −.5)/.15 or zero if none and indicator of
  any such gap. Take up to five closest per other development date
  (first four), stable ties first tag as A then reverse, chronological
  within direction. April never trains. With n neighbors, p=(1+hits)/(2+n),
  q=(1+fast)/(2+n). Multiply p's odds by 2^(fast−q). Report mean
  squared probability error by date, equal mean over represented
  development dates, April separately. Saving = history minus updated.
  Verify 134 original and 15 first, development .288243 → .281800 and
  April .074380 → .050930 within .000001 on the latter or investigate.

## Change one measurement

Use [#2647](../nose-axis/frame.py) default put_right with
[stays.csv](../nose-axis/stays.csv) SHA-256
`3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82`.
On [from_s,to_s) with drifts=1 or off ≥20, multiply A acceleration
by the transpose of the listed three-row basis. Pitch is arcsine of
the first component divided by vector norm, clipped to [−1,1] before
arcsine. Else use published pitch. Retain all other inputs. Rebuild
the grid and all stages. Verify 121 and .001939 within .000001 on
the unstepped grid. Print first decisions with flags, crossing ticks,
probabilities, B minimum P and pre-cue D change (−45 to −25).
Compare four fits crossing published/revised selection with published/
revised pitch in distance at those same minutes. Refit after deleting
each development date. Separately exclude a minute before taking first
if a changed stay starts or ends inside B (−25.9,0] or A (t−.9,t],
where t is the floored native −5 sample. This avoids averaging across
an artificial jump. Also refit after blocking 078/090, 119/091 and
090/091 training links.

## What could this study detect?

Enumerate all distinct circular shifts of fast flags per A in time
order, including no shift. Cross them within development, then April
alone with training fixed. Refit q. Count savings ≥ observed minus
1e−14. If fewer than 20 distinct assignments exist, no outcomes
could beat 95% of shifts at a one-sided .05 level. Even four favorable
independent date signs give 1/16. Repeat without each date. Compare
with always staying. No estimate of biological power or absence of
response follows. Retain #1798's minimum support of 30 development
decisions, eight per pace, three mixed dates and six distinct departures
on at least two dates. Below that, inconclusive regardless of saving.
Report the .005 saving target as context only. A single changed row
settles instability of membership. No search for new cutoffs.

Run with Python 3.12, NumPy 2.4.6 and SciPy 1.17.1 and the same external
directory as [#1798](../README.md#pace-before-tilt). Check first decisions
and scores with the separate Decimal reader and an independent projection.

```sh
python3 -I experiments/pace-before-tilt/posture.py "$D"
python3 -I experiments/pace-before-tilt/check_posture.py "$D"
```
