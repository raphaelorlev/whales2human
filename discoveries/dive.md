# W02 · Five clicks and a long dive

**The first five clicks gave a useful clue to how long the caller would stay down.** That clue might be available to another whale. We have yet to show that a listener uses it.

For each of 45 excursions off Dominica, take the first eligible call assigned to the whale wearing the tag. When its fifth click arrived, the tag had to be deeper than 10 m. Start the clock there. A return means spending five continuous seconds at 10 m or shallower.

| First to fifth click | Away at least 20 min | Back sooner | Median time to return |
| --- | ---: | ---: | ---: |
| Under 0.5 s | **19** | 1 | 46.1 min |
| At least 0.5 s | **2** | 23 | 2.3 min |

## The five trips that matter most

A simple forecast gets **42 of 45** right. Exchanging fast and slow labels among excursions recorded by the same instrument gives **26.24** correct on average. The calls come from 12 instruments over seven dates. Five dates have a nonzero advantage over the exchange baseline. All five favor the sound forecast. Flipping the five nonzero whole-date effects gives one equally favorable arrangement in 32. The [equal-date sensitivity](dive-equal-date.md) reports the all-date raw count (4 of 128, reduced 1/32) and equal-date weighting; it is exploratory and adds no encounter.

A second forecast asks only whether the tag was already descending at least 0.9 m/s before the call. It gets **43 of 45** right. Both forecasts were right on 40 trips. Their five disagreements all come from two days.

| Date | Sound alone right | Movement alone right | Rows in the dialogue CSV |
| --- | ---: | ---: | --- |
| 2 March 2015 | 1 | 2 | 232, 514, 1197 |
| 31 March 2015 | 1 | 1 | 2472, 2552 |

These are the trips a critic should examine first. A large raw association leaves little information about whether the sound adds anything once the animal's motion is known. A [later recount](dive-redundancy.md) (T-224, [PR #224](https://github.com/DenisSergeevitch/whales2human/pull/224)) adds the joint table of these same decisions.

A [measurement check](dive-measurement.md) found likely second views of
both March 31 calls from neighboring start times. The opening closer to
the sound cutoff measured 507.15 and 511.19 ms. Both views gave the same
forecast. Shifting the pressure clock by up to ten samples in either
direction kept all nine decisions on sw061b and three on sw090b. In row
1197, any four of the five clicks span more than 500 ms. A single misplaced
mark cannot explain the sound miss. [Exchanging two pairs of marks](dive-overlap.md)
can produce a tie. Pulse spacing favors the original grouping and the
target audio remains unverified.

<a id="later-dates-held-test"></a>

## Later dates (sensitivity check)

**Weakened. Earlier movement matches or beats the rule.** We applied the same rule unchanged to tags from dates that were not used to choose it. Before any later trip was computed, the selection code was checked on the development tags. It reproduced every count above, and 44 of the 45 manifest rows with identical decisions.

| First to fifth click | Away at least 20 min | Back sooner |
| --- | ---: | ---: |
| Under 0.5 s | **9** | 0 |
| At least 0.5 s | **4** | 5 |

**Fast openings still went with long stays, 9 of 9.** But four of nine slower openings did too. The sound forecast was right on **14 of 18** trips (77.8 %). The planned minimum was 80 %. The other two criteria passed: a difference of 0.56 in the share away, against at least 0.50, and a one-sided Fisher p of 0.015. Earlier descent at 0.9 m/s or faster was right on **16 of 18**.

