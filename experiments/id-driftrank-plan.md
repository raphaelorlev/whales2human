# Does a mono click ranker transfer between California drifts?

Use #1677 timing candidates on both panels pooled. Train only on drift
4 and test 17, then reverse. Never expose file, date, drift, future
lag or the second channel. Fit unweighted logistic regression with
training-standardized features, intercept and unit L2 penalty (summed
loss). Label a hit within 1 ms. Include absolute timing residual and
fraction of tolerance, centered spectral distance and fraction of radius,
median, minimum and maximum signed correlations as in #1677, unfiltered
peak dB and absolute deviation from historical median, and filtered
1 ms energy relative to the 20 ms on each side. Report without waveform
and without level or prominence as ablations.

Pick highest probability at least .90 on each path, earlier ties,
withhold both on collision. Require 90% agreement, 30% correct of all
attempts, at most 5% replacement when removing each target in turn
on BOTH test drifts. Compare to the .8 waveform rule of #1677 with
spectral veto and to waveform ranking at the model's file counts.
Report day and disjoint checks. Also score the second and penultimate
files per date not used in either panel (deduplicate) without retraining
or changing thresholds. No independence across files on the same day.
This is stereo detector agreement conditional on supplied histories
and clean returns, not evidence for named callers.
