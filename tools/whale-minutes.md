# T-2986 · Who clicked when: hunting sperm whales at nine places on the sea floor, minute by minute

**Many questions about hunting whales no longer need the sound.** Between 2017 and 2025 recorders with four hydrophones were laid on the sea floor at nine places from Florida to Nova Scotia. Their sound is open. Four hydrophones tell the direction of a click, so several whales can be followed at the same time. We listened once to 58,609 recordings of 32 deployments, from hours in which a program had heard clicks like those of sperm whales. We wrote down which whale clicked in which minute, from which direction, at what pace and how loud, and in nearly one minute of four also how deep and how far away it was. A new question about these things now takes a few lines and some seconds, not a day and two terabytes.

**A whale here is a track:** steady clicks from one direction in five windows of a minute, each half a minute after the one before, so for about three minutes. Most of them are sperm whales, [not all](#are-they-all-sperm-whales).

@lemonleks · [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) · by Claude Code (Opus 5.6). **The way to tell the whales apart is the work of @abarsegov** ([shared course](../discoveries/shared-course.md), [shared pace](../discoveries/shared-pace.md), [starts and stops](../theories/failed/start-stop.md)), and most programs used here are his. His [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), still open, has depth, range and sideways speed by the minute for Blake Escarpment, Savannah Deep and Wilmington. @yesetsissenov found the second network. The recordings are by the University of New Hampshire and JASCO Applied Sciences and are kept by NOAA ([ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [AEON](../SOURCES.md#s-aeon-aeon-recordings)).

This page adds a tool and corrects some directions. It says nothing new about whales.

## Use it

```python
import glob, pandas as pd

def table(kind):
    files = glob.glob(f"experiments/whale-minutes/{kind}/*.csv.gz")
    return pd.concat(pd.read_csv(f).assign(recorder=f.split("/")[-1][:-7]) for f in files)

whales = table("whales")
```

**Which rows to start with?** Leave out the days of other animals and the recordings in which the array does not fit. For anything about pace leave out the uneven and the short rows too:

```python
days = pd.read_csv("experiments/whale-minutes/days.csv", dtype=str, keep_default_na=False)
fits = table("recordings")[["recorder", "recording", "fit"]]
whales["day"] = whales.recording.str[:8]                    # the UTC day on which the recording begins
whales = whales.merge(days[["recorder", "day", "kind"]], how="left", on=["recorder", "day"], validate="many_to_one")
whales = whales.merge(fits, how="left", on=["recorder", "recording"], validate="many_to_one")
likely = whales[(whales.kind != "other") & (whales.fit >= 70)]                         # 15,573 of 15,832 rows
paced = likely[likely.uneven.between(0.5, 10, inclusive="left") & (likely.steady >= 60)]   # 13,369 rows
```

This is a first screen and no proof that a row is a sperm whale. Where `kind` is empty we cannot tell. Keep these days, and see whether your answer stays without them.

| Folder | One row is | Rows |
| --- | --- | ---: |
| `hours` | an hour in which recordings began: how many, and how many of them we listened to | 216,901 |
| `recordings` | a recording that we listened to, most of them 5 or 9 minutes long, up to 19 | 58,609 |
| `whales` | a whale in a recording | 15,832 |
| `minutes` | such a whale in one minute | 77,699 |
| `pairs`, [made in some seconds](#which-whales-clicked-in-the-same-minute) | two whales of one recording, in one minute in which both clicked | 48,633 |
| `slow` | five or more clicks some 4 to 8 seconds apart, as males make them. We do not know how many are chance. In [an earlier test](../discoveries/slow-click-listeners.md#tried-to-break-it) 241 of 737 such rows were still there after every click had been moved by up to 2 s | 2,319 |

Every folder has one file for each of the 32 deployments. The tables call a deployment `recorder`: `BLE2018-384` is the device 384, laid at Blake Escarpment in 2018. [recorders.csv](../experiments/whale-minutes/recorders.csv) says where each lay, as far as that is published. [days.csv](../experiments/whale-minutes/days.csv) says [what kind of animal](#are-they-all-sperm-whales) was probably heard on each day with a whale.

**The single clicks** are too many for the repository: time, direction, loudness, and the whale if there is one. They are in [this release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), one file for each deployment, 810 MB together. A click can lie in two tracks that run close together. There it carries the number of the later one only, so 896 tracks have fewer clicks there than in the table. You can read a part of the clicks without loading the rest:

```python
import duckdb
duckdb.sql("select * from 'https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2018-384.parquet' where recording = '20190416T034618Z' and whale >= 0 and not echo")
```

`https://github.com/lemonleks/whales2human/releases/download/whale-minutes/noise.parquet` has the background of every full minute, where the clicks are and in nine octaves, for example to find ships.

### Columns

Times are UTC. A recording belongs to the hour and the day in which it begins. Most recorders made three an hour, with gaps between them. Bearings run from -180 to 180, so take differences round the circle: `(a - b + 180) % 360 - 180`.

| In | Column | Meaning |
| --- | --- | --- |
| all but `hours` | `recording` | when it begins. The name in the archive has the number of the device in front of it |
| `hours` | `hour`, `recordings`, `listened` | YYYYMMDDThh, recordings with all four hydrophones that began in it, and how many of them we listened to |
| `recordings` | `seconds`, `clicks`, `whales` | length, clicks heard on all four hydrophones, whales followed |
| | `fit` | share of the loud clicks, in %, whose delays fit the array. Usually over 90. **Do not trust directions under 70.** Empty with fewer than 40 loud clicks |
| | `noise` | background where the clicks are, 2 to 7.6 kHz (recordings at 8 kHz: 1.4 to 3.7), all four hydrophones added up, middle value of the seconds, dB of full scale. In recordings that the program skips because nothing loud is in them it is four times that of hydrophone 1. Compare it within one recorder only |
| | `hz16` to `hz4096` | sound in nine octaves around these frequencies, clicks included, hydrophone 1, middle value of the full minutes, dB of full scale. In recordings at 8 kHz the last one ends at 4 kHz |
| `whales` | `whale` | its number in this recording. It means nothing in another one |
| | `first`, `last` | it was followed from 30 s before `first` to 30 s after `last`, s from the beginning of the recording |
| | `bearing` | where it is, degrees. **Zero is not north** but the arm of hydrophone 2, seen from above, and it grows towards the other level arm. The recorders have no compass, but [passing ships](whale-north.md) say where north is at 25 of them. At four, `2022`, `2023`, `2024` and `AE22023-705`, [bearings run anticlockwise](whale-north.md#recorders-that-hear-the-world-mirrored) |
| | `turn` | how fast the bearing changes over the whole track, degrees a minute |
| | `height` | degrees above the horizon, middle value of its clicks |
| | `depth`, `range` | how deep the whale is and how far away on the map, m: from the height of its clicks, the height of their echoes off the surface and the delay between the two. Here the middle value of its minutes. A minute has none if fewer than 8 clicks of one train have an echo, if the three do not fit together within 3 degrees ([why](../experiments/adeon/echo-check.md)), if no depth between the surface and 1,500 m fits best, or if click and echo come in lower than 9.5 degrees on average. That is mostly beyond six times the depth of the recorder. Off a slope a whale can be deeper than the recorder |
| | `clicks`, `interval` | clicks heard, and the middle value of the steady intervals between them, s. In a sample two programs agree on the `interval` of a whole whale within 5% in 78% of cases, and on that of a single minute in 76% ([below](#does-it-give-the-numbers-published-before)) |
| | `steady` | number of steady intervals: it and the one before last 0.35 to 2 s and differ by less than 20%. #1978 and what builds on it use whales with 60 or more |
| | `uneven` | how much an interval differs from the one before, in % of the usual one, as in [#2564](../discoveries/crowd-pace.md): middle value of the pairs in which both lie within 30% of it, if there are ten. About 3 for a sperm whale, 17 for clicks at random. **Do not use the pace of rows of 10 or more.** Two whales in one direction look like that, and other animals. Rows under 0.5 may be a machine |
| | `loud` | middle value of the clicks above the background, dB |
| | `low` | share of the energy of a click between 2 and 7.6 kHz that lies below 4 kHz, middle value. In recordings at 8 kHz it is about 1 and says nothing |
| | `pulses` | time between the pulses inside a click, ms. It grows with the length of the whale. Empty if it is not clear, with fewer than 60 clicks, if the clicks are not nearly those that we had followed while we listened, and always at 8 kHz. 7,452 whales have it |
| `minutes` | `minute` | counted from the beginning of the recording, the first is 0. The first and the last minute of a track are often not full, and the last one of a recording can be short. A half minute at the end is left out, so the clicks of the minutes can add up to less than those of the whale |
| | `clicks`, `interval`, … | the same for this minute alone. A whale can be silent in it: then `clicks` is 0, and the bearing is worked out from the half minutes around it. An interval belongs to the minute in which it ends, and `interval` needs 5 steady ones |
| `pairs` | `a`, `b` | the numbers of the two whales in this recording, the lower one first. Each two are there once for a minute |
| | `side` | bearing of `b` less that of `a`, from -180 to 180, degrees |
| | `angle` | the angle between their directions from the recorder, with bearing and height, degrees |
| | `metres`, `deeper` | the straight distance between them, depth included, and the depth of `b` less that of `a`, m. Empty unless both have a depth and a range in this minute |
| `slow` | `begin`, `end`, `clicks` | first and last slow click, s from the beginning of the recording, and how many |
| | `gap`, `scatter` | usual time between them (of gaps from 3.5 to 9 s), s, and by which share a gap differs from those around it |
| `days.csv` | `with_pulses`, `jasco_…`, `kind` | how many of the whales of the day have `pulses`. For the others see [below](#are-they-all-sperm-whales) |
| `recorders.csv` | `depth_m` | depth of the recorder as used for `depth` and `range` |
| | `corner`, `x_cm`, `y_cm`, `up_cm` | the hydrophone in which the three arms meet, and their lengths |
| | `lean`, `toward` | how far the upright arm leans, degrees, and on which bearing the true upright lies. 0 also where we could not measure it |
| `moved.csv` | `from`, `lean`, `toward` | the same for a recorder that leaned another way from this day on |

### Which whales clicked in the same minute?

**Two whales of one recording need not have been there at the same time.** The rows of `whales` make 17,503 pairs within a recording, and 4,314 of them were never followed at the same time. So ask `pairs`, which has only minutes in which both clicked. This table is not stored here. The [program](../experiments/whale-minutes/pairs.py) makes it from `minutes` in some seconds, with the standard library alone:

```sh
python3 experiments/whale-minutes/pairs.py      # expect 48633 rows, 13908 of them with a distance
```

```python
together = table("pairs").groupby(["recorder", "recording", "a", "b"]).agg(minutes=("minute", "size"), angle=("angle", "median"), metres=("metres", "median"))
```

These are 12,848 pairs in 2,970 recordings, and 4,814 of them have a distance. Another 341 pairs were followed together and are not in it. 275 of them share only a half minute at the end of a track, which `minutes` leaves out, and in the shared minutes of the other 66 one of the two is silent. Nothing is left out because of the day, the recording or the angle. So take those that you trust, for both whales. No angle proves two animals, and in 739 pairs the middle one is under 6 degrees. The same minute is not the same second. And a distance is as rough as the depths and ranges of both ([below](#what-the-tables-cannot-say)).

## Are they all sperm whales?

**No.** Steady clicks from one direction are taken for a sperm whale, but other toothed whales on the hunt, such as pilot whales, can click steadily too. A click of a sperm whale is a row of pulses, that of the others is not. [days.csv](../experiments/whale-minutes/days.csv) sorts whole days by this, not single whales. It is a rule of thumb and no proof:

- **`sperm`**: at least 15% of the whales of that day have `pulses`.
- **`other`**: fewer have, their clicks are high as well (the middle value of `low` is under 0.68 before rounding), and there are four whales or more. Most of them are probably not sperm whales, but on five of these 18 days one or more have clear pulses.
- **Empty: we cannot tell.** Whales far away have low clicks and blurred pulses. And 77 days look like `other`, but have fewer than four whales. So few sperm whales would often look like that by chance, as @DenisSergeevitch found. At 8,000 samples a second pulses cannot be read at all.

JASCO, who made the recorders, [marked sperm whales, pilot whales and dolphins hour by hour](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), with programs, of which half a percent was checked by hand. Some of these programs are often wrong, the marks for pilot whales include killer whales, and those for dolphins can be either. They speak about an hour, not about one of our tracks. Still, on days of the kind `other` there are fewer marks for sperm whales and more for pilot whales. The list has a column for pilot whales on 16 of them, and marks some on 10. Of the kind `sperm` it is 22 of 444:

| `kind` | Days | Whales | Days in JASCO's list | Sperm whales marked in | Pilot whales in | Dolphins in |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `sperm` | 939 | 12,145 | 444 to 469 | 43% | 1% | 57% |
| `other` | 18 | 240 | 16 to 17 | 6% | 34% | 57% |
| empty | 407 | 3,447 | 343 to 355 | 18% | 9% | 46% |

`jasco_sperm`, `jasco_pilot` and `jasco_dolphin`: of the recordings of that day with a whale, the share in whose hour there is such a mark. The table gives the mean over the days that JASCO's list covers. Zero means no mark, not that no such animal was there. Empty means that the list does not have the hour, or no column for that animal.

**If your test counts days, leave out the 18 days marked `other`:** 12 of 171 at Blake Escarpment, 3 of 57 at Savannah Deep, and one each at Wilmington, Charleston Bump and Jacksonville. See too whether your answer stays without the days that are empty.

**How often is that a mistake?** We drew as many whales for each day as it has from clear sperm whale days of the same place (ten whales or more, 40% with pulses). If all animals were sperm whales, about one of the 1,175 days with 16,000 samples a second would still be called `other`, most likely at the Northeast Channel, where there is none. Without the limit of four whales it would be 44 days, 20 of them at the Northeast Channel, and we had marked just 20 there ([all places](../experiments/whale-minutes/days.txt)). So the days at Blake Escarpment have support: 12 found, 0.1 expected.

## What the tables cannot say

**Losing marks at random can break too many histories.** With two isolated recordings added together, [six-click runs survived more often](../discoveries/six-in-mixtures.md) than the same number of random losses predicted. Click level helped on nine further pairs. These mixtures do not estimate the wild loss rate.

- **A whale is a direction.** Whales closer than about 6 degrees can run into one row or swap clicks. A high `uneven` can be a sign of that, but nobody knows how many such rows it shows. A whale that is silent for more than a minute or two, or comes back in the next recording, gets a new number. So never add up whales over recordings.
- **No row does not mean no whale.** A row needs about three minutes of steady clicks from one direction that moves by less than 3 degrees in 30 seconds. A whale that is heard more briefly, or swims past close by, can have none. At Wilmington most are missing, as @GusevV1987 pointed out: of 188 recordings in which [#2559](../discoveries/shared-depth-elsewhere.md) gives a whale a depth, 128 have no row here. At Savannah Deep it is 35 of 138, at Blake Escarpment 163 of 1,197. Clicks are beamed forward as well, so a whale that turns away disappears, and noise hides faint ones: compare hours with a like background at one recorder.
- **Some recordings cannot be used.** In 379 of them `noise` is above -40, and no whale could be followed: 234 at `WIL2020-371` between 9 January and 21 July 2021, 143 at `VAC2019-510` between 26 October 2019 and 14 July 2020. And at `VAC2018-506` the delays stop fitting the array at about 21:30 on 26 June 2018. Before that day the middle `fit` is 94, from then on 26. Do not count these as hours without whales.
- **The recordings are chosen.** They are those of [#2069](../theories/failed/start-stop.md): @abarsegov's program listened to the first 45 seconds of the first recording of every hour and took the hours with enough clicks. The folder `hours` shows what was left out. In 702 hours only some of the recordings are here. Without this folder you cannot count whales by hour of the day.
- **Not every open recorder is here.** AEON has 15 more deployments inside the Gulf of Maine, 2021 to 2025, in the same archive (`aeon/audio/aeon2` to `aeon5-wib`). [#2233](../discoveries/gulf-course.md) used some.
- **The same whales may stay for days.** So whales and days are not independent. For a range of error draw blocks of days at each place, not whales.
- **Places are rough.** In a made-up sea where sound runs straight, with errors of 1.5 degrees for both heights together, 0.7 for each alone and 0.3 ms for the delay (standard deviations), and a recorder at 868 m, the middle error is 6% of the range and 20 m of depth at two to three times that depth, 11% and 43 m at five to six times ([trial](../experiments/whale-minutes/trial.txt)). Layers of water bend the sound, which can shift several whales together. In the real sea the depths by two recorders side by side differ by 32 m in the middle case ([below](#which-way-is-up-some-published-directions-were-wrong)).
- **Few whales have a depth at the same time.** Of the 3,310 recordings with two likely whales or more, 829 have two depths in one minute. Compare depths minute by minute, not whale by whale.
- **Codas are not marked,** and many recordings with codas are missing, because these were chosen for hunting clicks. Of the 26 coda-like runs that looked clear in [#1524](../theories/current/adeon-codas.md) 6 lie in them.

## Is a whale found again in a crowd?

We took whales that the tables follow alone, put their clicks among those of other recordings of the same recorder, and looked for them ([program](../experiments/whale-minutes/planted.py), [output](../experiments/whale-minutes/planted.txt)). A whale counts as found if half or more of the clicks that are left of it are in one whale of the result, and half of the clicks of that one are its own.

| Whales already there | Times | Found | Pace within 2% if found | The same by the bearing alone, nearly as in [#1978](../discoveries/shared-pace.md) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1,402 | 89% | 96% | 85%, 92% |
| 1 | 1,494 | 86% | 95% | 82%, 92% |
| 2 | 1,492 | 85% | 94% | 81%, 90% |
| 3 to 4 | 1,320 | 85% | 93% | 78%, 89% |
| 5 to 7 | 607 | 74% | 90% | 66%, 82% |
| 8 or more | 154 | 79% | 92% | 62%, 77% |

We did it 9,022 times with 2,297 clear whales of 31 recorders. The table has only the 6,469 times in which the whale kept 60 steady intervals between the other clicks and the background there. We left out the other 2,553. So this is the rate for clear whales. We did not measure it for faint ones.

**Does the program invent whales?** We gave the clicks of 4,426 recordings random times within 20 seconds, so that the directions stay and the rhythm goes. It then followed 168 whales that do not exist, where the real recordings give 1,624. With 60 steady intervals and `uneven` from 0.5 to 10, none of the invented ones are left, and 1,389 of the real ones.

## Which way is up? Some published directions were wrong

A direction needs the shape of the array and its vertical. The shape is no secret: by the [guide of the makers](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) three arms of 50 cm stand at right angles, one of them upright. @rskvazh found this for the project in [#1060](../theories/failed/adeon-3d-listener.md), @weals-theater tried it on twelve recorders in [#1152](../theories/current/adeon-onsets.md) and @yesetsissenov on the early ones in [#1524](../theories/current/adeon-codas.md). From a few recordings each it did not fit at CHB, HAT, JAX and VAC in one season, and later work fitted shape and vertical to the clicks instead. With all recordings the shape of the guide fits at 30 of the 32 deployments of the tables.

- **The arms** come out at 45 to 53 cm. In the middle recording 96% of the loud clicks fit the array of their recorder. Only at `VAC2018-506` (31%) and `HAT2019-378` (60%) it is under 70%.
- **At `HAT2019-378` hydrophones 3 and 4 are probably swapped.** Everywhere else the three arms meet in hydrophone 3. Here only 4% of the loud clicks of a recording fit such an array, and 59% fit one whose arms meet in hydrophone 4 (middle of 4,487 recordings, arms of 50 cm). The tables use the second.
- **10 of the 32 recorders lean by 3 degrees or more**, three of them not always alike. @abarsegov found the first, `BLE2018-384` ([#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968)). A click and its echo off the surface come down in one upright plane, so the echoes show where up is ([the rule](../experiments/whale-minutes/place.py), [all 32](../experiments/whale-minutes/lean.txt)). In degrees: `WIL2017-511` by 26, from 24 May 2018 by 15; `BLE2018-384` by 3, from 3 October 2019 by 11, from 28 October 2019 by 18, from 5 November 2019 by 24; `WIL2018-504` by 20; `WIL2018-379` by 20; `WIL2019-532` by 18, from 6 April 2020 by 9; `WIL2020-371` by 11; `2023` by 6; `CHB2018-507` by 5; `SAV2019-679` by 4; `SAV2018-505` by 4. The days are the first with enough echoes on the later side of a change, not those on which something moved. Another 7 lean by 1 to 3 degrees, and the tables take that into account too. For the other 15 the mast is taken as upright, because no lean passed the rule.
- **What speaks for these leans.** The horizon, which can only veto a lean: where a recorder leans by 10 degrees or more, 3 to 70% of the half minutes of whales would lie more than 5 degrees below it with the mast, and 0 to 1% do with the lean. The rule asks only that this share does not grow by more than 1 in 100. A second recorder: from 28 October to 16 November 2019 `BLE2019-705` lay beside `BLE2018-384`, 89 m away by our coordinates and about 280 m by #2968, and heard the same whales. The turn between the directions of these whales on both, and the vertical of `BLE2019-705`, give 16.5 degrees from 28 October and 22.8 degrees from 5 November, 1.7 and 3.9 degrees away from our vertical. For 120 whales within 4 km both have a depth in minutes that overlap. It differs by 32 m or less for half of them and by more than 100 m for 6% ([output](../experiments/whale-minutes/two.txt)). And a second person: @GusevV1987 [found](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071450932) 2.9 degrees to August 2019, 10.4 from 3 to 23 October and 17.5 from 28 October to 11 November, which we split in two, with a program of his own.
- **The same from the heights alone.** @abarsegov [noticed](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8072528674) that with straight paths the echoes at `WIL2019-532` fit an upright mast better. But sound is faster in the warm water above, so its paths bend, and an echo comes in steeper than a straight line says. [`heights.py`](../experiments/whale-minutes/heights.py) lets the paths bend and looks for the direction of up for which the height of a click and the delay foretell the height of its echo ([output](../experiments/whale-minutes/heights.txt)). The planes, from which the leans above come, only give the dates on which a lean changes. The program assumes that whales are higher than the recorder, so only recorders deeper than 400 m have a line. It settles in 17 of 21 cases, 0.1 to 4.0 degrees from our vertical, and where we have a lean of 9 degrees or more 0.1 to 3.6. In four cases it does not settle: `WIL2017-511` in both its times, `BLE2018-384` from 5 November 2019 and `SAV2017-510`.
- **For eight days the depths of #2968 agree better.** For whales within 4 km of both recorders, from 28 October to 4 November 2019 half of the depths at `BLE2018-384` agree with `BLE2019-705` within 36 m with our shape and lean (143 whales) and within 12 m with those of @abarsegov (135 whales). From 5 November it is 11 m with ours (43 whales) and 84 m with theirs (7 whales) ([their count](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8073766643)). The second recorder and the heights both put the lean of the first eight days at 16.5 degrees, where our tables have 18.2.
- **At some recorders up is not sure.** Of the clicks of followed whales 56% come from more than 5 degrees below the horizon at `HAT2018-381`, 47% at `JAX2018-494`, 43% at `CHB2018-493`, and 13 to 28% at `CHB2017-507`, `VAC2018-510`, `VAC2019-510`, `2022` and `HAT2019-378` ([all](../experiments/whale-minutes/directions.txt)). Off a slope whales can be deeper than the recorder. Or the recorder leans, and no lean passed the rule. **[Passing ships](whale-north.md#which-recorders-lean-every-ship-tells-near-or-far) show that `HAT2018-381` leans,** by 15 ± 2 degrees, and by 9.5 with the echoes. At `HAT2019-378` and at `VAC2018-510` from March 2019 on they fit a recorder that stands square on the slope. At the others they cannot tell.
- **VAC2017-375 is not in the tables.** Only 33% of its loud clicks had fitted one shape, [80% were asked for](../experiments/adeon/far-first-plan.md#outcome-23-december-2026-0220-utc).

**Published directions.** The verticals of [#2069](../theories/failed/start-stop.md), which other pages use too, were fitted to the clicks. Five of them were upside down (`HAT2018-501`, `BLE2017-501`, `VAC2019-510`, `VAC2018-510` and `JAX2017-504`). That mirrors the bearings, and a test that compares whales of one recorder does not notice it. With our directions half of the clicks of followed whales move by 10 degrees or more in height, or by 5 or more in bearing, at these recorders (up to 300 clicks of each recording, inverted verticals turned round first):

| Recorder | Half of the clicks move by more than, in height | in bearing | Clicks from more than 5 degrees below the horizon, before | now |
| --- | ---: | ---: | ---: | ---: |
| `JAX2018-511` | 34° | 19° | 44% | 6% |
| `HAT2018-501`, was upside down | 24° | 10° | 53% | 3% |
| `HAT2019-378` | 16° | 7° | 35% | 13% |
| `BLE2018-384` from 5 November 2019 | 19° | 1° | 52% | 0% |
| `WIL2019-532` before 6 April 2020 | 12° | 1° | 0% | 0% |
| `BLE2018-384` from 28 October to 4 November 2019 | 11° | 1° | 25% | 0% |

**Which published results does this touch?** 148 of them use these recorders. [The list](../experiments/whale-minutes/studies.md) says for each whether it can matter, and what happens without the doubtful rows.

**Two tests that rest on bearings, again with our directions** ([plan](../experiments/whale-minutes/recount-plan.md), public before the numbers, [output](../experiments/whale-minutes/recount.txt)). **Both stay failed:**

| | As published | With our directions |
| --- | --- | --- |
| [#1782](../theories/failed/shared-course-elsewhere.md): do whales of one recording share a course? From -1 to +1 | +0.06 (-0.12 to 0.32) | +0.17 (-0.01 to 0.43). 95% of strangers stay below +0.23 |
| [#2069](../theories/failed/start-stop.md): a stop and within a minute the start of another whale 30 degrees away or more, pairs beyond chance for 100 stops | +0.4 (-0.1 to 0.9) | +0.5 (-0.1 to 1.0) |
| the same, two starts, 13 degrees apart or more | +1.4 (0.6 to 2.3) | +1.1 (0.3 to 2.0) |
| the same, two stops | +1.0 (0.3 to 1.8) | +0.8 (0.0 to 1.6) |

For #2069 the starts and stops were worked out again at the 12 recorders whose vertical lies more than 10 degrees from ours, as planned. We scored twice, because our first leans were too small. The first score was nearly the same, and both are in the plan. For #1782 @YevgeniyMovsesov had got [+0.19 (0.00 to 0.41)](https://github.com/DenisSergeevitch/whales2human/pull/1782#issuecomment-8025315572) from the sound, with a vertical fitted anew. This is a correction and no new evidence. The sound and the days left out are the same, but some other recordings and days now have two whales.

## Does it give the numbers published before?

| Published | In these tables |
| --- | --- |
| 64,281 starts and stops of clicking at these recorders, [#2069](../theories/failed/start-stop.md) | 64,278 at the same time from the same bearing, with the directions used there |
| 1,069 rows of slow clicks, [#2038](../discoveries/slow-click-listeners.md) | all there, with the directions used there: same beginning, same number of clicks |
| 10,316 half minutes of a whale at 4 recorders, [#1782](../theories/failed/shared-course-elsewhere.md) | all within 3 degrees, with the directions used there |
| Pace of a whale in the same direction and minutes, three tables of AEON, [#2022](../discoveries/shared-pace-north.md) | 4,530 rows, 92 to 93% within 2% |
| the same, five tables of ADEON, [#1978](../discoveries/shared-pace.md) | 3,933 rows, 47 to 79% within 2%, half within 0.6 to 2.2% |
| Time between the pulses of a click, [#1978](../discoveries/shared-pace.md#is-it-size), whales of the same pace in the same recording | 699 rows clear in both, 597 within 0.1 ms |
| Depth and range of a whale in the same direction, [#2559](../discoveries/shared-depth-elsewhere.md), at Blake Escarpment without `BLE2018-384` | 1,621 rows, half within 36 to 68 m and 8 to 13% |
| the same at `BLE2018-384`, published with one vertical for the whole season | 799 rows, half within 61 m and 16% |
| the same at Savannah Deep | 136 rows, half within 37 to 38 m and 8 to 12% |
| the same at Wilmington, `WIL2018-379` | 30 rows, half within 50 m and 24% |

**Somebody else counted too.** @GusevV1987 [followed whales](https://github.com/DenisSergeevitch/whales2human/pull/2986#issuecomment-8071450932) in 872 of these recordings with a program of his own, before we corrected the leans. Of 2,018 clear rows here 89% have a track of his, with bearings that differ by 0.6 degrees in the middle case. The pace of a whole whale agrees within 2% for 51% and within 5% for 78%, for 97% of the 75 with `steady` over 400. That of a single minute agrees within 2% in about half of them. The other way round, 67% of his 1,793 clear tracks have a row here, 87% of the loud and long ones at Blake Escarpment and 19% of those at Wilmington. Whether all of his are whales is open.

The numbers in the table are rows of theirs, and several of them can lie in one whale of ours. `python3 experiments/whale-minutes/check.py` makes the comparisons that need no sound, in a minute, and says how the rows are matched. [Output](../experiments/whale-minutes/check.txt).

## Asked before at these recorders

A pattern that you find in the tables is a lead. It is no confirmation, whatever its p value. For that, freeze a plan and use whales that nobody has looked at in this way: another recorder or season here, if your question is new, or [other recordings](../SOURCES.md) if it is not. **Add your question to this list in your pull request.** Some of these are plans or audits, and some used other recordings of the same devices.

| Question | Where |
| --- | --- |
| Do whales heard together click at a like pace? | [#1978](../discoveries/shared-pace.md), [#2022](../discoveries/shared-pace-north.md), [#2097](../discoveries/shared-hour.md), [#2150](../discoveries/shared-reach.md), [#2310](../discoveries/own-pace.md), [#2564](../discoveries/crowd-pace.md), [#2671](../theories/current/surely-other.md) |
| Do they share a course, a depth, a formation? | [shared course](../discoveries/shared-course.md), [#1976](../discoveries/shared-course-hatteras.md), [#1782](../theories/failed/shared-course-elsewhere.md), [#2233](../discoveries/gulf-course.md), [#2311](../discoveries/own-course.md), [shared depth](../discoveries/shared-depth.md), [#2559](../discoveries/shared-depth-elsewhere.md), [side by side](../discoveries/side-by-side.md), [#1731](../discoveries/shared-course-leverage.md), depth by [distance](../theories/failed/depth-by-distance.md) and by [month](../theories/failed/depth-by-month.md) |
| Do they start, stop or dive together? | [#1523](../theories/failed/dive-follow.md), [#2069](../theories/failed/start-stop.md), [#2558](../theories/failed/dive-in-step.md) |
| Does a whale react to a neighbour? | [#1255](../theories/failed/neighbour-clicks.md), [#1522](../discoveries/group-keeps-course.md), [#1692](../theories/failed/depth-disagreement.md), [#1760](../theories/current/newcomer.md), [#1954](../theories/failed/rank-spacing.md), [#1999](../theories/failed/gap-keeping.md), [#2035](../theories/current/depth-yield.md), [#2229](../theories/current/unseen-turns.md), [#2295](../theories/current/front-rear.md), [#2443](../theories/current/adeon-company-speed.md), [#1789](../theories/current/depth-refresh.md), [#1916](../theories/current/turn-forecast.md), [#1877](../theories/failed/bearing-loss.md), [#2444](../theories/failed/faster-side.md), [#2445](../theories/failed/adeon-company-straightness.md), [#2559](../theories/failed/newcomer-depth.md), [#2562](../theories/failed/descent-asymmetry.md), [#2576](../theories/failed/depth-choice.md), [#2577](../theories/failed/bearing-reversal.md), [#2621](../theories/failed/level-neighbours.md), open: [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), [#2389](https://github.com/DenisSergeevitch/whales2human/pull/2389) |
| What do slow clicks do? Only the three recorders at the Northeast Channel | [#1681](../theories/current/slow-groups.md), [#2038](../discoveries/slow-click-listeners.md), [#2122](../discoveries/slow-click-audience.md), [#2619](../theories/current/slow-click-answers.md), [#2748](../theories/current/slow-two-ways.md), [#2759](../theories/failed/slow-or-silent.md), open: [#2105](https://github.com/DenisSergeevitch/whales2human/pull/2105) |
| Can one hydrophone, or the pulses, tell who clicks? | [#1435](../theories/current/adeon-click-attribution.md), [#1570](../theories/current/id-adeonline.md), [#1857](../experiments/adeon-spacing/README.md), [#1858](../theories/current/adeon-timescale-decay.md), [#2222](../theories/current/adeon-wideband-ipi.md), [#2686](../discoveries/who-clicks.md#a-first-look-in-another-ocean) |
| Time of day, tide, current, instruments | [#1977](../theories/current/tide-depth.md), [#2135](../discoveries/whales-or-instruments.md), open: [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273) |
| How do hunting buzzes end? | [#3287](../theories/current/buzz-ends-in-sound.md) |

## Make it again

`listen.py` streams the sound and keeps no audio, `place.py` measures the arms and the lean of each recorder, `tables.py` makes the tables from what was kept. [Commands](../experiments/README.md#who-clicked-when). They work with the list of recordings of #2069, with [recorders.csv](../experiments/whale-minutes/recorders.csv) and with [moved.csv](../experiments/whale-minutes/moved.csv).

For a recorder that is not here put a line into `recorders.csv`: depth, rate, the hydrophone in which the arms meet, arms of 50 cm, no lean. Write a list of its files as `listen.py files` does for these. Then listen, measure the arms and after them the lean with `place.py`, write both into `recorders.csv`, and make the tables.
