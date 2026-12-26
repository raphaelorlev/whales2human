# T-1229 · When one tag's click run ends, does the other's end sooner?

**Perhaps by about a minute, and we do not count it as shown.** Two sperm whales hunt at depth
and one tag's list of usual clicks breaks off. On seven dates the other run ended 1.3 minutes sooner
than it did with the companion's clock moved. That passed the rule we had written down (p = .038).
These are gaps in listed detections. We have no continuous audio check for either whale.

**Part of that gain is our own doing.** Whales often begin a dive together. So one run tends to end late in the other's
dive, where our forecast runs too long. With the clock moved the stop falls earlier in the dive, where it does not.
We shuffled each whale's own dives over its real dive starts, so that nobody could respond, and the test still showed
0.5 minutes. Two fairer comparisons leave 0.7 to 1.2 minutes, which could be chance (p = .08 to .15).

*Added 2026-12-24:* [four whales of another sea](companion-done.md) also ended a hunt sooner once a near companion had finished, by 1.4 minutes in the band below (p = .004), 0.5 to 1.1 with stricter chances. The band was not special there, and there was no sound.

**There is a lead for new recordings.** The gain sits in dives the two whales began 3 to 15 minutes apart. There the listener
ended almost 6 minutes sooner than in its other dives. Closer or further apart we see nothing. We found this split after the score, in 12 cases,
and whales that like to come up together would do the same without listening for a silence.

*Added 2026-12-24:* [three more pairs](three-more-pairs.md) with this band named in advance ended a hunt 2.6 minutes sooner (p = .038), in five cases. Leave out one case and p runs from .03 to .12. No whale stopped within seven minutes of the silence.

**Follow-up.** [Silence or a shared schedule?](silence-or-schedule.md) scored the 3 to 15 minute band before and after the stop, with one new date. Unclear. Some dive starts in the click table may be the other whale's clicks, and the answer depends on them.
[Does a whale wait at the surface?](../failed/companion-wait.md) No. Its stay is not longer while the companion still clicks below.

