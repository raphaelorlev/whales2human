# Can a simulated pause remove its own evidence?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit of T-2038

Closest is [#2773](../slow-listeners/power.py) on exactly the same Northeast Channel AMAR511 and AMAR370 recordings as our test, where a fall in recovery on identical simulated silences **only when reapplying the 30-click minimum** would distinguish selection against pauses from an insensitive activity score on fixed directions.

[The finding](../../discoveries/slow-click-listeners.md) asks if a male's first slow click predicts less hunting activity in another direction in the next minute. [#3045](../recheck-slow-listener-prefix/README.md) counts directions eligible *before* onset in a different sample. Here, even a direction with little earlier evidence can qualify later. We ask if it would qualify over the **whole** recording had it fallen silent. [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) studies 15-second continuations, [#3105](https://github.com/DenisSergeevitch/whales2human/pull/3105) clustering after a series. Neither estimates how many planted responses survive selection.

## Reused input

Use the [six SHA-256 pins](inputs.sha256) from [T-2748](../slow-two-ways/plan.md#data), each row below covering its recordings, bouts and listener views from [T-2038](../slow-listeners/slow.py), revision af56e2bf0. Stop on a mismatch, duplicate recording key or missing parent. [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences (2025), [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12), found by @yesetsissenov, derivatives by @abarsegov with Claude Code. No explicit source licence. Publish only code and summaries.

| Season / recorder | UTC recording dates, inclusive | Use |
| --- | --- | --- |
| 2022 AMAR511 | 9 Jan 2022 to 9 Feb 2023 | pooled audit |
| 2024 AMAR370 | 9 Apr 2024 to 15 Apr 2025 | pooled audit |

No training or unused dates. Exclude all of AMAR700. Same audio as earlier studies including T-2827 where covered, same site and possibly returning individuals. Keep all views together by recording start, group by UTC week (days since 1970-01-01 divided by seven, rounded down). No partial dates admitted. Read prior outcomes including #2773's 90.5% shift recovery, guides, code, headers, ledger, open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062) before planning. No individual outcomes read for this audit. No new requests.

## Reconstruct the simulation

Follow the [#2773 shift design](../slow-listeners/power.py), including its inclusive 90 s rule. Report disagreement with [slow.py](../slow-listeners/slow.py)'s strict version. In season order above, recording name order, then ascending onset, retain each published bout beginning at least 60 s from either edge and at least 90 s after the immediately preceding listed beginning if any. One case per CSV listener row in file order per retained onset, omit caller rows. Report empty starts. Use the full recorded duration from second zero. Stop if the windows do not fit.

A is a retrospectively identified series of at least five slow clicks. B is a published direction from detections over 15° away from every bout direction, collected within 6° of a selected centre. The detector needs at least 30 clicks and 20 successive intervals strictly between 0.25 and 1.6 seconds. Hold all bearings and assignments fixed. This can only check the count requirement. No way here to redo angular competition, resolve echoes or measure masking. The four 16 kHz channels share a clock. Begin times to 0.01 s refer to the recorder, no offset added. Unknown propagation, detector delay, paths and recipient arrival preclude ordering at B.

Round begin/5 to nearest integer k, ties to even. Decode five-second counts in base 36. A capped 35 already suffices for the count test. Count bins with ≥2 clicks in [k−12,k) and [k,k+12), divide each by 12 for before and after. This clock can include 2.5 s before arrival in the outcome. Reproduce the retrospective score, not a live forecast. Centre differences by subtracting the full original mean after minus before. Do not recalculate that offset after planting.

Use NumPy default_rng(77) for 400 uniform times per case-bearing onset in [60, seconds−60), shared across its directions, rounded and scored the same way, uncentred. Separately use default_rng(zlib.crc32(b"testshift")). In sequence for 0%, 5%, 10%, do 1,000 trials each. Draw as many case-bearing weeks with replacement from sorted weeks as observed. Within each draw in order give every case in original order a fresh uniform [0,1) draw, even at 0%. Below the share set its after minute to zero. Copies of a week are separate.

Compare paired arms using exactly those draws.

1. Keep all directions, as published.
2. Delete all clicks in each planted case's after minute. Drop that case iff fewer than 30 clicks remain in its full record. As in the parent simulation treat each onset separately. Recompute denominators and the random-time comparison using retained cases, with the original unplanted random-time values.
3. Stress check for repeated use. Within a drawn week apply the union of all planted minutes to each listener row, recompute every before and after on that row and drop **all** its cases if the count fails. As in arm 2 use original random-time values for retained rows. Compare to the same simultaneous deletion without the count test.

For each trial draw a 2000 × number-of-weeks matrix of uniform week-slot indices with replacement. Calculate each resampled sum of centred differences divided by resampled cases. Next draw 200 × number-of-weeks integer indices from 0 through 399 for the chance band, one shared random-time index per week slot per draw. Pool cases as above across slots without resampling slots for this band. Use the same matrices across arms. Both ranges are linear 2.5 and 97.5 percentiles. Count a detection when the first excludes zero and the trial mean lies strictly outside the chance band in either direction. Count ties, fewer than 300 cases or 12 nonempty slots, or undefined draws as misses, list unsupported trials. Stop on program errors.

## What could this study detect?

This audits conditional simulation sensitivity. It cannot exclude any biological response. On these 54 weeks the parent reported 33/1000 false alarms and 905/1000 detections for one in ten silenced. Verify those before interpretation. A loss of **five percentage points** in detection at 10% is material (one additional miss per twenty trials, about half the headroom over 80%). Take arm 1 minus arm 2 paired indicators and mean ±1.96 sample standard errors across trials. Support if lower end exceeds five points, refute at that scale if upper end is below five, otherwise unresolved. Report both discordant counts and Wilson 95% intervals (z=1.96) per arm. These measure Monte Carlo error only. Repeat without the most populous week (earliest tie), resetting seeds and centring. Keep 5% and 0% as checks. No change to the empirical verdict follows directly.

Independently enumerate every single deletion from source, including unchanged cases, check original and removed active bins and count failures by week, report by season and give counterexamples. Check paired decisions by a second calculation. Run from root with Python and NumPy:

```sh
python3 -I experiments/slow-silence-selection/score.py
python3 -I experiments/slow-silence-selection/check.py
```

Next decisive check would inject or remove localized signals before detection and rerun direction finding with and without them, retaining an independent record of the recipient. This audit can resolve only the cost of one known gate.
