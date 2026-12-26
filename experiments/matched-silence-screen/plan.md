# Does screening just one side make the companion look predictive?

26 December 2026 · @ivan-magda with OpenAI Codex · Exploratory audit of [partner silence](../../theories/failed/partner-silence.md) under the [movement and hunting guide](../../theories/current/listener-summary.md).

Closest is @solucas1's [#1274](https://github.com/DenisSergeevitch/whales2human/pull/1274) (42/110 versus 40.42, equal dates +.038) on **all the same 13 S429C dates** below. If shared trains prolong B's apparent bouts at comparison times, applying the cue's shared-train veto there too should raise expected endings and remove at least half the positive excess on fixed cues, whereas a timing association independent of this imbalance should persist.

The [plan](../partner-silence-plan.md) excludes doubtful cues. The [code](../partner_silence.py) never inspects shared trains at matched times. The published no-screen check removes the cue veto, changing the focal cases. This audit instead changes the controls. [#3149](https://github.com/DenisSergeevitch/whales2human/pull/3149) asks about deleting individual clicks in a different 30 s test. Here no clicks are deleted. We read the earlier results including the favourable six-date subset, inspected code and checked the source digest. No new outcome calculations yet. We can measure the contribution of control selection to that published contrast. We cannot assess absence of response or pass a listener check, so no power claim, new recording or reservation.

## Replay exactly

Use Tiago A. Marques and the original DTAG field and annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, supplement f35af43, local analysis only, SHA-256 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2. Use all listed times per tag sorted and deduplicated (first depth, absolute). Add these seconds from #1274 to sss, with swYY_DDD giving deployment year and day of year. All views including across midnight stay with their deployment group. Only this file is used. S300T is an alias, some Dominica tags overlap S01/S06/S19A and Norway overlaps S148M/S160W. No independent dates, no fit except the date-held-out diagnostic below. No other tags (including the same whale twice on 19_248) or uncertain clocks added.

| sw | tag offsets (s) | published analysis |
|---|---|---|
|03_253|a 0, b 582.55, c 2363.7|counted|
|05_199|a 0, b 5848, c 13885|counted, exposed date|
|14_119|a 0, b 1870.17|below floor|
|15_061|b 0, c 3833.84|below floor|
|15_078|a 0, b 1224.22, c 2466.84, d 3053.39|counted|
|15_090|a 0, b 1449.8|counted|
|15_091|a 0, b 2011.47|counted|
|17_182|a 0, b 1285.2|counted, exposed date|
|17_186|a 0, b 21907|counted, exposed date|
|18_140|a 0, b 2093.46|counted|
|19_241|a 0, b 4230|counted, exposed date|
|19_259|a 0, b 3804|below floor|
|21_215|a 0, b 13570.05|counted|

For each ordered tag pair A to B on a date, split both lists at gaps ≥180 s. After each nonfinal A bout spanning ≥600 s issue at t = last click +180 s. B must have a click in [t−60,t], a bout containing that latest click started ≥120 s ago and a last record time ≥t+780. Score one if that bout's final click is ≤t+600, **including endings at or before t** for fidelity. Records run from first through last mark. This is retrospective selection, including A's later resumption and B follow-up.

Veto a cue with any shared start on A in (t−780,t]. As in #1274, at each A click try the first B click at or after it and six indices either side. Require absolute start difference <1.5 s and four successive interclick gaps each differing by <.003 s. Retain the original full-list detector here even if the verifying clicks extend beyond the window. At exactly the same elapsed B age in each other B bout, use the same B recency, bout membership, coverage and outcome. Require this time u strictly inside A's record and no A cue (before B or shared filters) in (u−600,u]. Require ≥2 matches per cue and ≥3 cues per date.

## Change one rule

Apply the same shared-start veto at u. Flagged control uses can recur for other cues. Keep ≥2 remaining controls and ≥3 retained cues per date. Print all dates, losses at each gate and the individual cue comparisons with numbers of controls and endings. Verify the published total and equal-date excess rounded as above or stop to reconcile. Take cue outcome minus mean control outcome, average over cues within date then equally over dates. Report original, original **on the retained cues**, and screened on those same cues. Difference of the last two isolates selection of controls. Subtracting the first two separately shows cue/date attrition. A random removal of the same number per cue without regard to shared starts has exactly the original control mean in expectation by symmetry.

Call the predicted attenuation supported here if retained original excess is positive and screened excess at most half of it, also after dropping each date in turn. Fail if above half in the full comparison. Otherwise inconclusive (also if fewer than two dates or no positive original on common support). Give the whole omit-one range and show the four-exposed-date exclusion separately. Compare the original one-sided exact whole-date sign flips (include ties within 1e-12) as sensitivity only. Keep the original verdict.

Challenge the interpretation on the same rows. Split excess additively into B final click ≤ decision and strictly later through +600 s, doing this for controls too. Count how many vetoed controls would escape if both fifth clicks had to arrive by u (prefix lists including u). Recompute the screened comparison under that prefix rule with both floors. Replay #1274's unchanged forecast on original and screened panels as a secondary check (including their matched histories). Hold out entire dates, compare mean squared probability error at real cues with and without the cue, and show dates improved. Use [forecast](../partner_silence.py) unchanged at e41bc5a5: intercept, age/1200 and its square, latest depth/500, change since latest click at or before 180 s ago /200 (first if none), missing features zero, optionally cue indicator. Each date has equal mass, equally split across sets, half per cue and half over its controls. Training weights normalized to mean one, logistic ridge 1 except intercept, Newton from zero up to 50 steps or max absolute step <1e-10.

Use `python3 -I experiments/matched-silence-screen/audit.py PATH_TO_CLALL`. Check decisive control counts independently by scanning the original time lists around comparison times and reconstructing outcomes from gaps. No waveform, calibrated travel time, tag attachment, detection completeness or clock error bounds are supplied here. Agreement could reflect echoes or chance. Neither tag establishes who clicked or when a cue reached B. This tests annotated timing only.

## Follow-up after the primary score, 26 December 2026

The first attempt stopped before scoring because the baseline selector requested screen flags before they existed. Building the original panel directly fixed it without changing the rule. The completed replay gave +.05418 before and +.05512 after on common cues. Four endings were already past, including the example on day 186. The screened cue forecast improved seven dates but lost on average, with a large miss on 05_199.

**Post hoc diagnostics only.** Keep the original and screened sets fixed. Replace each binary target, including training controls, by 1 only for a last click strictly after the decision through +600 s. Refit both forecasts exactly as above. Show error differences when each evaluation date is omitted from averaging (no refit for this influence calculation). For the four already-ended cases report seconds from B's final click to t and the sign under moving the entire A timeline ±1 s relative to B on fixed cases. This is a clock stress, not an uncertainty bound or a re-selection of moments. Verify the example against the published locator. These checks cannot change the primary verdict.
