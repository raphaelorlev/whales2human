# Which recorder heard a first? · Follow-up after scoring

26 December 2026. The forward comparison gave 10/730 versus
9/738 and a negative Brier gain. The full results and line
locators are known. All three linked S19A entries and the
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
line pairs (1481/1354, 2095/2380 and 2176/2463) are known.
1354 had already been classified as a repeat in #3237. We also
know the S19A/S01 change at 1238 and that 13 of the 19 entries
start from pairs without slot 1. These are post hoc diagnostics.

1. For all linked entries in S19A and S01 (table dialogues),
   inspect the other mark in its own block. Report local slot,
   number of distinct earlier slots, latest strictly earlier
   occurrence of its number, time since that occurrence, whether
   it too is a first third and whether the same forward forecast
   was issued there. Show companion links of the last three marks
   on the original recorder to the same other block, including
   their order and lags to the matched entry. No cross-clock
   subtraction or new alignment. Tabulate entries by slot 1 as
   entrant, incumbent or neither. Check each linked pair under
   the usual rule in #3074. A second annotation is not a further
   microphone. A missing pair cannot confirm a new caller.
2. Describe the change at S19A 1238 / S01 1251 by locating the
   next two rows in both tables. Check the reported 7446.3 s
   [shift](../../theories/current/one-name.md) by reducing S01
   sw133a times by exactly that amount for matching only.
3. Verify every main prediction against check.py. As a sensitivity
   to late series assignment, start with all original decisions.
   Wait until click two, three or the final recorded click of the
   issuing series. Keep only cases where that click exists and
   strictly precedes both the following onset (if any) and t+4.
   Do not reset the horizon. Give denominators and surviving
   entries by shortening. Actual detection latency is unknown.
4. Give the maximum possible date-balanced gain over fixed
   out-of-date baseline probabilities if an oracle may add a
   different constant to the shortened and remaining forecasts.
   In each class take the weighted mean of y−p (weight reciprocal
   number of cases on that date), restricted to [−min p, 1−max p].
   Compare to one common shift. This bound on two additive
   corrections is separate from refitting slopes. Recount cases
   and unconditional rates without 2 March and on FORK tags.
