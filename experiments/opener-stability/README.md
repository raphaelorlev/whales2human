# T-3263 · Opener stability under two kinds of date removal

[PR #3263](https://github.com/DenisSergeevitch/whales2human/pull/3263) · @astandrik · 26 December 2026

[Findings and counterexample](../../theories/failed/opener-stability.md) ·
[Plan](plan.md) · [Derivations and proof boundary](arithmetic.md) ·
[Regression receipt](expected.json)

This reanalysis combines the retained-only predictions in
[#2937](https://github.com/DenisSergeevitch/whales2human/pull/2937)
and the completion refits in
[#3113](https://github.com/DenisSergeevitch/whales2human/pull/3113).
Neither parent claimed to survive all the new training deletions.
Holding 40 readings fixed, 32/32 pass the 2% comparison with history
when omissions affect scores only, falling to 4/32 with training
deletions. All four passes require 1211 to equal one. Under the
provisional S01 zero the latter count is 0/16. Excluding window
1211 altogether also gives 0/16. These counts use the original
onset clock. All cases were used previously.

@astandrik selected the question and asked for the joint test and
formal bounds. OpenAI Codex specified the protocol, carried out both
computational implementations, wrote the Lean proofs and drafted the
report. The independent checks below use different computational
paths on the same data. They do not represent external peer review.

### Plan history

1. [First plan](https://github.com/astandrik/whales2human/commit/f53a5bd90d723231e907d5754a3f7f29c3851c57) and
   [implementation note](https://github.com/astandrik/whales2human/commit/758285aad3b002e96452f14528f6ce73302325fb)
   preceded the joint omissions. The two parent results and our earlier
   fixed-fit audit were already known.
2. [Midpoint, training fraction and same-date replacements](https://github.com/astandrik/whales2human/commit/e6358f511dcaafb6266e78ba772f4c49bada15fa)
   followed the first failure. The three-bit rule was checked after it
   had been seen in the enumeration.
3. [Mixture ceiling and donor variance](https://github.com/astandrik/whales2human/commit/98ebb35bc6584422fa7ce8917ba771775d679605)
   followed the training-fraction control. The
   [crosswalk check](https://github.com/astandrik/whales2human/commit/33abf30cc1b64e88cc38e1952d3f525b82fa16db)
   followed the decision analysis. None of these is a fresh holdout.
4. The [review checks](https://github.com/astandrik/whales2human/blob/8cbd5e1ba4a54de601e6d0309e49273a396cbc5b/experiments/opener-stability/plan.md#26-december-2026--review-checks)
   followed the known 4/32 and 0/16. They pair labels at 1211, remove
   its window, change the history clock and score a donor control
   only where a different donor exists.

## Run from the repository root

Use Python 3.12, NumPy and the release binaries of
[Lean 4.33.1](https://github.com/leanprover/lean4/releases/tag/v4.33.1)
(commit beginning `819816b2e0a3`). Only `Std` is imported. The two tests
here used Python 3.12.14 with NumPy 2.4.6 and 2.3.5. No package install,
network access, Git history, unpublished labels or Lean package cache
is needed by the programs. Use a new output directory.

```sh
study=experiments/opener-stability
s19=/path/to/dswp-2014-2016-retagged-maor-2025.csv
s01=/path/to/sperm-whale-dialogues.csv
sdk=/path/to/lean-4.33.1/bin
python3 -IB "$study/test_controls.py" "$s19" "$sdk"
python3 -IB "$study/replay.py" "$s19" opener-run --s01 "$s01" --lean-bin "$sdk" --fresh
(cd opener-run && shasum -a 256 -c SHA256SUMS)
```

Omit `--s01 "$s01"` to use the pinned parent crosswalk alone. This
skips only the direct alternate-file check. Omit `--fresh` to skip
replaying the imported standard library. The four local modules
always compile in a new directory and undergo kernel replay.
Do not pass `-O`. The frozen parent reader uses assertions. Python's
unittest runner can emit a ResourceWarning from the parent
[cases.py](../dialogue-seven-forecast/cases.py#L40) checksum read.
The pinned file is left intact.

### Inputs and credits

- For [S19A](../../SOURCES.md#s19a-retagged-deployment), use
  [Assayag, Gero, Paradise and Diamant's retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  at `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`. DSWP collected the
  observations. SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Use as linked under the original terms. The source CSV is not included.
- [S01](../../SOURCES.md#s01-dominica-dialogues) is the
  [dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  from [Sharma et al.](https://doi.org/10.1038/s41467-024-47221-8),
  Project CETI and DSWP. SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
  The sensitivity uses the 1 ms links of @hey-dmitri. The optional
  check independently matches only the two source rows relevant to
  the additional outcome using decimal times. These are overlapping exports.
- [study.py](study.py) pins seven [parent files](../dialogue-seven-forecast/)
  from `a2aac97bdf342700b94b5f4587fc325d2dbad2a6` and verifies their SHA-256
  digests before using the extractor. The independent program reconstructs
  the selection and features by a separate interval-conflict matrix.
- We separately ran @SeiOkami's
  [score and check scripts](https://github.com/SeiOkami/whales2human/tree/94f2c24a3862c93f90061b8a5e027bee5250b148/experiments/recheck-opener-completion-refits)
  on the pinned S19A input, in a clone containing the original JSON
  objects. All 175 checks agreed within 1.60·10⁻¹⁴. The replay above
  independently reconstructs those panels and checks the published
  ranges and replay counts. It does not execute a second checkout.

The [published placement map](../dialogue-seven-forecast/opener-crosswalk.json)
allows a small separate coverage check from the repository root.
This reads mapped seconds in the 5 s follow-up, without accessing audio.

```sh
python3 -I - <<'PY'
import json
from pathlib import Path
p = Path("experiments/dialogue-seven-forecast/opener-crosswalk.json")
cases = json.loads(p.read_text())["audio_placement"]["cases"]
coverage = {x["anchor"]: x["known_mapped_seconds"] for x in cases}
assert len(cases) == len(coverage) == 45
assert [coverage[i] for i in (1211, 3147, 3391)] == [0, 0, 0]
PY
```

### What the command checks

1. [study.py](study.py) verifies cases, ordering and original scores.
   It solves the primal weighted normal equations with an intercept.
   [independent.py](independent.py) reconstructs features, uses a dual
   solve, flips held-out labels and computes losses directly at three
   weights. Require 1,720,320 agreeing losses in 70 supported panels,
   including the repeated comparisons under each policy.
2. [decisions.py](decisions.py) cross-checks the hitting condition by
   direct subset enumeration, determines the necessary readings and
   reproduces both historical budget gates. [observed.py](observed.py)
   checks 256 training subsets and compares conditional endpoint bounds
   against direct enumeration. An augmented least-squares fit with
   transported shape differences checks 8,928 control losses. It also
   checks three losses across 32 completions on the eight dates with
   an alternative donor after omitting 26 March.
3. [oracle.py](oracle.py) bounds hindsight forecasts.
   [enclose.py](enclose.py) certifies 410 linear solves on fixed
   binary64 inputs. The generated [table](OpenerData.lean) must match
   byte for byte. [proof.py](proof.py) checks all 27 statements,
   axiom reports and the kernel replay. The [assumptions](arithmetic.md)
   are explicit. The feature extraction and numerical solver are outside Lean.
4. [sensitivity.py](sensitivity.py) reconstructs the 16 matched pairs
   with the dual solver and compares the original losses to the primal
   solver. It redoes both date schemes without window 1211 and with
   only the three lags and two counts moved to issue. The alternative
   clock and 44-window results are computational checks outside Lean.
5. [test_controls.py](test_controls.py) covers source versions, held-out
   isolation, support, paired labels, timing, donor ties, the article
   table, single-field receipt mutations and deliberately damaged
   numerical and Lean cases. Expect 18 tests with the documented inputs.
   Standard unittest discovery without those inputs runs the two
   table and tie checks and skips the data-dependent class.

### Output dictionary

The study keeps the compact [expected.json](expected.json) receipt in
the repository and regenerates the detailed tables locally. The replay
compares discrete fields exactly and rounded floating fields within
1.1·10⁻⁹ of the stored values. Threshold decisions use unrounded values.

| File | Contents |
|---|---|
| `summary.json` | Regression receipt. Pass counts are ordered as positive, above 2%. The five observed-support columns are supported subsets, positive under agreement, above 2% under agreement, positive allowing one error, above 2% allowing one error. |
| `results.json` | Both parents, common-step bounds, supported panels, refusals, dominant omissions, review plans, observed-only fits, triangle and integer checks. Relative scores are fractions. |
| `panels.csv` | 210 rows. Each policy, number of labels fixed, deletion, surviving rows, global worlds, distinct evaluated label patterns and distinct patterns used in either fitting or scoring. Includes losses, gains, sign counts and initial slopes. |
| `paths.csv` | 90 within-completion decompositions. Mix changes the evaluation set. Fit then changes the training set. Net compares final to full. |
| `corners.csv` | 60 comparisons of retained-only and all-case fits in both orders on common supported panels. Interaction is the change of the training-policy contrast after deletion. |
| `controls.csv` | 370 matched comparisons. `rate` is the training fraction. `half` and `half_rate` average history with the cue and rate respectively. `wrong` averages losses over other shapes. `mean_wrong` scores the average of those forecasts. Both use the actual cue on the two singleton dates, 1 and 10 April 2015. |
| `verified.json` and `SHA256SUMS` | Input pins, local versions, independent numerical discrepancies, proof inventory and file digests. |

In `summary.json`, `omissions_40` records the full row and all eleven
date deletions for both `refit_eval` and `refit_both`. Each entry gives
the numbers of removed and surviving windows, relative gain bounds,
negative counts and counts strictly above 2%. `nonpositive_l_worlds`
counts completions with some nonpositive initial slope on the ordinary
refit panels, including the full sample. Both threshold calculations
must agree on that count. `negative_deletion_worlds` separately counts
strictly negative slopes after omitting a date, excluding the full
sample. Both counts are six here. The replay also checks the full-panel
copies and the 24 rows destined for `panels.csv` against this receipt
before writing the output.
`variance_at_26` is the range of the Brier contribution from donor
variance across completions. `donor_only_at_26` identifies the ties
and records the contrasts after excluding them from scoring.
`sensitivity` gives counts and the range of each completion's minimum
relative gain. `zero` and `one` condition on 1211. Transition counts
read from zero to one. `drop_1211` refits after removing that window.
`changed_lag_and_count_columns` counts changed windows separately
for the three lags and two counts in [plan order](plan.md#fits-and-decisions).

`retained` uses 32 training candidates. `refit` uses all 45 under a
single completion. `linked` additionally holds 31 March and 1 April 2015
together. `eval` removes a date only from the assessment.
`both` removes it before recomputing everything. `pair` removes both
linked dates. `retained_both` has unsupported omissions. Its counts
in the receipt cover only the supported panels. `fixed` in the tables
counts enforced outcome labels, independently of the training policy.

### Relation to prior work

[Partial identification with missing data](https://www.sciencedirect.com/science/article/pii/S0888613X04001124)
describes how weaker assumptions leave sets of possible values.
[Meyer, Albarghouthi and D'Antoni](https://arxiv.org/abs/2206.03575)
study pointwise robustness of regression to training-label bias.
Here one label can affect many folds as well as its own held-out score.
The new results concern a contrast of two losses, all date deletions,
a minimal determining set and an attainable bound for this particular
forecast family. The general scoring rule, regression method and
concept of bounding unknown outcomes are established methods.
The ledger credits [Manski](../../SOURCES.md#s3263m-partial-identification),
[Gneiting and Raftery](../../SOURCES.md#s3263b-probability-scoring) and
[Meyer et al.](../../SOURCES.md#s3263r-training-label-robustness).
