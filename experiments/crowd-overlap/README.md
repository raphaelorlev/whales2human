# Does faster coastal clicking in company require a shared minute?

**Undecided.** When the only other retained track in a coastal recording lay entirely before or after the focal track, its typical interval between clicks was **1.08% shorter** than for comparable solo tracks. The range from **5.27% shorter to 3.31% longer** includes both the previously observed effect and no difference. The comparison for tracks sharing a minute looks stronger at first, but it covers different recordings and track lengths.

[T-2564](../../discoveries/crowd-pace.md) · [#3514](https://github.com/DenisSergeevitch/whales2human/pull/3514) · [Plan before scoring](https://github.com/raphaelorlev/whales2human/blob/17f26bac177706173ebbc5b32797b96b81d6d6f7/experiments/crowd-overlap/plan.md) · @raphaelorlev with OpenAI Codex · 26 December 2026

## Which tracks could have mixed clicks?

[The earlier study](../../discoveries/crowd-pace.md#the-planned-test) counted company across a whole recording here. It checked tracks heard apart in the Gulf of Mexico. Mixing clicks of two visible tracks could shorten the measured interval, so we asked whether the coastal association also appears when the tracks never overlap.

Across all sites [#3141](../../tools/whale-minutes.md#which-whales-clicked-in-the-same-minute) reported 17,503 same-recording pairs. **4,314** were never tracked simultaneously. Another **341** overlapped but shared no minute with clicks marked on both tracks. Minute tables can omit the final half minute. A shared minute need not mean a shared second.

For this coastal audit we applied [#2986's pace screen](../../tools/whale-minutes.md#use-it). Of 10,068 tracks, 240 failed the day screen, 16 the recording fit, 609 the interval regularity screen and 810 the minimum of 60 steady intervals. All 8,393 remaining tracks had a pace and at least one minute with clicks. We used the median interval for the **whole track** throughout.

* **Solo** means one retained track in a recording (2,417 tracks).
* Exactly two retained tracks gave 807 pairs. In 652 pairs both had marked clicks in at least one common minute. In 155 they did not. In **134** of those 155 pairs the tracking windows were disjoint even after extending them 30 seconds before and after the first and last listed positions.
* Another 4,362 tracks had at least two retained companions. These enter the overall slope and additional checks only.

## Compare two tracks per recording with one

Match on deployment, recording length rounded up to minutes and exact tracking duration. Within these groups compare log intervals, weighting each track equally in the regression. Negative values mean faster clicking. Approximate 95% jackknife ranges omit one ISO week of UTC recording starts across all stations at a time and refit. Animals may persist across weeks.

| Comparison | Tracks matched | Change | Range |
| --- | ---: | ---: | ---: |
| **Disjoint vs solo, planned decision** | 242 vs 814 | −1.08% | −5.27 to +3.31% |
| No shared minute vs solo, including overlapping windows | 283 vs 913 | −1.77% | −5.53 to +2.15% |
| Shared minute vs solo | 1,281 vs 2,081 | −3.70% | −5.49 to −1.87% |
| Shared minute vs disjoint | 344 vs 205 | +1.63% | −3.95 to +7.53% |

The primary comparison spans 944 recordings, 362 dates and 121 weeks. Omitting any one of six contributing stations kept the sign (−1.50 to −0.20%). Omitting the busiest week left −0.46%. The planned rule also required the upper uncertainty limit to be below zero. It was +3.31%. Adding the same date to the match left only 68 vs 72 tracks (−1.60%, −7.63 to +4.83%). Excluding any recording with a rejected track gave −0.71% (−5.57 to +4.40%).

**Why the rows differ.** Only certain track lengths can fit twice without overlap. The shared versus solo comparison spans 215 matched groups, the direct shared versus disjoint comparison 60. [After scoring](https://github.com/raphaelorlev/whales2human/blob/f69936eaeed7e9cb5516968a2b8e52e8a170e11f/experiments/crowd-overlap/plan.md), we kept the 57 groups with all three conditions. Weighting every comparison by the same disjoint track counts gave −0.49% for disjoint versus solo, +1.82% for shared versus solo and +2.32% for shared versus disjoint. All ranges include zero. In the largest group, four-minute tracks on BLE2018-384 in recordings rounded up to nine minutes, the geometric means were 0.581, 0.559 and 0.565 seconds for disjoint, shared and solo respectively.

## How closely do the two releases agree?

We reproduced the earlier within-recorder change per doubling of track count, −2.32% on 8,459 tracks and −2.56% on 7,193 after filtering. The newer table gives −2.51% on 8,393 tracks across 27 deployments and 555 UTC dates. The samples differ. The earlier coastal rows span December 2017 to December 2020, the newer ones through December 2021.

Joining by station, instrument number and exact recording start gives 3,223 recordings with eligible tracks in both, 869 only in the earlier filtered sample and 954 only in the newer. Track counts differ in 1,210 of the common recordings. Across all 3,223 common recordings the slopes are −2.15% and −2.48% respectively. The old table lacks track identifiers. This checks a recording-level association on reused data.

**Archive correction.** The station list in the plan included [Wilmington AMAR371](../start-stop/inputs.csv), a deployment of [AEON](../../SOURCES.md#s-aeon-aeon-recordings). We initially credited ADEON alone. Keeping the frozen sample above and then [omitting that deployment](plan.md#26-december-archive-correction-after-the-counts) leaves 8,339 tracks. The overall slope is −2.52% and the disjoint contrast −0.77% (−5.04 to +3.70%). The decision stays inconclusive.

Selective detection, splitting one animal into two tracks, species, size and conditions shared across days remain possible explanations. Tracks do not identify individuals. Missing marks cannot establish silence. A listener test needs independent sources, measured reception and the same animal's pace before and during an arrival.

## Replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, archived by NOAA NCEI. Only the committed summaries from @abarsegov ([#2564](../crowd-pace/plan.md)) and @lemonleks ([#2986](../../tools/whale-minutes.md)) are needed. Both programs verify the [88 inputs](plan.md#inputs-and-bridge) at 134da06d4. From the repository root with Python 3.13 and NumPy 2.3.5 run

```sh
python3 -I experiments/crowd-overlap/score.py
python3 -I experiments/crowd-overlap/check.py
```

[Output](output.txt) includes all fit, duration, day, species and availability checks. Within the very same recording and duration only 24 shared and 20 disjoint tracks could be compared, across 12 weeks.

The [scorer](score.py) fits the within-group regression. For the [independent recount](check.py), another Codex agent started from the plan and combined group differences weighted by the product of group arm counts divided by their sum. Both recover 1,056 matched tracks in 82 groups, −1.0762% (−5.2735 to +3.3070), the station omissions and the slopes on the common recordings. The check uses only the Python 3.11+ standard library.

### Metadata update on 26 December 2026

[T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) added three north columns for 32 recorders and corrected nine `jasco_dolphin` entries in 1,364 day rows. None of the columns used here changed. Both readers accept either the original complete 88-file digest or the one at 62bb1fb3d. The counts and contrasts reproduced unchanged.
