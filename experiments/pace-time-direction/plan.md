# Does the earlier pace in the average explain the backward advantage?

26 December 2026 UTC · @ivan-magda with OpenAI Codex · exploratory audit

Closest is @khakhulin's [T-2930](../../theories/failed/forward-pace.md) on the same nine Gulf of Maine deployments below, and if removing the earlier target from the local average leaves more than half the backward advantage on the same cases, that arithmetic overlap cannot be its main explanation.

I have seen the published plan, code, counts, control scores and individual examples. Adding the other hunting track A to predict track B helped more looking backward (+0.656) than forward (−0.355) on 93 two-sided cases. The earlier target enters both forecasts with different weights. I predict removing it will cut this gap by at least half. The rival is that features of the tracks or shared conditions already align with the past. A genuinely useful forward cue should lower forward error beyond B's own pace and local history and outperform a displaced cue. This is a timing audit of a retired forecast, distinct from [#3132](https://github.com/DenisSergeevitch/whales2human/pull/3132)'s file coverage audit and [T-2310](../../discoveries/own-pace.md)'s regressions. See the [listener guide](../../theories/current/listener-summary.md).

## Views and split

Use the same [13 SHA-256 pins](../forward-pace/tables.sha256) at e41bc5a5. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), UNH and JASCO Applied Sciences (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), archive found by @yesetsissenov. Derived directions, pace and pulse peaks by @abarsegov. Citation requested, no warranty, uncertain licence as in ledger. No audio or measurement redistribution. Use all available tracks in each view, already used by T-2310 and T-2930. Table keys below select aeon/PREFIXpace.csv by station_day minus its last eight digits and who/VIEW-peaks.csv by recording and integer whale. Dates are first and last pace file, inclusive.

| View | Prefix | Station | UTC span |
|---|---|---|---|
| 2022 | sides- | aeon1 | 20220202–20230209 |
| 2023 | empty | aeon1-nec | 20230215–20240116 |
| 2024 | last- | aeon1-nec | 20240426–20250409 |
| georges2022 | inner- | aeon2 | 20220222–20221031 |
| georges2023 | sides- | aeon2-ecs | 20230222–20240213 |
| georges2024 | inner- | aeon2-ecs | 20240410–20241112 |
| jordan2023 | inner- | aeon4-job | 20230219–20231020 |
| wilkinson2024 | inner- | aeon5-wib | 20240416–20250224 |
| basin2023 | inner- | aeon3-geb | 20230407–20231027 |

All reused, no training or holdout. Keep sites and directions together by UTC issue date, resample whole Monday weeks. Do not split a three-file observation at midnight. Report any spans crossing a week boundary. Repeated whales, histories, or files may link weeks. No joins to other releases, including #1675, #1681 and #1863.

## Reproduce first

Copy [T-2930](../forward-pace/plan.md) as [implemented](../forward-pace/tracks.py). Use UTC file starts to seconds, no offset within one recorder. Each track's pace is the supplied median interval in seconds from at least 60 steady intervals. Use natural logs. Issue 600 s after file start (four channels at 16 kHz, up to nine minutes by design). Entire index file available. Upstream detection and calibration are retrospective.

* Use decimal peak spacings and angles. In listed order, first peak strictly between 4.3 and 9 ms must have height ≥12 and ≥ twice the second in that band (zero if absent). For each such B reject any other clear track within <0.10 ms in the file. Candidate A must be clear, >0.30 ms away, with no trace either way. A trace is any listed peak <0.12 ms from the other best, height ≥4 and ≥15% of its own best. Require circular mean-bearing separation ≥15° and min(end) minus max(start) ≥60 s. Choose longest overlap then lowest integer A. Both directions allowed.
* Within deployment average all log paces in files starting strictly 600 s to 180 hours earlier, weighting each track equally. Abstain if empty. For mean c and log paces a,b use H = .70b + .30c and Q = H + .20(a − c). Verify forecasts unchanged with future files removed.
* Look separately in each direction at files whose starts are strictly 720 to 5400 s from index start. Stop at the nearest file with a clear spacing <0.10 ms from B. Require exactly one such track there. Report no rows, no clear peaks, no match and ambiguity separately by direction and sign of a − c (zero with positive). No absence means silence. Recheck the parent decision list and stop if 386 issued, 165 forward matches, 93 two-sided or either two-sided gain above (within .0005) fails.
* Use 100 times absolute log error. Gain = error of H minus error of Q. D = mean backward gain minus mean forward gain, equal weight per two-sided issue. Positive D favours looking back. The backward calculation is never a forecast.

## Remove the overlap

1. On each two-sided issue subtract **only the earlier matched row** from history and recompute c,H,Q for both directions. This choice needs no future information. Primary test requires all 93 to retain history. If any fail, report common support only and leave full claim unresolved. Compare corrected D with half original D on identical cases. Also bound the absolute possible change from these mean shifts by averaging 80 times absolute change in c (each error changes by at most 100 times its weight times that change, twice for two directions).
2. Repeat excluding the entire earlier matched file, then excluding **all** files starting ≤5400 s earlier from history. Compare each with original on its supported subset. For the latter rule report all forward scores regardless of earlier match and repeat two-sided comparison requiring absolute difference in earlier and later lags ≤60 s, the parent's timing allowance. This checks unequal time horizons without choosing new matches. Show abstentions. For this old-history rule compare a decoy on supported cases. Replace a − c with that of the latest issued old-history case at least 24 h earlier in the deployment, lowest B number on ties, regardless of its follow-up. Keep B and c fixed. Report on common cases only.
3. For primary D and change show 95% percentile intervals from 10,000 resamples of as many two-sided issue weeks as observed, in ascending order with replacement, NumPy default_rng(2930), linear quantiles. Treat as descriptive. Give date means, leave each date and deployment out in turn, and show directions that win, tie (within 1e−10 points) and lose, with source row locators for misses. Call the finite half-gap decision fragile if omitting any date or deployment reverses it. A directional population difference stays unresolved if the corrected D interval includes zero.

## What could this study detect?

This can settle exactly how much literal reuse changes a published comparison. There are zero unused groups and no inference about an absent response or new progress check. Directions and pulse spacings distinguish tracks independently of a pace match, but peak alternatives, echoes, travel times, filtering, dropout, full-file selection, identity and receipt remain unverified. No measured movement or path bounds, so abstain on hearing and action order. A drift already underway can persist. Next seek independently localized continuous tracks with pre-cue movement and verified arrival.

From repository root run `python3 -IB experiments/pace-time-direction/score.py` and `python3 -IB experiments/pace-time-direction/check.py`. Independently reconstruct the two-sided links and primary gains from source tables. Publish aggregate errors, exclusions and a compact audit by row number.