@gulldan with Claude · [plan and definitions](../../experiments/companion-stop/plan.md)
· [first commit, before any score](https://github.com/gulldan/whales2human/commit/501328b834e310cae4205494d6cbaaa953444ef5)
· [full output](../../experiments/companion-stop/output.txt).
Exploratory. Every date had been used in this repository before.

## The bet

A hunting whale clicks about twice a second, and a whale in range can hear those clicks end.
[#180](../failed/gulf-click-clock.md) had looked at three such moments. Check D3 of
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) looked at the next two minutes only
and had 19 cases where it needed 20. We asked about the whole rest of the hunt.

A stop is the last listed usual click of a companion's hunting run, at 100 m or deeper, with the next listed usual click at least 480 seconds later.
Both endpoints depend on detections. S429C cannot verify continuous recording or annotation.
[T-2438](../../experiments/click-gaps/README.md#what-the-missing-dives-do-to-merged-results) found three dives missing from the lists.
Filling those with simulated clicks changed −1.27 to −1.20 minutes. That check cannot establish silence.
The listener is the other tagged whale, at least five minutes into its own hunting dive, deep and not climbing.
We forecast how long its dive will last from its earlier dives and one average dive of 44 whales tagged alone.
Then we ask if the real end comes sooner.

## What happened

Minutes from the forecast end of the dive to the real one. Negative means sooner.

| Date | Cases | True clock | Moved clocks | Difference | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2002-09-11 Gulf of Mexico | 8 | −0.8 | +3.5 | −4.3 | .056 |
| 2014-04-29 Dominica | 6 | +0.7 | +1.5 | −0.8 | .37 |
| 2015-03-02 Dominica | 3 | −3.2 | −0.9 | −2.3 | .055 |
| 2015-03-19 Dominica | 10 | +0.2 | −0.2 | +0.5 | .64 |
| 2015-04-01 Dominica | 5 | +0.2 | −0.5 | +0.7 | .75 |
| 2018-05-20 Dominica | 5 | −2.4 | +0.6 | −2.9 | .023 |
| 2021-08-03 Azores | 6 | −2.1 | −2.4 | +0.2 | .56 |
| **Mean of these seven, which decide** | **43** | **−1.0** | **+0.2** | **−1.3** | **.038** |
| 2010-08-10 Azores, clock known to a minute | 5 | +0.3 | −0.9 | +1.2 | .73 |
| 2010-08-16 Azores, clock known to a minute | 7 | −1.5 | −1.5 | 0.0 | .49 |

| Step of the [frozen rule](../../experiments/companion-stop/plan.md#decision) | Result | |
| --- | --- | --- |
| Sooner on measured clocks, p ≤ .05 | −1.3 min, p = .038 | passed |
| The three dates D3 did not score lean the same way | −1.0 min, p = .17 | passed |
| Dives begun three minutes apart, p ≤ .10 | −1.6 min, p = .025 | passed |
| Sooner without any one date | −0.8 to −1.6 min | passed |

By the plan this reads "supported on reused recordings". We hold it lower than that, for the reasons below.
**The second step was weaker than it looks.** 2002-09-11 sits in both sets, and it carries that step alone.
The two dates that only that step adds show nothing.

## Trying to break the answer

Everything here was [chosen after the score](../../experiments/companion-stop/checks.py).

- **Shuffled dives, corrected 2026-12-25.** The original shuffle could place the end of one hunt after the next start.
  The [corrected shuffle](../../experiments/companion-stop/review.md#results) keeps every start and at least 480 seconds between runs.
  The gap against shuffled dives is now 0.72 minutes (p = .124), previously 0.83 (.101). With starts at least three minutes
  apart it is 0.83 (.171), previously 1.10 (.125). In 2,000 such worlds, the original clock test gave p ≤ .05 in 11.8%,
  passed all four steps in 8.5% and did as well as the real effect in 9.8%. The original rates were 7.5%, 4.1% and 5.6%.
  [T-2477](companion-done.md#does-the-fault-reach-merged-results) separately tried each whale's shortest observed rest.
- **Where the tilt comes from.** With the clock moved, listeners up to 25 minutes into a dive outlast the forecast by 0.8 minutes, and those
  past 35 minutes fall 1.6 short of it. The late ones are 23% of the real cases and 7% of the moved ones.
- **Same whale, same minute.** No clocks moved. We take all dives of the listener that were still going at the minute
  the companion stopped, and ask if the one with the stop ended sooner than the others. It did, by 1.2 minutes (p = .08, 40 cases), and by 1.0
  with each dive set against its own forecast (p = .15). With the two nominal clocks added, 1.0 and 0.7 (p = .10 and .20).
  The version with forecasts finds a planted reaction in 39% of trials if one listener in ten follows, 70% for two in ten and 90% for three.
  **So a strong habit of following is unlikely, a weak one stays possible.**
  Our first version wrongly left out three cases and gave 1.0 and 0.7 minutes (p = .12 and .23).
  "All dives" here means only those that pass the exclusions for cases, such as doubtful clicks and air-gun hours. With every complete dive still going, the
  [maintainer's recount](https://github.com/DenisSergeevitch/whales2human/pull/1229#pullrequestreview-6457760304) gives 0.8 minutes (p = .17), and 4.7 (p = .005) for the lead below.
- **No rush to stop.** In 3 of 36 cases the listener's run ended within 130 seconds of the companion's last listed click. The listeners' other dives predict 4.6 such cases.
  The plan's side count looks better, 12% against 3% with moved clocks (p = .02), because real stops come later in the dive.
- **Another moment gives as much.** When the companion *begins* a dive, the listener goes on 1.5 minutes longer than with moved clocks.
  A gap of this size needs no silence.
- **A few dives carry it.** In 23 of 43 cases the listener's run ended sooner than forecast, no more than with moved clocks.
  With each case capped at five minutes p is .059. Without 2002-09-11 it is .14. Taking out one case lifts it above .05 for 9 of the 43.
- **How we count.** Other weights, a gap of 5 or 12 minutes, starting ten minutes into the dive or a minute of error in the 2002 clocks
  give p from .022 to .048. An average dive over whales and not over dives gives .060, every case weighing the same .059.
  Letting moved clocks with one or two cases in gives .090. Keeping only those with nearly the true number of cases gives .003.
  All nine dates together give .072.
- **Recount.** A second agent wrote its own [program](../../experiments/companion-stop/recount.py) from the plan, without seeing our code or numbers. It finds
  the same 43 cases, the same score on every date and p = .040. It also found the tilt described above.
- **One whale on both lists.** A companion's list could hold the listener's own clicks. On the dates without shared-click clocks we find at most
  5 matching runs at one offset, against 11 to 542 where it does happen. Where it happens, we left out a minute on either side.
- **Slips in the frozen plan.** They change no number. The clocks of tags a, b and c on 2015-03-19 come from codas both tags recorded, not from shared clicks.
  Nine codas on a and c and four on b and c in [S19A](../../SOURCES.md#s19a-retagged-deployment) give the same offsets to 0.01 s. Four of the five cases labelled "beside a doubtful click" are in fact
  on the wrong side of the clock jump that day. The forecast error runs from −0.78 to +0.24 minutes over all minutes of the dive, and the plan quotes nine of them.

## The lead

| The two dives began | Against the listener's other dives | p | Against shuffled dives | p |
| --- | ---: | ---: | ---: | ---: |
| under 3 minutes apart | +0.5 min, 12 cases | .68 | −0.4 min, 13 cases | .37 |
| **3 to 15 minutes apart** | **−5.7 min, 12 cases** | **.003** | **−3.4 min, 13 cases** | **.018** |
| 15 minutes apart or more | −0.1 min, 16 cases | .46 | −0.4 min, 17 cases | .37 |

Seven of the 12 stops in the middle row occurred on the shortest eligible dive at that age.
The 12 stops span 11 listener dives. [Drawing once per dive](../../experiments/companion-stop/review.md#which-stops-share-a-dive)
gives 2.69 by chance (exact p = .00610), against 2.9 (.010) when treating stops independently.
*Added 2026-12-26:* that draw still treats two dives of one day as separate. If they may depend on each other in any way, p can be as large as .0269 ([bound](../../experiments/hunt-dependence/plan.md)).
Across all bands it is 13 of 40 stops on 38 dives, against 10.03 (.18048).
No single date carries the row, and borders anywhere from 1 to 5 and from 10 to 20 minutes leave 2 to 6 minutes.
The companion's own dive was of its usual length.

It is a lead and no more. The border at 3 minutes was in the plan, the one at 15 was not. With three rows to choose from,
8.5% of the shuffled worlds have one that does as well. With the planned border alone, dives begun 3 minutes apart or more give 2.9 minutes
against the listener's other dives (p = .01) and 1.6 against shuffled ones (p = .04). Here one case is enough to include a date.
Requiring three omits 2015-03-02 and leaves 0.83 minutes.

One guess would fit. A whale that went down a little later may cut its dive short to be at the surface with its companion. If they went down together there
is nothing to cut, and after 15 minutes the gap is too wide. Whether it goes by the silence, by codas or by habit, this table cannot tell.

## What this does not say

- Nothing about shared prey. Both whales may leave a patch when it is spent.
- Nothing about Norway. On the 2019 pairs whales click almost up to the surface, so there was little opportunity to test gaps at depth.
- Nothing about whether the listener heard the stop. We know sound passed between the whales on each of the seven deciding dates, not at that moment.
- The 2002 clocks are a [fit made after its own accuracy test had failed](../failed/gulf-tag-depth-clock.md). It still puts each tag's depth within
  2–4 m on the half of the day it was not fitted to.
- The next listed usual click is needed to identify an internal gap. A stop cannot be known in real time from this list.

## What would settle it

See the [movement and hunting guide](listener-summary.md#what-would-settle-it).

New paired tags on one measured clock. Score each listener against its own other dives at the same minute, not against moved clocks.
With its starts held fixed, compare whole schedules that fit. On 2002-09-11, 8.6 of the 9.1 minutes came from dives too long for the time before its next start ([check](../../experiments/hunt-reference/README.md)).
Name dives begun 3 to 15 minutes apart in advance and keep the others as the control. The original planning estimate of 10 to 35 new dates used the unrestricted shuffle. With [schedules that fit](../../experiments/hunt-design/README.md), the rule set before the runs recommends no count of usable dates for a 2.6-minute shift. Ten fall short and 35 do not reliably reach 80%.
More tests on these ten dates will not help.

Data: [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques and colleagues, no licence stated, read for local
analysis, no rows included. The clocks come from @lazarevtill's [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#996](../failed/gulf-tag-depth-clock.md) and [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins).
