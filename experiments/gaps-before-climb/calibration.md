# Sensitivity check before scoring the recordings

26 December 2026 · [T-3357](https://github.com/DenisSergeevitch/whales2human/pull/3357) · @EugenDeSavoyen with OpenAI Codex · [first plan](https://github.com/EugenDeSavoyen/whales2human/blob/647d0810393defd972e7c07a71f29bfc689ffd36/experiments/gaps-before-climb/plan.md)

These are assumed worlds to check the decision rule. No fitted inputs, real outcomes or new recordings. One smoke run at the first seed in each cell checked execution. It suggested little support under record loss. Keep all settings and all seeds, including that first seed.

Run `python -I experiments/gaps-before-climb/design.py` from the root, optionally with `--jobs 8`. [Generator](design.py), [selection](records.py) and [full rule](score.py). Use NumPy default_rng with seeds 335726 to 335975 inclusive. Use the same seeds across cells. Include all 250 replicates per cell, including ties, insufficient support and errors. Give Wilson 95% Monte Carlo intervals for the fraction passing **all** gates. The count beating both histories is a separate, easier check.

* Eight synthetic dates in the seven blocks of the plan, with two tags each. Each date has three 20-minute deep bouts separated by two unobserved minutes. Use the plan's stricter grouping for recurrent animals, with a shared random component within each such group. Simulate both directions. The three-tag tie is checked separately.
* On each tag and 120 s period, draw an early, absent or late break with probabilities .375, .25, .375. After the first, carry forward the previous state with probability .25 instead. Within each bout, take cumulative independent uniform .36–.86 s click intervals. Remove marks strictly inside the 4–16 s wide interval (width uniform) centered at 25 s for early or 85 s for late, then lose 2% of remaining marks independently. Use an apparent relative offset uniformly sampled from the integers −3 through +3 s on each date.
* Start both tracks around one uniform 450–750 m level per bout, plus individual Gaussian offsets (SD 40 m). At each 120 s step sum independent zero-mean Gaussian components in metres for block (SD 4), recurring group (3), tag within date (3), tag within bout (6), shared step (12) and individual step (24). Add 0.20 of the preceding raw rise (zero initially) and 0.15 of current depth minus that tag's starting depth, the latter difference taken before scaling. From the second step add the signed response to the **other** tag's intended break in the preceding period (+late, −early, 0 absent), at sizes 0, 5, 10 and 20 m. Subtract the total from depth, clip to [220,1000] m and interpolate linearly at second ends. Later eligibility and predictions see the changed history.
* Repeat after dropping block 6, the two-date block, losing 10% of marks instead of 2%, doubling the clock uncertainty to ±6 s, and masking one uniformly located 60 s stretch per tag and bout. Also run a doubled panel of two independent copies of the original layout (14 blocks). Apply the same thresholds to every panel.

These are stylized one-second depths and mark lists. No waveform reconstruction, physical arrival, long transit, real masking process, or tag attachment error is simulated. Independent click generators allow chance matches. An apparent link from an unmeasured common cause is still possible. The calibration addresses only these scenarios and the measured forecast. No rate here rules out a biological response.

## Implementation conventions

For roster counts apply B depth then A depth, B movement, B then A click coverage, the timing difference, the delay screen then the five-mark screen. In the steady-A refit apply its movement veto before choosing the first donor. For unbalanced dates within a two-date block retain the block-level weights. A date row printed separately describes that date with sign balance when possible. A deletion keeps the other training blocks, including single-sign ones. Sensitivities missing two evaluable blocks cannot yield a candidate. Use full-precision values for decisions. Break ties between equally extreme individual changes by B tag then time then A tag.

## Decision before opening the real score

26 December 2026 · Commit `2045bce9d` above, CPython 3.13.9, NumPy 2.4.3, SciPy 1.16.3, ten workers. The last four counts in each line partition the non-candidate outcomes. The first count after median sample size is the number of supported trials improving on both histories. All 3,000 trials ran. Intervals describe simulation noise.

```text
seed 335726 draws per cell 250
mode shift median_n better_both candidate (Wilson 95%, %) retire inconclusive insufficient errors
full 0 144.5 0 0 (0.00, 1.51) 250 0 0 0
full 5 145.0 30 2 (0.22, 2.87) 220 28 0 0
full 10 145.0 160 40 (11.98, 21.05) 90 120 0 0
full 20 142.0 246 213 (80.27, 89.07) 4 33 0 0
loss 0 43.0 1 0 (0.00, 1.51) 43 1 206 0
loss 5 43.0 2 0 (0.00, 1.51) 35 2 213 0
loss 10 42.0 6 0 (0.00, 1.51) 33 6 211 0
loss 20 41.0 12 1 (0.07, 2.23) 14 11 224 0
twice 0 289.0 0 0 (0.00, 1.51) 250 0 0 0
twice 5 287.5 60 1 (0.07, 2.23) 190 59 0 0
twice 10 287.0 235 143 (51.00, 63.18) 15 92 0 0
twice 20 281.0 250 250 (98.49, 100.00) 0 0 0 0
```

**Proceed only as a test of the stated forecast.** No response planted gave 0/250 full passes (95% interval 0–1.51%). A 10 m response gave 40/250 (16%), although 160/250 beat both history forecasts. At 20 m the full rule passed 213/250 (85%). With the combined losses even 20 m gave 1/250 passes and 224/250 unsupported panels. Doubling the design yielded 143/250 at 10 m. These results argue against interpreting a forecast miss as a limit on listening or movement. Do not select settings from the real outcomes.

Both implementations recovered the same 150 issues, losses and jackknife interval in the first full 10 m simulation. The [constructed tests](test_method.py) also check the exact cutoff, three-tag tie, missing follow-up, split gap, strict threshold, copied sequence, clock jump and pressure masks.
