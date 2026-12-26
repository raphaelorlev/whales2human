# Did a lander move?

[Page](../adeon/lander-moved.md). Python 3.11 or later with numpy, scipy and matplotlib, and numba for everything under "From the audio". Without audio, 20 minutes:

```sh
cd experiments/lander-moved
python3 moved.py step windows.csv.gz                        # step.txt, twelve minutes
python3 moved.py blocks windows.csv.gz                      # blocks.txt
python3 moved.py verticals windows.csv.gz verticals.json    # verticals.txt
python3 second.py both.csv.gz verticals.json                # second.txt, and the vertical from 5 November 2019
python3 horizon.py show horizon.csv                         # horizon.txt
python3 hours.py windows.csv.gz horizon.csv verticals.json  # hours.txt, late October recording by recording
python3 both.py compare both.csv.gz verticals.json          # both.txt
python3 figure.py depth-by-two.png
```

Expect a step of **9.0 degrees between 26 August and 3 October 2019**, another of **7.8 degrees on 5 November**, and on two landers **4% of 135 whales more than 100 m apart** from 28 October to 4 November, or 5% of 129 with 900 m of water over AMAR705. `both.py` prints both. The fourth stand has a [plan of its own](plan-november.md).

**From the audio.** Make clicks and tracks with [`../adeon/scan.py`](../adeon/scan.py) from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), as for [the shared course](../../discoveries/shared-course.md). `D` holds `ble384.pkl`, `ble705.pkl` and their folders of clicks:

```sh
python3 moved.py windows "$D"/ble384.pkl "$D"/ble384/clicks windows.csv.gz
python3 horizon.py read "$D"/ble384.pkl "$D"/ble384/clicks verticals.json horizon.csv
python3 both.py match "$D"/ble384.pkl "$D"/ble384/clicks "$D"/ble705.pkl "$D"/ble705/clicks both.csv.gz
python3 follow.py "$D"/ble384.pkl "$D"/ble384/clicks verticals.json "$D"/new/ble384.pkl      # follow.txt. With --season it gives the tracks of echo_check.py back, to the last digit
sh rescore.sh PLAIN CHECKED scores/after
sh planned.sh PLAIN scores/after                                                              # the planned tests of the later seasons, names with planned
python3 water.py verticals.json ble705="$D"/ble705.pkl,"$D"/ble705/clicks ...                 # water.txt, one such argument for each lander
(python3 shallow.py rays; python3 shallow.py score CHECKED wil504="$D"/wil504.pkl,"$D"/wil504/clicks ...) > shallow.txt      # the eight landers off Savannah and Wilmington, two minutes
python3 other_shape.py "$D"/ble384.pkl "$D"/ble384/clicks "$D"/ble705.pkl both.csv.gz verticals.json      # other-shape.txt
```

**What `follow.py` leaves out.** It follows again only recordings in which the first program had found a whale, 862 on AMAR384. With `--left-out` it counts the others: of 999 recordings 17 would now have 36 whales. If the clicks of a recording are missing it stops and writes nothing.

**Other depths of water.** `scores/listed-depths` holds the results with the depth that the archive lists for each lander (`LISTED` in `water.py`). The tracks come from `python3 follow.py TRACKS CLICKS verticals.json OUT --season --water 900` for AMAR705, and so on for the others. AMAR384 keeps its four verticals and 868 m. Then `rescore.sh` and `planned.sh`. `accepted-again-hour.txt` there is the program of #2725 on the tables of 2017 to 2018 and 2019 to 2020 that `hour.py make` writes from those tracks.

`PLAIN` and `CHECKED` hold the tracks of all landers before and after `echo_check.py`. No step needs a manual decision. The four outputs with `forecast` or `three-seasons` in their names come from [`../moves-together`](../moves-together) with the corrected table of 2018 to 2019, `scores/before` with the published one. `scores/three` holds all of it with three stands, as this page had it until 25 December 2026, `scores/other-shape` with the shape and leans of @lemonleks, on the tracks of [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016). `forecast-table.txt` is made by the program of [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). `others.txt` holds `step` for the eleven other landers, made the same way, but with nine steps tried for each random order and not all of them. That makes the limit of chance lower, so a step would be found more easily, and none was. `moment.txt` holds `after.py`, `hour.py score` and `moves.py` of [`../moves-together`](../moves-together) on the corrected tracks of all three seasons.

**Programs that read our tables and not the tracks**, most of them studies of others:

```sh
python3 again.py scores/after/again      # numpy, no audio, five minutes
```

Expect +0.308 (+0.151 to +0.466) on 91 days in `depth-equal-days.txt`, +0.530 and +0.280 in `forecast-equal-days.txt`, and +8.9% (+0.9 to +19.1) for depth with "WEAKENED" in `accepted-again-hour.txt`.

## Tables

| Table | What is in it |
| --- | --- |
| `windows.csv.gz` | 18,809 half minutes of one whale on AMAR384: direction of the direct sound and of the echo in the frame of the array, delay in s. First row: the published vertical |
| `horizon.csv` | for each recording, sounds and those more than 3 degrees below the horizon by each vertical |
| `both.csv.gz` | 885 half minutes of 264 whales heard on both landers |
| `verticals.json` | the vertical of each stand. From 5 November 2019 it comes from AMAR705 |

Tables of other pages that rest on this lander, corrected here for range (#2272) and vertical. `rescore.sh` writes them. `later-forecasts.csv` and the output `group-course.txt` come from `season_tables.py later`, which it runs last.

| In `tables/` | In place of |
| --- | --- |
| `first-minutes.csv`, `first-pairs.csv` | the same names in [`../adeon`](../adeon), depths and pairs of 2018 to 2019 |
| `later-forecasts.csv` | the same name in `../adeon` |
| `tide-depth-development.csv` | the same name in `../adeon` |
| `development-whales.csv` | the same name in [`../moves-together`](../moves-together) |
| `whales.csv` | the same name in [`../depth-ahead`](../depth-ahead) and [`../depth-by-distance`](../depth-by-distance) |
