# Six-mark survival in waveform mixtures

[T-3615 · Result](../../discoveries/six-in-mixtures.md) · [Original plan](https://github.com/raphaelorlev/whales2human/blob/090075c3329fdbaf0d6ba7be920979b40a61da83/experiments/six-in-mixtures/plan.md) · [Fourth-site plan](transfer-plan.md) · [Frozen forecasts](forecasts.csv)

## Without the sound

From the repository root, Python 3.11+ with no extra packages suffices for

```sh
python3 -I experiments/six-in-mixtures/recheck.py
```

This checks the uniform expectation and the 18 pre-mix forecast digests from [development counts](counts.csv), [level bands](model.csv) and the [1,073 derived predictions and outcomes](outcomes.csv). Expect [these numbers](recheck.txt), including Brier 0.1352058 against 0.2585693. Clip order follows [held.csv](held.csv). Column j counts original assigned marks in the clip from zero and identifies the last of the six. P is the level probability, D the hard threshold. C and the flat probability are constants reconstructed from the first stage. [recheck.py](recheck.py) also supplies `probability(levels)` for six unmixed detector levels in dB above local noise. Use it only for this background-matched measurement design.

With NumPy, `python3 -I experiments/six-in-mixtures/report.py` recomputes the [paired results](result.txt) from [counts.csv](counts.csv). Columns used and kept refer to distinct contributing marks before and after mixing. The four expectations count intact histories, with the allowed randomisations given in [the plan](plan.md). The six digits of first_loss show which marks in the first broken history survived. Blank means none broke. Pair and clip means weight long and short clips equally. For the figure run [figure.py](figure.py) with Matplotlib 3.11.2.

## From the original recordings

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). University of New Hampshire and JASCO Applied Sciences (2020). *ADEON Raw Passive Acoustic Data*. [NOAA National Centers for Environmental Information](https://doi.org/10.25921/0ysj-0c90), accessed 26 December 2026. See [archive citation and terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). Credit the ADEON field team including Jennifer Miksis-Olds. No original audio or mark tables redistributed. The detector and geometry follow @abarsegov and @lemonleks in [T-2986](../../tools/whale-minutes.md). [#2985](../crowd-pace/from-sound/README.md) examined pace and tracking at Blake Escarpment.

Keep the inputs and generated copies outside the checkout.

* `$T` contains four [released Parquet files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) named JAX2020-495, WIL2018-504, VAC2018-510 and HAT2019-378 with extension .parquet. [First hashes](inputs.sha256) and [additional hashes](test-inputs.sha256) also pin the detector and catalogue inputs in experiments/.
* `$A` contains 54 FLAC files (1.41 GB). Append each name in [archive.csv](archive.csv) and [test-metadata.csv](test-metadata.csv) to `https://storage.googleapis.com/noaa-passive-bioacoustic/` and keep its basename. Object names follow [the original list](../start-stop/inputs.csv). Before decoding the scripts check size, the archive's base64 MD5 and our [development](audio.sha256) and [test](test-audio.sha256) SHA-256 hashes.
* The selection is deterministic. Full recording starts and offsets are in [selection.csv](selection.csv) and [held.csv](held.csv). We excluded [the dates](previous.txt) of scored #3574 decisions. Other studies and development simulations have used these archives. The split reserves new mixture outcomes. No separate animal population is claimed.

We used Python 3.13.15, NumPy 2.3.5, DuckDB 2.0.1, SciPy 1.18.1, Numba 0.68.1 and SoundFile 0.14.0 on Apple silicon. Use one numerical thread. Numba can cache compiled detector functions in a writable directory. No manual scoring.

```sh
E=experiments/six-in-mixtures
python3 -I "$E/check.py"
python3 -I "$E/choose.py" "$T" | diff -u "$E/selection.csv" -
python3 -I "$E/score.py" "$T" "$A" | diff -u "$E/counts.csv" -
python3 -I "$E/forecast.py" "$T" "$A" --train | diff -u "$E/model.csv" -
python3 -I "$E/forecast.py" "$T" "$A" | diff -u "$E/forecasts.csv" -
python3 -I "$E/transfer.py" "$T" "$A" --rows "$A/replay.csv" | diff -u "$E/transfer.txt" -
diff -u "$E/outcomes.csv" "$A/replay.csv"
```

Use a new filename for `--rows`. The default [forecast](forecast.py) reads only isolated test clips and saved development counts. [Scoring](transfer.py) first verifies both sets of predictions within each pair. The initial mixture score was committed at [73dbda5](https://github.com/raphaelorlev/whales2human/commit/73dbda59655c8f2d66e483f58d2bd560243b2279), the Hatteras predictions at [25e0d7d](https://github.com/raphaelorlev/whales2human/commit/25e0d7df7b8af091daaf4a73c099c785bdfe0163) and the held results at [8688b6c](https://github.com/raphaelorlev/whales2human/commit/8688b6c47a3abd39ceacb0d4d293780e33167ffa).

## Checks

No mixture was used to select a clip. Before choosing the best two minutes, 57 Jacksonville, 52 Wilmington, 190 Virginia and 52 Hatteras recordings passed the single-track filters. Of these 57, 52, 177 and 50 respectively supplied at least 12 eligible histories. All 6,796 selected original marks were redetected in isolation. The comparison excludes no selected side. There are 27 pairs in 54 recording weeks, with overlapping histories within each clip.

[check.py](check.py) enumerates all 256 arrangements on eight marks under four partitions and checks time and angle boundaries. A second Codex agent read the plans, released tables and raw audio, used the same original detector and coded the matching and scoring independently. All counts on the 36 development sides agreed, with the two main expectations within 0.000000001 history. The independent Hatteras run reproduced all 18 forecast digests, all nine gains and the bootstrap interval. This checks the analysis, without independently validating what each recorded source was.

### Metadata update on 26 December 2026

[T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) added three north columns for 32 recorders and corrected nine `jasco_dolphin` entries in 1,364 day rows. None of the columns used here changed. We kept the [original hashes](inputs.sha256) and also accept the exact [updated versions](choose.py) in 62bb1fb3d. The selection, 144 measurement rows and 18 prediction digests reproduced unchanged.
