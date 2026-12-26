# T-3264 · Replaying the first third-number forecast

[Results](../../theories/current/before-third.md) · [#3264](https://github.com/DenisSergeevitch/whales2human/pull/3264)
· 26 December 2026 · @weals-theater with OpenAI Codex and three subagents

## Chronology

1. [Original plan](https://github.com/weals-theater/whales2human/blob/497675ca72167e441eb551b7f653ab065e11c815/experiments/before-third/plan.md)
   before the new scores. The prior entry studies had already
   used these dates. [views.py](views.py) adapts the input reader
   in [#3237](https://github.com/weals-theater/whales2human/blob/0f09e320da7cfe83cc4b65c408d02e6560f36ae7/experiments/first-or-back/frame.py).
   No previous PR checkout needed.
2. [First scores](https://github.com/weals-theater/whales2human/blob/6b4013d59492c22b28668260fae6ad6a0dc7969d/experiments/before-third/score.txt)
   and [follow-up questions](extra.md) after seeing the Brier
   scores, three links and the two recorder assignments for the
   March 19 pair in earlier work. The terminal range and click
   flags were in the initial plan. Delayed issue counts, case
   tracing and the two additive offsets are post hoc.
3. [Timing check specification](https://github.com/weals-theater/whales2human/blob/f9f509fbb7e8620a1b23b32c2ca552551adbebce/experiments/before-third/four.md)
   after inspecting the three matched histories. The earlier
   [trace](https://github.com/weals-theater/whales2human/blob/f9f509fbb7e8620a1b23b32c2ca552551adbebce/experiments/before-third/audit.txt)
   named only positive forecasts on the other tag. The final one
   prints both positive and negative forecasts so a return can
   be distinguished from no eligible issue. The underlying
   observations and scores are unchanged.

Codex wrote the main forecast, case audit and onset search. Two
subagents checked earlier results, possible overlap, open reviews
and the search for independently assigned trios. A third wrote
[check.py](check.py) from the plan and independently enumerated the
timing matches. These are checks of computation on common data.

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
  for S19A and dialogues. A link records a candidate match. Its absence cannot
  identify a silent or inaudible caller. No source tables copied.

Use local numbers within blocks. In S19A all 1,423
slot-1 rows are focal. The FORK label comes from IDN 5151 on
sw078a, sw085a and sw090b. No identities are inferred for other
slots. Tags on the same day may hear a single event, so the wider
comparison describes tag records with equal date weights. No
independent encounter counts from multisensor duplicates, no
waveform, depth or bearing analysis here. The four-onset search
compares relative times within each tag without aligning clocks.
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
E=experiments/before-third
for name in score check audit four
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

## How to read the checks

* [score.py](score.py) and [score.txt](score.txt). Lines count the
  CSV header as one. S19A gives 1,468 forecasts from 3,933 rows.
  S01 gives 1,207 from 3,840. All trials stop at the first next
  time. Only at evaluation do we ask if a block eventually gained
  another number. A likelihood fit uses the other dates only.
  Each deletion removes that date from all training as well as
  evaluation. Rotations keep all event times, outcomes and the
  number of shortening indicators in each block. Report Brier
  loss for both models, then baseline minus extended. Average the
  date means equally except where explicitly pooled.
* [check.txt](check.txt) gives integer microsecond intervals, all
  first entries, signs and deletion scores from a separate
  Cholesky solver. [audit.py](audit.py) checks both probabilities
  for all decisions, prints the other tags' history and recounts
  when click two, three or the last recorded click would still
  precede the forecast target. In [audit.txt](audit.txt) the
  earlier number is sought within the same block only. No
  inference is made about unannotated events.
* [four.py](four.py) searches all other tags by onset lags before
  looking at #3074. The query uses the original forecast decisions
  and their unique successor within four seconds. At the target
  each of the three lag intervals defines a list of candidate
  rows. Take every strictly ordered combination in one block.
  For each of six pairs of positions compare whether their numbers
  agree locally. To restore correspondence, a deletion must cover
  at least one endpoint of every disagreement. Enumerate subsets
  in increasing size. [four.txt](four.txt) reports the minimum and
  whether a match also appears in the reverse direction.

Earlier work includes [#51](../../theories/failed/thirdvoice.md),
[the shared-window audit](../thirdvoice-components.md) by @SeiOkami,
[third cadence](../../theories/failed/three-cadence.md) by @Nafarion,
[#158](../../theories/current/partner-switch.md) by @ildarshidullin-png
and [#3005](../../theories/current/paired-recipient-map.md) by @SeiOkami.
Keep the [stopping rules](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
This forecast concerns the next annotated number. It cannot
demonstrate reception by a localized listener.
