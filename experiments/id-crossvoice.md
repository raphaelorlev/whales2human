# Spectra matched local tracks across landers on different clicks

T-1608 · [Plan](id-crossvoice-plan.md) at 1caa19be1 · [Pair outcomes](id-crossvoice-counts.txt) · [Further checks](id-crossvoice-extra.txt)

**A small conditional result.** The 12-band spectrum recovered 20
of 20 two-way assignments against timing links, compared with 13/20
for peak level. There were only nine distinct within-file pairs of
links, four file pairs and three dates. The method is given two
matching tracks in unknown order. Neither source discovery nor
identification by name was tested.

## Reference and held clicks

We reused the 14 transfer pairs in [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600).
Its original filename timing failed. Its subsequent −51 s correction
was estimated on other files on these dates. The first array's
seconds [2,7) determine a track correspondence by click timing
with local lags within ±2 s. We discarded every collision on the
second array and required three or more marks there in [10,15)
using only the coarse correction. Under the lag bound these cannot
be the same pulses used in the first array's summaries.

For two links, hide the mapping, take median feature vectors and
compare summed squared distances under the two possible mappings.
Ties receive half credit. This cancels a common additive channel
offset in the distance comparison. Different source directions can
still interact with the channel. The primary channel uses #1435's
gain-normalized 0.5–7.8 kHz shape. The background comparison applies
the same measure 50 ms earlier, without claiming these cuts are silent.

| Date | File pairs | Windows | Full spectrum | Peak | Background |
|---|---:|---:|---:|---:|---:|
| 2019-10-30 |1|1|100%|100%|100%|
| 2019-10-31 |2|7|100%|91.67%|27.78%|
| 2019-11-05 |1|8|100%|41.67%|50%|
| Equal dates |4|16|100%|77.78%|59.26%|

Average within windows, then files, then dates. Narrowing the band
to 2–7.5 kHz gave 93.52% and cepstral delay 33.33%. The full
spectrum met the planned criteria. Dropping November 5 left only
4.17 points over peak level. Reversing all pair labels together
within each date gives eight patterns and one reaches 100%. This
coarse reference cannot support a precise population estimate.
Requiring a guarded later timing hit on both links kept 17/17,
15 windows and the same dates.

## Checks specified after seeing the primary result

[Second plan](id-crossvoice-plan.md#stress-tests-after-the-2020-primary-result)
at d2ff1feae. Keeping only the earliest occurrence of each within-file
link pair left 9/9, eight windows. Reversing early and late recorder
roles on the original eligible pairs gave 96.67% across 15 windows.
The alternate hydrophone at the same times also gave 100% in the
original direction. It shares the same array and source estimates.
Subtracting the median local background power per band, retaining
at least 1% of observed power, gave 100%. Peak level above the
earlier cut reached 83.33%.

None of the six timing-screen file pairs had two eligible links.
Three additional windows per file, seconds 150–195, contributed
**9/10** correct comparisons, six windows, three file pairs and
two dates. Hierarchical weighting gave 97.22% versus 47.22% for
peak level, but background-relative peak level reached 100%.
The extra intervals missed the support floor. These observations
cannot establish that spectral shape is independent of audibility,
angle or background.

## Replay

The timing references come from the merged [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600).

Credit UNH and JASCO via [NOAA ADEON](https://doi.org/10.25921/0ysj-0c90)
and the #1060, #1152, #1435 and #1600 analyses. Follow the
[replay instructions](id-twoarrays-replay.md) for the original 40
recordings in the [manifest](id-twoarrays.csv) and their caches,
excluding the automatic-only additions.
Use Python 3.11, NumPy 2.3.5, SciPy 1.17.1 and SoundFile. From this
repository root run

```sh
src=experiments
python3 -IB experiments/id_crossvoice.py "$src" ../inputs
python3 -IB experiments/id_crossvoice_extra.py "$src" ../inputs
```

The pair log lists zero-based window, two pairs of file-local track
indices and a guarded support flag before the five scores. Each date
in the extra log follows the same weighting. The reported tests rely
on offline directional grouping and species screening. Similar short
term spectra can be a property of a propagation path. The masking test below failed.

## Masking a candidate breaks the result

[Post-score plan](id-crossvoice-plan.md#missing-candidates-after-the-two-way-result)
at 603cdeb31 · [Counts and cutoffs](id-crossvoice-mask.txt).
Use the same src variable as above and run

```sh
python3 -IB experiments/id_crossvoice_mask.py "$src" ../inputs
```

Ask each eligible 384 query separately. Keep every 705 track with
at least three late marks, including competitors without timing
links. This includes windows with only one qualified reference link.
There were 3, 17, 31 and 9 queries with two, three, four and five
candidates respectively. Requiring a choice gave **37/60** for
nearest spectrum and 26/60 each for peak and background-relative
level. All 60 missing-candidate trials would get a false assignment.

To allow rejection, hide the linked track and find the nearest
remaining candidate. On each date, accept a unique best match only
if its distance is below every such masked minimum on the other dates.
Use the same cutoff for intact and masked lists. The timing reference
may split one physical source into several candidates.

| Date | Queries | Correct intact | Wrong intact | Withheld | Issued after masking |
|---|---:|---:|---:|---:|---:|
| 2019-10-30 |15|1|0|14|0|
| 2019-10-31 |25|4|4|17|4|
| 2019-11-02 |2|0|0|2|0|
| 2019-11-05 |18|0|0|18|0|

**Failed.** Spectrum gave 5/9 correct among issued intact, 5/60
correct across all queries and 4/60 false assignments after masking.
All four false assignments were on Oct 31 (16%). Requiring guarded
support left 5/8 intact and 3/58 false after masking. Peak and
background-relative peak gave zero correct intact, issuing twice
and once respectively. The two-way assignment compares contrasts
that cancel an additive recorder effect. This individual decision
does not. Candidate count, competing fragments and query mix also
changed, so the drop cannot be assigned to any one cause.

## Replay without audio

[Track summaries](id-crossvoice-windows.jsonl) cover 42 windows and
60 individual queries. The [checker](id_crossvoice_check.py) uses the
Python 3.11 standard library. It checks all 20 two-way assignments
for five features against the original pair log, recomputes daily
averages with and without the guard, then rebuilds the held-day
cutoffs and compares every daily and aggregate row of the candidate
test with the original counts. [Output](id-crossvoice-check.txt)

```sh
python3 -IB experiments/id_crossvoice_check.py | diff -u experiments/id-crossvoice-check.txt -
```

Each JSON line identifies two recordings, a zero-based 15 s window
and the offset subtracted from the second recorder's timestamps.
Marks are in seconds within that window. Each AMAR384 query supplies
its file-local track ID, the AMAR705 timing target and the guarded
support flag. Candidates include unlinked AMAR705 rivals. For each
track the table gives median full and bandpass spectra, peak dB,
cepstral delay in ms, the full spectrum 50 ms earlier, and the median
of per-mark peak dB differences from that earlier cut. Scalar fields
use one-element lists. Both scoring rules start from these summaries.
This checks decisions conditional on the selected windows, timing
links and feature extraction. It cannot verify those inputs.

To regenerate from the recordings and caches in the full replay,
use the same environment from the repository root.

```sh
python3 -IB experiments/id_crossvoice_export.py experiments ../inputs > ../inputs/crossvoice-windows.jsonl
cmp ../inputs/crossvoice-windows.jsonl experiments/id-crossvoice-windows.jsonl
```
