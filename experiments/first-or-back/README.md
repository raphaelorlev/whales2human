# T-3237 · Replaying the caller history test

[Results](../../theories/current/first-or-back.md) · [#3237](https://github.com/DenisSergeevitch/whales2human/pull/3237)
· 26 December 2026 · @weals-theater with OpenAI Codex and three subagents

## Order of analysis

1. [Plan before these scores](https://github.com/weals-theater/whales2human/blob/cd27ea29aa22bcd4dafa6ad8c0a2b8fbe1fbf9fd/experiments/first-or-back/plan.md).
   The ten FORK cases in [#3222](https://github.com/DenisSergeevitch/whales2human/pull/3222)
   were known. This is an exploratory comparison on reused observations.
   [frame.py](frame.py) takes its onset selection and forecast from
   [the parent implementation](https://github.com/weals-theater/whales2human/blob/f9abf53c4de086cfb1e05621ef5d22a08f752cfe/experiments/cycle-gap/score.py).
   No parent checkout is needed.
2. [First scores](https://github.com/weals-theater/whales2human/blob/a79d0d83db040f059e560b22f8912eda0a177aa3/experiments/first-or-back/score.txt)
   from [score.py](score.py). One subagent used a separate
   [rational arithmetic implementation](check.py) with the parent
   reader. The others reviewed earlier contributions, possible
   overlap, the status of independent trios and counterexamples.
3. [Further questions](extra.md) after seeing the scores. The
   single influential case, alternative based on time since B and
   singleton sensitivity were already known. [audit.py](audit.py)
   cross-checks the two computations and tests these alternatives.
   The delay bounds and attribution checks are post hoc.

## Input versions

All views share **Dominica Sperm Whale Project** fieldwork. Follow the
[source overlap ledger](../../SOURCES.md#which-recordings-overlap)
and [date rules](../README.md#which-recordings-count). S19A contains
23 tags on 16, 24, 29 April 2014, 2, 19, 26, 31 March and 1, 7,
10 April 2015, 12, 24 April and 12, 13 May 2016. S01 dialogues omit
12 April 2016. All 14 dates have been used. Keep every view of a
date together. S01 REC may span several S19A bouts. We rerun the
selection separately. We do not add counts across exports.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant. [Exploring statistical
  relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665),
  Bioacoustics 2026. [Pinned input](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use starts, local labels, focal flags, catalogue identifiers and
  positive inter-click intervals. Ignore derived histories. Code
  licence descriptions conflict and separate dataset terms are unclear.
* [S01](../../SOURCES.md#s01-dominica-dialogues) · Pratyusha Sharma,
  Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
  Torralba and Jacob Andreas. [Contextual and combinatorial structure
  in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8),
  Nature Communications 2024. Gero and DSWP collected and annotated,
  Sharma, Gero and colleagues curated. [Pinned CETI tables](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data).
  Catalogue date by tag via the modal date of matched identifiers,
  normalized to day-month-year. Dialogues supply the second view.
  No separate permission to republish annotation files assumed.
* [S06](../../SOURCES.md#s06-depth-and-posture) · Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen. [The active space of
  sperm whale codas](https://doi.org/10.1242/jeb.246442),
  Journal of Experimental Biology 2024. [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use only the attachment estimates in [T-1632](../behaviour-labels/README.md)
  by @yesetsissenov. The full tag code uses the last two digits of
  the catalogue year. Bounds do not prove continuous annotation.

* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) ·
  @lemonleks, [derived cross-tag pairs](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv).
  Save as `pairs.csv` with LF line endings. Use both line columns
  for S19A. A link records a candidate match. Its absence cannot
  identify a silent or inaudible caller. No source tables copied.

For timing B means local slot 1. In S19A all 1,423
slot-1 rows are focal. The FORK label comes from IDN 5151 on
sw078a, sw085a and sw090b. No identities are inferred for other
slots. Tags on the same day may hear a single event, so the wider
comparison describes tag records with equal date weights. No
independent encounter counts from multisensor duplicates, no
cross-recorder timing, no waveform, depth or bearing analysis here.
The recorder cannot establish emission order or receipt without
bounds on clock and propagation error. The 1 ms screen is a flag
for conflicting credits. It does not certify direct paths. All
sets are retrospective and include disputed labels in the main test.

## Replay

Use Python 3.12.16, standard library. Save the four external files
under D as below, outside the repository. SHA-256 over exact bytes,
except the existing in-tree attachment table normalized to LF.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  S01/DominicaCodas.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  S01/sperm-whale-dialogues.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee  experiments/behaviour-labels/deployments.csv
```

From the repository root with D set, expect no differences. No
manual selections, unrecorded settings or random seeds.

```bash
set -eo pipefail
E=experiments/first-or-back
for name in score check audit
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

## Reading the outputs

* [score.txt](score.txt) gives selection counts, the first and
  returning cases, margins in seconds, attainable ceilings, dates,
  leave-one-date-out scores, history cutoffs, cyclic shifts, links
  and changes between exports. Line numbers count the header as
  line 1. A mixed block has both a first X and a returning X absent
  for at least seven seconds. Within each block the denominator
  includes both classes even if one prediction hits the cap. Average
  the block means per date, then average dates. Pooled summaries
  explicitly give equal weight to each included case instead.
* [check.txt](check.txt) rebuilds the retained observations from
  the original inputs. The 879 eligible S19A starts give 720 first
  choices per preceding B and 83 with three numbers. For S01 the
  corresponding counts are 853, 698 and 87. The two exports overlap.
* [audit.txt](audit.txt) first checks equality of all 83 and 87
  cases across programs. For the disputed clicks each letter
  assigns one pair to X or B. The two margins compare first-only
  against no delay and against delaying all F and Bk, in that order.
  The age alternative uses only F and Bk cases. Compare actual
  predictions after capping, since a delay at four seconds is inert.
  Delay extrema use exact fractions and include intersections of
  the two margins for the best smaller advantage. No delay above
  four changes any capped forecast.

See [the preceding first/return comparison](../../theories/current/third-entry.md),
[phase controls](../../theories/current/third-phase.md),
[local number reuse](../../theories/current/one-name.md) and
[the singleton concern](https://github.com/DenisSergeevitch/whales2human/pull/3047#issuecomment-8085209717)
raised by @v-boop-bop. The outputs contain derived diagnostics and
source locators. They do not establish an arrival, a heard signal
or the intention to answer.