Read the verdict with these numbers (post hoc, added after review in [#876](https://github.com/DenisSergeevitch/whales2human/pull/876)):

- **Uncertainty.** 14 of 18 has a 95 % Clopper–Pearson interval of 52–94 %. The difference of +0.56 has a Newcombe 95 % interval of +0.14 to +0.81. Both intervals count the two shared 1 April descents (below) as four independent trips. Resampling whole dates, accuracy reached 80 % in 43 % of replicates. Held and weakened are within noise of each other.
- **Baseline.** Always predicting "away" scores 13 of 18 (11 of 14 on the dialogue dates). The sound beats it by one trip.
- **Movement.** Every trip back within 20 minutes began while the caller was rising (vertical speed −1.05 m/s or lower). Every trip away began while it was sinking (+0.82 m/s or higher). So the sign of earlier speed separates all 18 trips: any cutoff above −1.05 and up to +0.82 m/s gets them all right. That cutoff is post hoc; the planned 0.9 m/s rule gets 16 of 18, and two pairs of the 18 are shared descents. Among trips descending at 0.9 m/s or more, fast openings were followed by a long stay 7 of 7 times and slower ones 4 of 4, so tempo added nothing there. The planned readout on trips not descending gives fast 2 of 2 away against slower 0 of 5 (2 of 2 against 0 of 3 on the dialogue dates, p 0.10). Both of those fast trips were still sinking, at 0.86 and 0.82 m/s, and all five slower ones were rising, so the readout cannot separate tempo from movement. Movement matches or beats the rule on these dates. On the six trips where they disagree, movement was right four times (exact McNemar p 0.69).
- **1 April 2015.** This date supplies 7 of the 18 trips. Two pairs of them, one trip by each tagged whale, are the same descents (fifth clicks 13 s and 49 s apart on a common clock). Counting each shared descent once gives 12 of 16 (75 %, Clopper–Pearson 48–93 %), p 0.029, still weakened. Without 1 April, the pooled trips give 7 of 11, p 0.21, which the plan's thresholds call failed.

**Why step 1 is a sensitivity check, not a held test.** The plan called the six later dialogue dates a held test. The [date rules](../experiments/README.md#which-recordings-count) say these dates have already been scored (by F04) and cannot provide another unseen test. The owner had also looked at some of them before the plan, in two local studies that the plan lists. Branch `partner-departure-calls` timed codas against deep-dive onsets on four tag pairs, including 091a/b (1 April 2015). Branch `companion-own-state` related the wearer's coda rhythm to its own and its partner's descent on tag pairs with aligned clocks (of the later tags, 091a/b), and other voices' rhythm to the wearer's descent on tags including 100a/b and 133a. Neither computed the opening span against time to return. Both looked at how codas relate to diving on these tags. Step 1 is therefore a check, planned in advance, on already-scored dates. sw103a (12 April 2016) is the only date outside that list. Earlier studies used it only for other outcomes. On its own it is insufficient: four slower trips, sound 2 of 4, movement 4 of 4. The pooled verdict, weakened, stays the headline.

The test ran in two steps. The six later dialogue dates (1 April 2015 to 13 May 2016) gave 14 trips on five dates: 9 of 9 against 2 of 5, sound 12 of 14, p 0.027. That first step met the plan's criteria. An addendum, written after that first result and before any sw103a trip was computed, then added sw103a (12 April 2016), which is in the [retagged table](../SOURCES.md#s19a-retagged-deployment) but not in the dialogue CSV. Its four trips were all slower openings. Two of them were made while the whale was already descending at 1.2–1.3 m/s, and both were followed by dives of about 45 minutes. The sound got those wrong and movement got them right. The addendum's rule was to report the pooled verdict, so the result is **weakened**, not held.

The two trips the sound won against the 0.9 m/s movement rule had descent speeds of 0.86 and 0.82 m/s, just under that cutoff. On the first 14 trips, a speed cutoff from 0.5 to 0.8 m/s gets all of them right (post hoc). Pooled with the 45 development trips, fast openings were followed by a long stay 28 of 29 times and slower ones 6 of 34 (63 trips; 28 of 29 against 4 of 30 with step 1 only). The one fast opening made at a descent below 0.5 m/s was followed by a quick return. So the later dates add no sign that the opening carries information beyond the caller's movement. Open PRs reach the same rival on the development trips: [#211](https://github.com/DenisSergeevitch/whales2human/pull/211), [#224](https://github.com/DenisSergeevitch/whales2human/pull/224) and [#356](https://github.com/DenisSergeevitch/whales2human/pull/356) weigh the opening against descent on the development trips.

**Callers, selection and sensors** (post hoc, after review in #876). None of these changes a pooled count.

- *sw103a callers.* The first selected sw103a call, S19A line 3092, has a median pulse interval of 1.62 ms, against 3.05 ms for the wearer's codas. Line 3093 has 1.66 ms. Both may belong to another whale. The next wearer row with a matching interval, line 3096 (3.07 ms), gives the same slower opening and quick return. Line 3189 starts 10.8 ms before a Whale 2 row (line 3190, 2.98 ms) with a similar rhythm, and S19A pairs the two as overlapping. The same coda may be credited twice, and the 1 ms click screen does not catch it. The next wearer coda, line 3191, is also slower and also followed by a long dive.
- *Selection.* The frozen rule as first written, the amended one and a run without screens select the same excursions with the same decisions. As written and without screens, two of them start at a different coda (dialogue rows 2620 and 2813 instead of 2622 and 2815). Combining no substitution with the amended 1 ms screen, which the PR had not run, drops two slower trips (dialogue rows 2622 and 2815). Step 1 then fails (12 trips, 9 of 9 against 2 of 3, p 0.25), while the pooled result stays weakened (16 trips, 12 right, p 0.063). The step 1 pass depended on implementation choices.
- *sw134a pressure.* After about three hours of readings within 2 m of the surface, the raw pressure jumps to an impossible 2,145 m in two bursts near 25,080 and 25,094 s. Under the planned rule these bursts set the end of the attachment window (25,155 s instead of 13,875 s). The one sw134a trip, at 34 m, has its outcome window end at 1,528 s, so nothing changes. A spike like this could, however, extend the window on another tag.

[Plan](../experiments/w02-later-plan.md) · [replay](../experiments/README.md#w02-on-the-later-dates) · @aklto · [#876](https://github.com/DenisSergeevitch/whales2human/pull/876).

The [record-end check](dive-right-edge.md) found no additional annotated wearer forecasts after dropping the fixed 1,205-second follow-up gate on the development tags.

An exploratory check [at every deep coda](../theories/failed/w02-every-coda.md), not just the first per excursion, found no gain from the opening, fitted on the development dates, over a movement model on the later dates (200 codas, 20 excursions, −0.026 nats, interval −0.077 to +0.014). It is exploratory because #876's return times had already fixed most of those outcomes. The sign of earlier vertical speed separated all of them: every away coda was made while sinking and every return while rising (counted post hoc).

## How we read the tag

- Use the development dates and usable tag-wearer assignments with at least five clicks. Exclude ambiguous duplicate assignments and conflicting click times. An excursion runs between sustained visits to the shallow band. Require at least 20 minutes plus five seconds of future coverage.
- **Which calls are left out, spelled out later.** The line above does not say how. The [plan of #876](../experiments/w02-later-plan.md#amendments-before-scoring-the-later-dates-fixed-on-development-tags-only) worked the rules out from the published list:
  - A call credited to the tag wearer on two tags of one date is left out on both. If the other tag credits its copy to another whale, the call stays. The copies have the same number of clicks, their first four gaps agree within 3 ms, and their times agree within 2 s once the offset between the two tag clocks is removed.
  - A call is left out if one of its clicks lies within 1 ms of a click in another row of the same tag.
  - The next eligible call of the same excursion then takes its place.

  These rules return 45 excursions with 19 of 20 and 2 of 25 away, sound right on 42 and movement on 43. One excursion, at the start of sw085a, begins at row 1550 instead of the published 1553, with the same opening and outcome. The reason is not known. Without the rules, a [rebuild from the text](../experiments/from-words/README.md) found 51 excursions.
- Use the trailing median of five 10 Hz pressure samples. Estimate descent speed from the change between six seconds and one second before the first click. Pressure increases with depth.
- The [event manifest](../experiments/dive-events.csv) fixes the 45 selected calls. Row numbers include the header as row one. The [replay](../experiments/README.md#dive-forecasts) reconstructs all three decisions on these rows. It leaves the original call selection fixed.

The half-second rule and the 20-minute horizon were specified after earlier explorations of these dates. The longest short trip had 13.43 minutes remaining and the shortest long trip 36.44 minutes. A wide range of cutoffs would separate them. There is no basis for a precise time message. Repeated tags may capture the same exchange, and a tag label can misidentify the caller.

**Caller check.** A later [voice marker audit](../theories/current/voice-marker.md) found that rows 2100 and 2152 (31 March 2015) have a pulse interval closer to another whale's than to the labelled wearer's usual value, in both tag views. This is evidence of a possible caller mismatch, not proof. As a sensitivity analysis, without them the sound forecast is 40/43 and movement 41/43. Eight of the 45 rows could not be checked: six are missing from the IPI table and two come from a tag with too few codas for a signature.

## Hold earlier movement fixed

We reconstructed all 45 decisions from the source files. In an exploratory
[second comparison](../experiments/dive_conditional.py), we exchanged fast
labels within each tag **and** prior descent class. Expected sound hits
rose from 26.24 to **40.80**. Of 80 possible assignments, 32 gave the
observed 42 hits and 48 gave 40.

Only five trips on one tag could change that score. On `sw061b`, rows
232, 459, 514, 800 and 942 fell below the speed threshold. Two openings
were fast. Only row 232 preceded a long absence. Four of ten ways to
place the two fast labels include that trip. The comparison assumes
exchangeable trips within each group. It leaves continuous speed and
shared activity unresolved.

Even with all outcomes visible, the best of 16 binary rules on the two
flags scored 44 against 43 for descent. Removing March 31 erased the gain.
We fitted cell majorities on six dates and tested on the seventh in turn.
Both methods scored 43/45. Movement missed rows 232 and 2472.
The joint rule missed 514 and 2472.

With equal weight per date, the joint probability forecast reduced mean
squared error from 0.03190 to 0.01761. The same 32 assignments matched
that improvement. Removing rows 2100 and 2152 after the
[voice challenge](https://github.com/DenisSergeevitch/whales2human/pull/71)
left both methods at 41/43 and the same 32/80 comparison.

We cannot separate an added effect of sound from prior descent with
these two flags. The [departure check](../theories/failed/fast-departure.md)
starts from all qualifying trips on these tags, including those without a call.

[Sharma et al. dialogue records](../SOURCES.md#s01-dominica-dialogues) · [Jacobs et al. sensor data](../SOURCES.md#s06-depth-and-posture) · [The posture counterexample](../theories/failed/descent-command.md) · [How to test for a listener response](../theories/current/dive-intention.md)

**How many whales?** The 12 tags were worn by **10 whales**, by the wearer names in [S19A](../SOURCES.md#s19a-retagged-deployment). FORK wore three of them (sw078a, sw085a, sw090b, on three of the seven dates) and supplied 16 of the 45 trips; four whales gave one trip each. Six whales had both fast and slower openings. The within-whale evidence comes mainly from two of them: FORK (15 correct against 8.25 expected, exact p 0.001) and PINCHY (9 against 4.56, p 0.008). On 31 March, though, two of PINCHY's trips and two of FORK's are the same dives: on the published clock offset both tags record one exchange (codas 54 s and 6.7 s apart) and both whales then go down. Counted once, PINCHY gives 7 of 7 against 4.14 (p 0.048), and 6 of 6 against 3.33 (p 0.067) without its two disputed rows, which are also PINCHY's; FORK stays at 14 of 14 against 7.57 (p 0.0005). Under the published within-tag exchange, the other eight whales give 18 of 20 against 12.22 (p 0.017), and without ATWOOD as well 11 of 11 against 7.67 (p 0.083). All six whales with both kinds of opening reach their expected count, a chance of about 0.02 if they were independent; JOCASTA, NALGENE and TWEAK alone are at chance level, and the effective sample is small. Earlier descent behaves the same under every grouping, so none of this separates the sound from movement. The planned within-whale null (42 against 25.03) is looser than the within-tag one and adds no control. Its frozen verdict, "spread over whales", overstates the case (corrected after review; the shared dives were found in a second review). This is an exploratory recount by @aklto of the same trips. [Plan, method and counts](../experiments/w02-whale-plan.md) · [replay](../experiments/README.md#w02-by-whale).

[Opening replay and two-row sensitivity](../experiments/source-replay.md) · [#139](https://github.com/DenisSergeevitch/whales2human/pull/139). Excluding the two candidate disputes in #71 leaves sound at 40/43 and movement at 41/43. Caller identity remains uncertain.

[Applying the same rule to another whale's calls](../theories/failed/long-return.md)
gave 30/34 correct for the tag wearer against 32/34 from its own earlier
descent. Twenty-five trips also appear in the caller sample above.

An exploratory [previous excursion below 10 m check](../theories/failed/w02-cycle-memory.md)
used the 41 W02 trips with a complete earlier excursion in the sensor record.
Carrying forward its 20-minute duration class got 25/41 right, against 38/41
for the opening and 39/41 for pre-coda descent. Equal-date opening-minus-
excursion-duration accuracy was +0.233 (`p = 0.125`); removing 31 March left
27/29, 22/29 and 28/29 respectively. The excursion never passed 50 m in
25/41 cases or 300 m in 28/41; all 13 that passed 300 m lasted over 20 minutes.
This same-data reanalysis gives no general inference about last-excursion length
or sound beyond movement/history, and does not change W02 status or the progress
bar ([#1917](https://github.com/DenisSergeevitch/whales2human/pull/1917)).

**Near the surface (2026-12-24, [T-2597](../theories/current/quick-call-at-surface.md)).** This page counts callers deeper than 10 m only. At 10 m or shallower 66 of 396 calls of tagged whales that were not going down start in under 0.5 s too. 46 of the 66 are a long call of another type, `10i`, as [T-1590](../theories/current/surface-opening.md) had shown on fewer calls. No long dive began within five minutes after 57 of them. The counts above do not change ([#2597](https://github.com/DenisSergeevitch/whales2human/pull/2597)).

**In another population (2026-12-25, [T-2871](../theories/failed/gulf-fast-start.md)).** In the Gulf of Mexico a fast opening does not go with the way down. Recorders near the bottom tell up from down by the echo of the click. Of the callers with a readable echo that shows them deep, 5 of 45 fast ones go down and 2 of 15 slower ones. No difference was detected (fast less slower -2 points, 90% limits -20 to +17), and 25 of the 45 come from one encounter. Below 10 m off Dominica it is 98% and 17% ([T-1947](../theories/current/way-down.md)). That the echoes come from the sea surface is likely, but [still open](../theories/current/echo-direction.md#in-the-gulf). How long these whales stay down was not measured. The counts above do not change ([#2871](https://github.com/DenisSergeevitch/whales2human/pull/2871)). [Counted again with the click finder mended](../experiments/gulf-mended/README.md) it is 4 of 46 fast ones and 2 of 15 slower ones, -5 points (-23 to +12), 25 of the 46 from the same encounter ([#3248](https://github.com/DenisSergeevitch/whales2human/pull/3248)).
