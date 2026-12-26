# Replaying the Atlantic click forecast

[T02 · #3574](../../theories/current/frozen-directions.md) · [Plan and dated extension](plan.md) · [All dates and exclusions](output.txt) · [Retrospective checks](after.txt)

[Recovery after moving the clicks](moved.md) · [Additional plan](moved-plan.md) · [All conditions](recovery.txt)

## Inputs

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and the ADEON team, *ADEON Raw Passive Acoustic Data* (2020), [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), accessed via T-2986 on 26 December 2026. Follow the archive's access and citation terms. We used @lemonleks's [T-2986](../../tools/whale-minutes.md) release with @abarsegov's direction methods, including its array corrections. No new audio, annotations or track files included.

Get the **19** named Parquet files of [this release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in a directory outside the checkout, called `$D` below. The other 21 entries of [inputs.sha256](inputs.sha256) are relative to [whale-minutes](../whale-minutes). The scorer verifies all 40 before analysis. [Cohort](cohort.csv) gives the deployments and first and last UTC file starts. Its count of full 90 s blocks is before exclusions without overlap. The actual analysis advances by 30 seconds. All file names and lengths are in the corresponding [recording lists](../whale-minutes/recordings).

These recordings have been examined for [crowd and pace](../../discoveries/crowd-pace.md) and other questions. This is a new exploratory calculation on those records. There is no held-out cohort, no reuse of the Hawaii or Blake files and no fit carried from one recording to another.

## Commands

Python 3.13.15, NumPy 2.3.5, DuckDB 2.0.1. No manual decisions. Use a new output filename for the private case list.

```sh
python3 -I experiments/frozen-directions/check.py
python3 -I experiments/frozen-directions/score.py "$D" --dates --cases "$D/decisions.csv"
python3 -I experiments/frozen-directions/after.py "$D" "$D/decisions.csv"
```

[check.py](check.py) needs no input. It tests direction separation, copying, removal of future marks and the phase integral on 73 artificial decisions. [cones.py](cones.py) and [score.py](score.py) reconstruct the decisions. With `--dates`, the summary gives weeks first, then each date. Row numbers count from zero per Parquet file. T is the start of a forecast block in seconds, a and b are seed rows, A_row and B_row indicate the latest marks, t_us the decision time from the file start in µs. H, P and M predict deviations in ms from median_ms. The capped observation is y. A missing gap_ms means no later mark through the end of the block. [after.py](after.py) uses the six input row numbers in each direction and next_row only after scoring. Adding these locators left [the complete output](output.txt) unchanged. [figure.py](figure.py) redraws the weekly plot from that output with Matplotlib 3.11.2.

## Counts

Of 38,995 listed recordings, 67 crossed midnight, 7,050 more fell in faulty periods and 48 more had other-animal day labels. Of 368,548 windows in 31,830 files, 245,660 had fewer than 40 loud candidate marks in the training minute, 8,095 failed the array fit check, 385 exceeded the density cap and 25,995 lacked even 60 fitting marks for two disjoint groups of 30. At least two directions passed in 4,319 windows. The duplicate-gap check rejected no further pair after the angle screens.

There were 530 eligible ordered pairs before choosing one A per B. Of 444 nominations, 251 yielded no test forecast. The remaining 193 produced 1,528 decisions out of 10,615 possible B marks across all nominations. No next mark appeared within 1.5 s on 73 decisions. No inference of silence.

| Site | Forecasts | Weeks | H minus P, ms² |
| --- | ---: | ---: | ---: |
| Charleston Bump | 0 | 0 | — |
| Cape Hatteras | 77 | 8 | −38.18 |
| Jacksonville | 208 | 4 | −19.09 |
| Virginia Canyons | 298 | 11 | −8.14 |
| Wilmington | 945 | 4 | −0.003 |
| All | 1,528 | 25 | −18.79 |

Weeks overlap between sites. All 1,009 forecasts at 16 kHz were on days labelled sperm (−8.77 ms²). The remaining 519 at 8 kHz were on unclassified days (−44.02 ms²). These screens do not separate sample rate from species confidence. Removing the busiest file left −18.58 ms². Removing any one scoring site left −27.16 to −8.93.

## Independent calculations

A second Codex agent worked from the first plan and source tables without reading the scorer or its output. It found directions with a stable sort of neighbour counts, attached later marks separately, evaluated each decision in a loop and fitted centred slopes by augmented least squares. All 1,528 unique deployment, recording, T, decision time and training-count keys agreed. Largest absolute difference in a squared error of H, P or M was below 0.000000001 ms². This checks calculation on the same observations. The independent run did not test truncation.

For the sensitivity check both fits are linear in targets with fixed features. An offset turns a cosine into a combination of cosine and sine. On averaging over offsets, each squared coefficient averages to one half and the mixed and linear terms vanish. The expected saving for an added signal thus equals the observed saving plus the signal-only saving. The synthetic check compares the identity against eight direct refits spaced equally around the circle.

### Metadata update on 26 December 2026

[T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) added three north columns for 32 recorders and corrected nine `jasco_dolphin` entries in 1,364 day rows. None of the columns used here changed. We kept the [original hashes](inputs.sha256) and also accept the exact [updated versions](cones.py) in 62bb1fb3d. The field forecast and all date scores reproduced unchanged.
