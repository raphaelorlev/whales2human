# The probability gain persisted across files, with only 37 resolved queries

@alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-masterpeak-quality3137-plan.md) · [Code](id-masterpeak-quality3137.py) · [Field counts and omissions](id-masterpeak-quality3137.csv)

**The planned pooled comparison passed.** When the query used neither reference file, adding near sound reduced mean log loss from 0.63237 to 0.60475 nats and Brier score from 0.22244 to 0.21160. Omitting one field at a time from the [fixed predictions](id-bandcopy-out3137-predictions.csv) gave gains of 0.00547–0.07411 and 0.00261–0.02760 respectively. No model was refit.

**The outside class itself worsened.** Across the 18 queries outside both reference bearings, mean log loss rose from 0.57721 to 0.60083. Improvement came from the 19 represented queries, where loss fell from 0.68463 to 0.60846. The result gives no assurance that a rejection rule can reliably detect missing candidates.

## Query versus either earlier call

| Raw sample support | Queries | Unresolved | Outside / resolved | Context → with sound log loss | Brier |
|---|---:|---:|---:|---:|---:|
| Different files | 63 | 26 | 18 / 37 | 0.63237 → 0.60475 | 0.22244 → 0.21160 |
| Shared file, disjoint click windows | 171 | 44 | 26 / 127 | 0.58332 → 0.48801 | 0.18613 → 0.16383 |
| Shared input samples | 1 | 0 | 0 / 1 | 0.03088 → 0.01760 | 0.00092 → 0.00030 |
| Unclear | 0 | 0 | 0 / 0 | — | — |
| All | 235 | 70 | 44 / 165 | 0.59097 → 0.51133 | 0.19315 → 0.17355 |

The different-file subset permits the two earlier calls to share a file, as they do in 43 of those 63 triples. Its outside fraction differs sharply from the shared-file subset. Their gains cannot isolate an effect of file sharing.

## Different-file subset by held field

| Field | Unresolved | Outside / resolved | Context → with sound log loss | Brier |
|---|---:|---:|---:|---:|
| 1705-264 | 14 | 7 / 12 | 0.57616 → 0.50240 | 0.20617 → 0.17819 |
| 1705-97 | 2 | 0 / 0 | — | — |
| 1706-121 | 2 | 2 / 8 | 0.74873 → 0.75531 | 0.27824 → 0.28598 |
| 1706-285 | 3 | 6 / 10 | 0.73481 → 0.83269 | 0.25141 → 0.28581 |
| 1706-41 | 4 | 3 / 5 | 0.48001 → 0.34963 | 0.16425 → 0.10399 |
| 1706-77 | 1 | 0 / 2 | 0.37294 → 0.11471 | 0.09750 → 0.01251 |

Both scores worsened in two of five evaluable fields. Equal field weighting lowered mean loss from 0.58253 to 0.51095 and Brier from 0.19951 to 0.17329, giving the two resolved cases in 1706-77 as much weight as the twelve in 1705-264. Four fields contributed outside cases. Omissions retain both classes and reuse predictions trained under the original held-field protocol.

## What was reconstructed

Codex traced @Tenischev's [#3137 extraction](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called) from the NOAA PIFSC HICEAS 2017 [T-1539 catalogue](hawaii-codas-card.md). Each call starts in one listed minute. For every click, the near channel reads 25,000 samples at 500 kHz beginning 30 ms before its nominal time. The extractor resamples and filters each slice separately. A short slice fails instead of borrowing the next file. We used the entire input window, since the downstream feature support is narrower and alignment depends on the waveform.

Across 344 distinct calls all 2,106 windows fit their assigned files. Click counts agreed with near.csv and all 140 file names appeared in recordings.csv with distinct published SHA-256 values. One query in field 1706-285 at catalogue start 76946.2939 shared 9,700 input samples (19.4 ms) with its recent reference. This establishes possible shared preprocessing input only. No raw audio was reloaded. File boundaries cannot isolate propagation, shared background, earlier catalogue selection or processing of context features. Independent recordings with known sources would be needed.

## Replay

Run with Python and NumPy. The first optional directory locates the fixed predictions, sound-hold query table and three catalogue CSVs, by default beside the script. Supply the published directory with near.csv and recordings.csv as the second argument to repeat the manifest checks. Both modes generate identical aggregates.

```sh
python3 -IB experiments/id-masterpeak-quality3137.py experiments /path/to/who-called
```
