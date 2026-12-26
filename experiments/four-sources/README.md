# T-3290 · Two recorders and four series

[Question and results](../../theories/current/four-sources.md) · [#3290](https://github.com/DenisSergeevitch/whales2human/pull/3290)
· 26 December 2026 · @weals-theater with OpenAI Codex and three subagents

## Order of analysis

1. [Original partition plan](https://github.com/weals-theater/whales2human/blob/36ea7d99c9b5ba06c0aa75c0843b7043c84ddd54/experiments/four-sources/plan.md)
   after #3264, before comparing the pulse values. Both groups
   of four and their disputed labels were known. Related
   [#176](../../theories/current/alternating-voices.md),
   [#497](../../theories/current/switch-flag.md),
   [#714](../../theories/failed/role-permutation.md) and
   [#2697](../second-view/README.md).
2. [First results](https://github.com/weals-theater/whales2human/blob/54c8ab47ced0929a94c2c44cba7f976350eac0ec/experiments/four-sources/score.txt)
   and [click alignment specification](follow.md). This was
   prompted by the extra mark on 2378 and the different pulse
   contrasts in quartet 2. Rhythm comparisons had been inspected.
3. [Whole-bout extension](https://github.com/weals-theater/whales2human/blob/f9037ec6b4eae6d355991e6a41e487c35d7f2237/experiments/four-sources/bouts.md)
   after inspecting both quartets. Count conditional groups
   across both conversations, including other shared series.
4. [Robustness plan](https://github.com/weals-theater/whales2human/blob/0efaf07d0a8c4f5f173b6dfd3888c29aee4bedd3/experiments/four-sources/stress.md)
   after the apparent third group was traced to one series.
5. [Same-event agreement plan](https://github.com/weals-theater/whales2human/blob/6d09428ffc6cb862c0fa6c5e19f5640a354b1c27/experiments/four-sources/agreement.md)
   after finding the largest disagreement. All steps after
   the first are post hoc. Nothing from the first test was replaced.

The lead agent implemented the partition, alignment and full-bout
tests. Subagents checked access to recordings, earlier results
and criticisms. One independently reconstructed the original and
screened quartets in [check.py](check.py) using rational arithmetic,
and separately verified the graph counts and the decisive deletion
by two-coloring. The [stress test](stress.py) includes the second
graph algorithm. Agreement checks calculations on the same inputs.

## Inputs and credit

* [S19A](../../SOURCES.md#s19a-retagged-deployment) · Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant, [Exploring statistical
  relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665),
  Bioacoustics (2026). Fieldwork by the Dominica Sperm Whale
  Project. [Pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  The source code licence descriptions differ and separate dataset
  terms are unclear. Use the external table locally.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  · @lemonleks' [paired series](https://github.com/lemonleks/whales2human/blob/986269cf39559b823b2d07670f07982158bcd7b7/tools/coda-pairs.csv)
  derived from those observations. Save with LF endings as
  `pairs.csv`. Keep just S19A links between sw090a and sw090b.
  No original or derived input table redistributed.
* [S187D](../../SOURCES.md#s187d-aspect-of-coda-clicks) · Tyler M.
  Schulz, Hal Whitehead and Luke Rendell, [Off-axis effects on
  the multi-pulse structure of sperm whale coda clicks](https://doi.org/10.1121/1.3075598)
  (2009). Context only, no data extracted.

One spent day, 31 March 2015. Blocks are tag, REC and Bout as
printed in [bouts.txt](bouts.txt). Use header as line 1 and S19A
TsTo times, positive ICI values in seconds and IPI in milliseconds.
The analysis addresses anonymous marked series on the recorder.
No propagation model, offset estimate or claim of body attachment
at each mark. The two views share sounds and possible annotation
errors. No verified raw audio or independent source trajectories
for these passages were located. See [#748](../../theories/current/caller-audio.md),
[#747](../../theories/current/pair-voice.md) and
[#1940](../../theories/current/cross-view-callers.md).

## Replay

Use Python 3.12.16, standard library. Put the files at these
paths under D outside the repository. SHA-256 over exact bytes.

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
```

From the root with D set, expect no differences.

```bash
set -eo pipefail
E=experiments/four-sources
for name in score check align bouts stress agreement
do
    python3 -IB "$E/$name.py" "$D" | diff -u "$E/$name.txt" -
done
```

* [score.txt](score.txt) and [check.txt](check.txt) give separate
  reconstructions. Each pair of digits denotes positions, counted
  from one. A dash in place of a median means insufficient data.
  The one-ordinal masks apply to both recorders. Of 248 other
  linked series, 34 have medians differing by over 0.10 ms.
* [align.txt](align.txt) compares clicks by time since the first
  mark. The five-click rhythm calculation is a separate check
  retaining disputed positions except for 2378's extra mark.
  For the stable-centre check each group needs a radius equal
  to half its largest span across both tags. Use the maximum
  such radius across groups. The first test in score.py instead
  compares within-tag spreads.
* [bouts.txt](bouts.txt) counts edges, colors and largest cliques
  for 34 and 42 linked series. The minimum equals the displayed
  clique size in these cases. The solver also checks whether
  each two-group pattern extends to the full graph if possible.
  Low means the 1 ms alignment with IPI values at or below
  2.72 ms excluded. [stress.txt](stress.txt) gives all single
  deletions allowing two in an otherwise non-bipartite graph.
  [agreement.txt](agreement.txt) varies cross-tag agreement for
  including spacing evidence while preserving overlap edges.
