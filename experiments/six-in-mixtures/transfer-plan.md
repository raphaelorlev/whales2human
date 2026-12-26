# Predict intact histories on another array before adding the sound

26 December 2026 · @raphaelorlev with OpenAI Codex · second question within [#3615](https://github.com/DenisSergeevitch/whales2human/pull/3615)

We know the [three-site result](https://github.com/raphaelorlev/whales2human/blob/73dbda59655c8f2d66e483f58d2bd560243b2279/experiments/six-in-mixtures/result.txt). Preserving the number lost in each 3 dB band raised expected survival from 41.21% to 56.93%, near the observed 60.01%. That calculation used actual losses on each side of the mixture. **Will relative level learned elsewhere help predict which six-mark histories will survive at Cape Hatteras before we mix the signals?**

We have seen the unmixed catalogues, including clip eligibility, old studies and simulation coverage. No Hatteras waveform mixture score for this study. This is a test of the detector in a constructed mixture, given which marks survived in the isolated sound. No independent biological confirmation. Study-wise the follow-up was devised after the first result. We will push a digest of all forecasts before running the new mixtures.

## One new deployment

Use HAT2019-378 of [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and ADEON, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Retain the [array correction](../../tools/whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) for its probable swap of channels 3 and 4. Use corner 4, exactly as in the T-2986 recorders table. Use the original [archive, mark, clip, geometry and mixture rules](plan.md), including the same excluded dates. Exclude all 36 original recording weeks across stations. Select the lexicographically earliest remaining compatible pair, remove both weeks and repeat until none qualify. From 52 files meeting the initial filters, 50 had enough histories, 32 had a free week and [18 in nine pairs](held.csv) were selected, with 1,967 marks and 1,073 histories before solo confirmation. No replacement. [Objects](test-metadata.csv) · [Additional hashes](test-inputs.sha256).

## Fit only in the first three deployments

Use only the primary, background-matched mixtures for training and later scoring. The target is whether all six reference marks survive as in [the first plan](plan.md). Generate forecasts after the solo checks but without running any Hatteras mixture.

1. **Constant C.** Mean of the 36 training fractions of intact histories. This directly estimates the rate of the target, including clustering in the training sound.
2. **Level P.** Pool the unique contributing marks in the 36 training clips, counting each once. With K kept of N, let p = K/N. In each floor(solo SNR in dB / 3) band, use (K_band + 2p)/(N_band + 2), including empty bands. This gives two marks of weight to the overall rate. For each history predict the product of its six probabilities. Dependence could invalidate this product.
3. **Fixed threshold D.** Assume equal background powers add, costing 10 log10(2) dB. Predict one only if all six solo levels minus this cost exceed 11.8 dB, zero otherwise. Real noise varies within the clip. This check ignores gain and direction errors and collisions.
4. **Flat mark rate.** Always predict p⁶. Include for context. It is not the main benchmark.

## Score once

Compute squared probability error (Brier) per history. Average within clip then within pair then across all nine pairs equally. Primary saving is C minus P. Report each pair, rates predicted and observed, all four scores, pair deletions and a 95% descriptive percentile range from 19,999 pair bootstrap draws of size nine with replacement in one matrix, pairs in list order, NumPy default_rng(361526), linear percentiles. Keep the three training sites fixed. No retuning. If fewer than 95% of the 1,967 marks reappear alone or any side lacks a usable history, call it inconclusive. Require ≥.02 mean saving, positive in at least eight pairs and a positive lower bootstrap endpoint. Otherwise the planned forecast fails. Report separately whether P beats D on mean Brier. Make no preference claim over D if it does not. A small error for these mixtures does not certify a field recovery rate.

### Frozen predictions

[Model counts](model.csv) and [the forecasts for all 18 sides](forecasts.csv) were produced before mixing the Hatteras clips. Each SHA-256 covers every eligible six-mark history in order. Hash the UTF-8 lines `j,C,P,D,flat` with j the zero-based index of the last of the six original clip marks, each probability to ten decimal places and LF including after the last line. Use unrounded predictions when scoring. The displayed probabilities in the file average histories per clip. All 1,967 marks were present in the solo run. The 1,073 histories qualify. The development replay matched all original counts.

### After the nine mixture scores

The level rule beat the training constant in all nine pairs, with a saving of .12336. The pair means can hide errors within a file. To check this, compare to the best constant chosen **after** seeing each test clip (its own intact fraction). Also compare P with observed rates in the fixed probability bands [0,.2), [.2,.4), [.4,.6), [.6,.8), [.8,1]. Give each clip the same total weight before binning. These are diagnostics on the scored clips, without changing any predictions. Publish the per-history derived probabilities and outcomes needed to check the frozen digests and errors without audio.
