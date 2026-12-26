# Replaying the weak-peak comparison

[T-3645 · Result](../../theories/failed/weaker-arrivals.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/3276982bbd974f5b3267fa5c1e722033d195cf05/experiments/weaker-arrivals/plan.md) · [Later checks](plan.md#26-december--after-the-matched-comparison) · [Further 12 clips](held-plan.md)

## From the saved counts

Run from the repository root with Python and NumPy. No sound needed.

```sh
E=experiments/weaker-arrivals
python3 -I "$E/report.py"
python3 -I "$E/held.py" --summary
```

Expect [the first two panels](result.txt) and [the separate six-pair test](held-results.txt). In [counts.csv](counts.csv) and [held-results.csv](held-results.csv), pool is all qualifying weak candidates and k the number selected by direction. Method names alone count supported additions. The suffixes `_n`, `_found`, `_restored` and `_spoiled` denote additions, histories retaining all original marks, newly clean histories and interrupted previously clean histories. The latter two include the extra-mark check. The `past` exclusion looks back 120 ms. The `either` diagnostic looks both ways. The `loud_past` comparison uses the same number as `recent_past`.

The [insertion trace](inserts.txt) lists relative sample number and delays in ms from and to the neighbouring marks. Columns same and other flag support in the respective solo detections. Ending indices count from zero in the selected clip. [figure.py](figure.py) draws pair 25 with Matplotlib 3.11.2.

## From the sound

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). University of New Hampshire and JASCO Applied Sciences (2020). *ADEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), accessed 26 December 2026. Follow the archive's [citation and use terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). Thanks to the ADEON team, @abarsegov for the detector and array calibration and @lemonleks for [T-2986](../../tools/whale-minutes.md). [#2985](https://github.com/DenisSergeevitch/whales2human/pull/2985) added audio for a pace analysis. [#3615](https://github.com/DenisSergeevitch/whales2human/pull/3615) supplies the original clip pairs. The current check is self-contained.

* In an external directory `$A`, put each FLAC from [the 54 original clips](panel.csv) and [12 further clips](held-objects.csv). Append the name column to `https://storage.googleapis.com/noaa-passive-bioacoustic/` and store just the basename. The second list has [these hashes](held-audio.sha256) and [these offsets](held.csv).
* Put the [T-2986 click tables](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in `$T`, also outside the checkout. [Initial inputs](inputs.sha256) include the detector and geometry relative to experiments/ and four Parquet filenames. [The later check](held.sha256) uses four different Parquet files. Both readers check versions before decoding. No source sound or original click lists in this PR.
* We used Python 3.13.15, NumPy 2.3.5, SciPy 1.18.1, SoundFile 0.14.0, Numba 0.68.1, DuckDB 2.0.1 and one numerical thread. Use a new external directory for output. No manual decisions.

```sh
E=experiments/weaker-arrivals
out=$(mktemp -d)
python3 -I "$E/check.py"
python3 -I "$E/score.py" "$T" "$A" | diff -u "$E/counts.csv" -
python3 -I "$E/inserts.py" "$T" "$A" | diff -u "$E/inserts.txt" -
python3 -I "$E/score.py" "$T" "$A" --guards > "$out/guards.csv"
python3 -I "$E/guard_report.py" "$out/guards.csv" | diff -u "$E/guards.txt" -
python3 -I "$E/held.py" "$T" "$A" --cases "$out/held.csv" | diff -u "$E/held-results.txt" -
diff -u "$E/held-results.csv" "$out/held.csv"
```

[recent.py](recent.py) only needs the mixed detections to propose marks. It is an experimental comparison. No shared detector settings or track tables change. [score.py](score.py) also checks the earlier diagnostic, the 2,829 original histories and the 1,073 at Hatteras. [check.py](check.py) tests timing boundaries, tie handling, insertion and replacement of later strong marks. Candidate extraction still sees the neighbouring 8 ms and the detector uses surrounding audio.

## Independent checks

Another Codex agent used the fixed dates and plans to rebuild the same digital mixtures with the original detector and independent matching logic. Counts and all three selectors agreed on all 27 pairs. The expected counts within level bands differed by less than 0.000000001. Recounting the six later pairs separately recovered all 1,418 isolated marks and agreed on the 749 histories, each clean-history count for the three rules and each pair's gain. Recomputing the earlier and later counts with the final code gave identical tables. This verifies a measurement on the same sources, without identifying a whale.
