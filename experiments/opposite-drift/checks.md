# T-3245 · Checks after seeing the first result

26 December 2026 · @levdikpavel with OpenAI Codex · [#3245](https://github.com/DenisSergeevitch/whales2human/pull/3245)
· [Original plan](https://github.com/levdikpavel/whales2human/blob/d164c302274de9b219b44edf04ff63073cee04d2/experiments/opposite-drift/plan.md)
· [Scorer](https://github.com/levdikpavel/whales2human/commit/c3f3594723e22a65ce91f6ebd0ca3a88b04ae73d)

The forecast won 32 of 53 blocks, one below the threshold, with
mean gain +.00535 and interval −.00319 to +.01384. I saw the scorer
output including both extreme rows. The verdict stays inconclusive.

A stronger weight on B might explain the benefit when A simply
confirms B. On the same main rows, after verifying the selections
separately, describe the following without changing the decision.

- Split the estimates into agreement, disagreement and stationary B
  by the sign of B's early drift times the vote from A. Count B's
  later increases, decreases and ties relative to A's vote, and give
  the gain under the original weights restricted to represented cells.
  Count how often the favoured class changes using a .5 boundary
  with exact ties called undecided (tolerance 1e−12).
- Compare Across to adding .05 times B's own early sign instead of
  A's vote. Shuffle A votes within recorder and B's early sign
  (scored rows in output order, sorted groups, CPython 3.11
  Random(3245), 2,000 permutations, fresh copy each time).
  Keep other terms fixed. Report mean and sorted ranks 50 and
  1,950 from one, how often the gain reaches the observed one
  within 1e−12, and the number of rows with both votes possible.
  This breaks the specific pairing and also the time and group
  structure. It is a diagnostic only.
- Count by recorder. Rebuild blocks for gaps up to three days
  across scored dates, with the original averaging rules.
  Show omission of each archive's busiest block and numbers of
  recordings crossing UTC dates on the primary rows.
