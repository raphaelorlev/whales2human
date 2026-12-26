# Can the pair's last two gaps warn of the first third number?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[Third cadence](../../theories/failed/three-cadence.md) used seven
of the same Dominica dates and selected blocks already known to
contain three roles plus a future incumbent start. An acceleration
that improves prediction **before either fact is known**, including
blocks where the pair stays alone, would distinguish a usable
warning from terminal selection. [#51](../../theories/failed/thirdvoice.md)
required a recent outsider and a later clear start. See also
[#1934](../thirdvoice-components.md), [#3047](../../theories/current/third-entry.md),
[#3048](../../theories/current/third-phase.md) and
[#3237](https://github.com/DenisSergeevitch/whales2human/pull/3237).
These entry outcomes, FORK examples, segmentation issues and
the importance of 2 March are already known. No untouched data.
This tests prediction of roster expansion rather than the causal
joining question closed in [T02](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
No independent identified trio found via [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## Forward forecast

Use the [pinned inputs and tag dates](https://github.com/weals-theater/whales2human/blob/0f09e320da7cfe83cc4b65c408d02e6560f36ae7/experiments/first-or-back/README.md#input-versions)
of #3237. S19A primary, S01 dialogues a separate annotation of
overlapping observations. All 14 dates spent (S01 omits 12 April
2016). Assign by modal matched catalogue date per S19A tag using
codaNUM2018 without trailing .0, day-month-year. Use S06 via
T-1632 on/off estimates. All tags on a date travel together.

Within (tag, REC, Bout), S01 exact REC with tag from first six
characters, sort every row by TsTo seconds then CSV line, including
singletons. Treat Whale as local, with no required numerical order.
At each onset t, using the prefix through t only, require in order:

1. Unique current time on this tag. Require on <= t−7 and t+4 < off.
2. Exactly two distinct numbers from the block's beginning through t.
3. At least three rows through t. The last three must each have
   a unique time within the block, be in (t−7,t] and contain
   both numbers. No other completion or future filters.

Issue at t with ideal immediate onset and number labels. A recipient
is unidentified. Shortening means g < h, where g is the latest
interval between successive starts pooled across the pair and h
the one just before it. Predict a higher chance of a **first third
number**. Score one if the very next distinct time in the block
is within four seconds inclusive and has one row with a number
outside the pair. Score zero otherwise, including ties, incumbent
starts, longer gaps and final rows. This scores annotation only.
Do not skip intermediate starts or count a third onset twice in a
block. Report ties, terminal rows, block and date totals, per-class
counts, all positive line locators, g, h and lead time.

## Competitor and falsification

A busy pair, late in a long exchange, can shorten its gaps without
a special change before entry. Leave one date out at a time.
Fit ridge logistic regression on all other decisions, one weight
per row. Minimize summed natural log loss plus half the sum of
squared slopes. Intercept free. No standardization. Include

* natural log(1+g) in seconds and log(1+number of rows so far),
* count of starts in (t−7,t] divided by 7,
* whether the latest number differs from the preceding one,
  whether the preceding one differs from the one before it,
  whether the latest is slot 1 and whether the pair contains 1.

Refit with one extra indicator g < h. Fit unconstrained, report
its sign. Primary score is baseline minus extended squared
probability error (Brier), average within date then equally across
dates with forecasts. Also show pooled results and errors on hits
and misses. If a training set lacks either outcome report no fit.
Delete each whole date and redo every fit for sensitivity. Give
the full range. For local controls rotate the indicator forward
by 1 through 20 positions cyclically within each block's issued
sequence, refitting both models on each rotation. Short blocks
repeat. Descriptive, no exchangeability assumption.

Require at least 10 positives spread across at least three dates
(as a minimum check on concentration), average gain >= 0.001
(one squared-error unit per thousand opportunities), positive
coefficient on every fold, positive after each date deletion and
on S01, and gain exceeding at least 19 of the 20 rotated scores.
Insufficient support leaves the question open. A nonpositive gain
defeats the proposed improvement on these records. Never infer
absence of an animal response.

## Diagnostic checks

* Recompute raw rates and refit separately keeping only blocks
  eventually reaching three numbers (deliberate future leakage),
  only trials with a unique next start by four, only those with
  slot 1 already present and only blocks other than REC sw061b00.
  The second subset asks who comes next given an imminent start.
  Also predict any next start by four, regardless of slot or tie,
  from the original decisions. Keep the full primary denominator.
* Evaluate the same held-date predictions with terminal cases
  allowed either outcome, summing min and max gains per case.
  Separately discard onsets with missing S19A Focal on the last
  three or next unique in-horizon row, or clicks within 1 ms
  between different numbers in those rows, then refit. Construct
  clicks by adding positive ICI values to TsTo until nClicks or
  first missing/nonpositive. This screen uses later information.
* At each hit, report how many of the issuing row's first three
  clicks had arrived strictly before entry, whether the final
  recorded click preceded it, and whether #3074 (S19A, either
  line column) links the new number's entry to another tag.
  Also replay from S01 after removing one-click rows. Pair
  forecasts by exact unique (tag, onset, number) and compare
  both eligibility and third labels across the original exports.
* Reconstruct the decision table and main score independently.
  Verify that dropping the suffix beyond t leaves inputs unchanged.
  Use Python 3.12, from root run
  `python3 -IB experiments/before-third/score.py "$D"`.

## What could this study detect?

This audits how many distinct first entries can be predicted from
a pair's starts without conditioning on later events. It separates
knowledge of the last gap from the comparison to the preceding
gap. It does not test a listener, departure, physical arrival or
recognition. Shared clocks, metadata assigned retrospectively,
unobserved starts and changing excerpt boundaries remain rivals.
There is no fresh encounter or validated continuous coverage for
a biological power calculation or progress change.
