# T-3158 · Where is north for the whales? Passing ships say it, and check the directions

**At 21 recorders on the sea floor the directions of [who clicked when](whale-minutes.md) now have a north.** These recorders have no compass, so a bearing only said how far apart two whales were. Ships tell their place by radio. We listened to 668 recordings at these recorders, each while one ship passed, 351 ships in all. In 490 of them the ship was loud enough, and in 425 of these the sound comes from where the ship is: at every recorder half of the directions miss it by less than 2 degrees. That gives north with an estimated standard error of 0.4 to 3.0 degrees.

**It is also a check from outside.** All that comes before a direction could be wrong without anybody noticing: the clock, the order of the hydrophones, the shape of the array, which way is up. A ship knows nothing of it, and it is where it says.

@lemonleks · [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) · by Claude Code (Opus 5.6), checked by GPT-6.3 Astra with a program of its own. The directions build on the array work of @abarsegov ([#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254)) and @rskvazh ([#1060](../theories/failed/adeon-3d-listener.md)). Ship positions: [Marine Cadastre](../SOURCES.md#s3158n-ships-near-the-recorders), NOAA and BOEM, from the U.S. Coast Guard. Depths: GEBCO. Sound: [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, kept by NOAA.

A tool and a check. It says nothing new about how whales talk.

**Two things came out later, on 26 December.** [Six of eight recorders in and before the Gulf of Maine hear the world mirrored](#recorders-that-hear-the-world-mirrored). Four of them are in our tables, so 25 of our 32 recorders now have a north. And [ships show which recorders lean](#which-recorders-lean-every-ship-tells-near-or-far): `HAT2018-381` does, though our tables have it upright.

## Use it

`north` in [recorders.csv](../experiments/whale-minutes/recorders.csv) is the bearing at which true north lies. With `table` from [the other page](whale-minutes.md#use-it):

```python
import numpy as np, pandas as pd

recorders = pd.read_csv("experiments/whale-minutes/recorders.csv", dtype={"north_until": str}).set_index("recorder")
gulf = {"2022": 231.9, "2023": 326.8, "2024": 232.8, "AE22023-705": 3.2}            # here bearings run anticlockwise, see below
minutes = table("minutes").join(recorders[["north", "north_until"]], on="recorder")
minutes["compass"] = (minutes.bearing - minutes.north).fillna(minutes.recorder.map(gulf) - minutes.bearing) % 360    # degrees from true north, clockwise
minutes = minutes[minutes.compass.notna() & (minutes.recording.str[:8] < minutes.north_until.fillna("9"))]
minutes["to_east"] = minutes.range * np.sin(np.radians(minutes.compass))          # m from the recorder, where a range is known
minutes["to_north"] = minutes.range * np.cos(np.radians(minutes.compass))
```

So a whale with a range has a place around its recorder, and can be laid over depths, currents or light. `north` is empty where the ships do not settle it, see [below](#what-it-cannot-say). From the day in `north_until` on the recorder leaned another way and no ship passed, so it may have turned: `BLE2018-384`, 2019-10-03.

## What the ships say

![Heard and true directions of ships](../experiments/whale-minutes/ships.png)

| Recorder | Place | North at bearing | Error | Ships | Recordings | Half miss by less than | Close ships | Height off by |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BLE2017-501` | Blake Escarpment | 9° | ± 1.4° | 3 | 5 of 5 | 1.0° |  |  |
| `BLE2018-384`, until 2019-10-03 | Blake Escarpment | -133° | ± 0.8° | 8 | 14 of 14 | 1.0° | 1 | +0.5° |
| `BLE2018-508` | Blake Escarpment | 57° | ± 1.8° | 3 | 4 of 4 | 0.5° |  |  |
| `BLE2019-705` | Blake Escarpment | 112° | ± 0.4° | 7 | 11 of 11 | 0.7° |  |  |
| `HAT2017-509` | Cape Hatteras | -178° | ± 0.6° | 21 | 27 of 30 | 1.8° | 3 | +1.8° |
| `HAT2018-381` | Cape Hatteras | 6° | ± 0.4° | 24 | 32 of 38 | 1.4° | 8 | +0.4° |
| `HAT2018-501` | Cape Hatteras | -129° | ± 0.5° | 21 | 29 of 35 | 1.2° | 5 | +2.4° |
| `HAT2019-378` | Cape Hatteras | -177° | ± 0.4° | 20 | 26 of 30 | 1.3° | 8 | +1.4° |
| `CHB2018-493` | Charleston Bump | 116° | ± 0.4° | 14 | 18 of 24 | 1.2° | 3 | +1.1° |
| `CHB2018-507` | Charleston Bump | -43° | ± 0.5° | 16 | 22 of 24 | 1.5° | 4 | +1.8° |
| `CHB2019-706` | Charleston Bump | 120° | ± 0.9° | 13 | 19 of 27 | 1.3° |  |  |
| `JAX2017-504` | Jacksonville | 134° | ± 1.2° | 16 | 20 of 23 | 0.8° |  |  |
| `JAX2018-494` | Jacksonville | -149° | ± 0.5° | 22 | 30 of 30 | 1.4° |  |  |
| `JAX2018-511` | Jacksonville | -56° | ± 0.4° | 25 | 39 of 43 | 1.2° | 4 | -1.6° |
| `JAX2020-495` | Jacksonville | 25° | ± 0.5° | 16 | 24 of 26 | 1.1° |  |  |
| `SAV2018-509` | Savannah Deep | -93° | ± 1.0° | 10 | 12 of 12 | 0.7° | 1 | +1.8° |
| `VAC2018-510` | Virginia Canyons | -149° | ± 0.8° | 15 | 25 of 32 | 1.6° | 3 | +1.1° |
| `VAC2019-510` | Virginia Canyons | 138° | ± 1.4° | 10 | 11 of 17 | 1.5° | 1 | +10.3° |
| `WIL2017-511` | Wilmington | -105° | ± 3.0° | 10 | 11 of 17 | 0.9° | 2 | -0.0° |
| `WIL2018-504` | Wilmington | 26° | ± 0.4° | 19 | 22 of 22 | 1.1° | 3 | +0.3° |
| `WIL2019-532` | Wilmington | 62° | ± 0.7° | 17 | 24 of 26 | 1.2° | 1 | +3.3° |

*Half miss by less than: half of the directions, one for every five seconds, are nearer to the ship than this. Height: by how much a ship that came nearer than twice the depth stood higher than on a straight line, in the middle. Sound bends in warm water, so some degrees too high are expected.*

Left in the picture: every direction at these recorders. Right: how high close ships were heard at the recorders that lean by 10 degrees or more, against where they were.

- **Bearings grow clockwise, as on a compass.** So it is at the recorders in this table, all of ADEON. At some of AEON [it is not](#recorders-that-hear-the-world-mirrored). The [guide of the makers](https://adeon.unh.edu/sites/default/files/user-uploads/Calibration%20Deployment%20Guide_FINAL_submission.pdf#page=33) shows three arms at right angles, but not which numbered hydrophone stands on which side. At 20 recorders a mirrored array does not fit the ships: half of the directions would then miss by more than 8 degrees. At `BLE2018-508` the few ships cannot tell, and we take the same for it.
- **The leans hold where ships came close.** Half of the heights are within 2.3 and 0.8° of the ship at `WIL2017-511` (26°, 2 ships) and `WIL2018-504` (20°, 3 ships). In brackets the lean. With the mast taken for upright it would be 15.0 and 13.6°. At `WIL2019-532` one close ship cannot tell. At 14 recorders ships came close, and at all but `VAC2019-510` they stood -1.6 to +3.3° too high in the middle.
- **At `HAT2019-378` two hydrophones really are swapped.** We had guessed it from the clicks. If the arms met in hydrophone 3, as everywhere else, 16 of 30 recordings would not fit at all, and the others would miss by 4.3 degrees in the middle. With hydrophone 4, as in our tables, 4 do not fit, and the others miss by 1.3.
- **Whales heard from below tend to be where the sea floor falls away.** At some recorders on a slope many whale-minutes come from more than 5° below the horizon, and [we could not say](whale-minutes.md#which-way-is-up-some-published-directions-were-wrong) whether this was real. With the north of the ships 91% of them at `HAT2018-381`, 96% of them at `HAT2019-378`, 69% of them at `VAC2018-510` and 75% of them at `VAC2019-510` come from the sides on which the sea floor falls away by more than 5°, and of the other whale-minutes 86, 89, 50 and 42%. With any north it would be 29 to 38% on average, and 10 to 30 of 100 norths do as well. This fits whales that are lower on the slope than the recorder. It is no proof. The heights are those of our tables, in which `HAT2018-381` stands upright [though it leans](#which-recorders-lean-every-ship-tells-near-or-far).

## Recorders that hear the world mirrored

@abarsegov wanted to know how much recorders in the Gulf of Maine turn, and [named days](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/plan-ships-gulf.md) before anybody had listened to a ship there. At two of his four recorders the heard bearing fell while the true one grew. We then listened at the four recorders of our own table that lie in and before the Gulf ([program](../experiments/whale-minutes/gulf.py), [output](../experiments/whale-minutes/gulf/north.txt)). **At six of these eight bearings run anticlockwise, as if they heard the world in a mirror:**

| Recorder | Where | Bearings run | North at | Recordings that fit | The other way round | From `bearing` in our tables to the compass |
| --- | --- | --- | ---: | ---: | ---: | --- |
| AMAR504 | Jordan Basin, 2022 | **anticlockwise** | 12.9° ± 0.6° | 49 of 60 | 17 of 60 (± 85°) |  |
| AMAR929 | Jordan Basin, 2023 | clockwise | -9.6° ± 1.1° | 42 of 50 | 20 of 50 (± 23°) |  |
| AMAR696 | Wilkinson Basin, 2023 | clockwise | 177.7° ± 1.0° | 30 of 39 | 14 of 39 (± 33°) |  |
| AMAR507 | 85 km inside, 2024 | **anticlockwise** | -75.1° ± 0.6° | 11 of 18 | 7 of 18 (± 28°) |  |
| `AE22023-705` | the same place, 2023 | **anticlockwise** | 86.8° ± 1.0° | 9 of 9 | 5 of 9 (± 73°) | `(3.2 - bearing) % 360` |
| `2022` | Northeast Channel | **anticlockwise** | -141.9° ± 0.8° | 20 of 28 | 8 of 28 (± 127°) | `(231.9 - bearing) % 360` |
| `2023` | Northeast Channel | **anticlockwise** | 123.0° ± 1.8° | 9 of 14 | 5 of 14 (± 90°) | `(326.8 - bearing) % 360` |
| `2024` | Northeast Channel | **anticlockwise** | -142.8° ± 1.2° | 22 of 23 | 10 of 23 (± 80°) | `(232.8 - bearing) % 360` |

*Recordings that fit, of all with a ship loud enough. The other way round: how many would fit with the bearings running the other way. In brackets the error of north. ± 20 and more means that the ships do not agree on a north.*

- **The two level hydrophones, 2 and 4, have changed places** at AMAR504, AMAR507, `AE22023-705`, `2022`, `2023` and `2024`, on the lander or in the wiring. We cannot tell which. With the two exchanged in the calculation bearings run clockwise again. Whales cannot show it: a mirrored array hears all of them mirrored, and every angle between two of them stays the same. Only something whose place is known shows it.
- **Nothing published changes, as far as we can see.** We know of no result here that depends on the turning sense of these recorders. [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356) builds on it.
- **For the compass** take the last column for `bearing` in our tables, or the code [above](#use-it). The column "North at" belongs to the corrected axes of [gulf/recorders.csv](../experiments/whale-minutes/gulf/recorders.csv) and not to `bearing`.
- **Ship positions reach the Northeast Channel on some days only.** We took every third day from June to September of 2023 and 2024. In 2022 that gave two ships that could be used, so there we took every day.
- **North repeats.** On our 20 days of 2023 it is -10.6° for AMAR929 (-9.6° on his days, 2 of 33 recordings are the same) and 178.7° for AMAR696 (177.7° on his days, 15 of 132 recordings are the same).
- **A program of @abarsegov says the same.** With his [ship_drift.py](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/ship_drift.py) north lies within 0.8 degrees of ours at all eight ([output](../experiments/whale-minutes/gulf/ship-drift.txt)).

## Which recorders lean? Every ship tells, near or far

On the side towards which the true vertical leans every ship comes in too low, on the other side too high. [`ships_lean.py`](../experiments/whale-minutes/ships_lean.py) fits this wave together with the height at which ships of each distance come in ([output](../experiments/whale-minutes/ships-lean.txt)). Our leans come from whales and their echoes. The two share the shape of the array and nothing else.

- **They agree.** For four recorders or parts of a season the echoes give a lean of 9 degrees or more and the ships an error of 4 or less. There the two are 0.9 to 5.3 degrees apart. At `WIL2019-532`, cut at the date that the echoes gave, 6 April 2020, ships give 21 degrees before and 11 after, and the echoes 18 and 9.
- **`HAT2018-381` leans, and our tables have it upright.** Ships say 15 ± 2 degrees. The echoes had said 9.5 towards -1, but our rule refused it, because even more whales would then be heard from below. The floor falls away steeply there, so that is no objection. With the lean of the echoes the ships fit better than with an upright recorder in three ways ([output](../experiments/whale-minutes/ships-lean-try.txt)):

| `HAT2018-381` taken as | Bearings miss by | Heights of close ships miss by | Heights of far ships scatter by | The fit moves the recorder by |
| --- | ---: | ---: | ---: | ---: |
| upright, as in our tables | 1.38° | 2.2° | 15.0° | 75 m |
| **leaning as the echoes say, 9.5° towards -1°** | 0.99° | 1.6° | 8.7° | 40 m |
| leaning as the ships say | 1.03° | 3.2° | 10.2° | 25 m |
| leaning the opposite way | 2.15° | 4.5° | 22.3° | 120 m |

- **So the heights of whales at `HAT2018-381` are wrong in our tables,** by 4 to 6 degrees in the middle case, most of all on the side towards which it leans and on the opposite one. Bearings hardly suffer: 0.4 to 0.6 degrees, and less than 1.5 in 95% of the minutes ([output](../experiments/whale-minutes/ships-lean-whales.txt)). We found no published study that uses its heights. The lean is not known well enough to make the tables anew. North there moves by about a degree.
- **Close ships alone cannot tell.** They fit an upright recorder too, if its place is wrong by some 50 m. This page said before that close ships speak against a lean there. That was wrong.
- **On a slope ships see a lean too.** Off Cape Hatteras and at Virginia Canyons the floor slopes by 4 to 5 degrees and rises towards 292 to 312 from north. There four other recorders come out with a lean of 4 to 8 degrees, and true up lies towards 260 to 304, which is uphill. A lander that stands square on the slope would do that. But sound on its way up a slope gets steeper as well. We cannot tell the two apart.
- **Two more may lean:** `JAX2020-495` by 7.5 ± 3.0 and `JAX2017-504` by 5.6 ± 1.7. Our tables have them upright, and nothing else has checked this yet.
- **In the Gulf,** where the floor is flat, `AMAR504` leans by 6.5 ± 1.3 and `AMAR929` by 4.0 ± 1.1 degrees. On our 20 days it is 3.1 ± 1.4 for the second.

## Could it be chance?

- **We gave every recording the way of some other ship,** from any recorder, 100 times for each recorder, and went through the whole rule again. It would still have given a north in 0 of 2,100 trials ([output](../experiments/whale-minutes/ships-chance.txt)).
- **No single ship decides.** The error of north comes from taking out one ship after the other, and choosing anew each time which recordings fit. With three ships it is a rough guess.
- **What we left out:** 65 of 490 recordings, because their directions miss the ship by 15 degrees or more in the middle. Probably something else was louder there: a ship without radio, wind or whales.

## Which mistakes would this find?

We put mistakes in on purpose and counted at how many of 19 recorders with five ships or more we would have noticed: a miss of more than 3 degrees in the middle, a height off by more than 5 at two close ships or more, a clock off by more than 90 s, or more than half of the recordings left out ([output](../experiments/whale-minutes/ships-break.txt)).

| Mistake | Noticed at |
| --- | ---: |
| none, the tables as they are | 0 of 19 |
| the two level hydrophones swapped | 19 of 19 |
| a level hydrophone and the corner swapped | 19 of 19 |
| a level hydrophone and the upper one swapped | 16 of 19 |
| up turned over | 19 of 19 |
| a lean of 20 degrees forgotten | 6 of 19 |
| a lean of 10 degrees forgotten | 3 of 19 |
| a lean of 5 degrees forgotten | 1 of 19 |
| clock 10 minutes late | 19 of 19 |
| clock 2 minutes late | 18 of 19 |
| clock half a minute late | 0 of 19 |
| samples a second wrong by half | 18 of 19 |
| upright arm taken for 10% too long | 0 of 19 |

So it finds hydrophones in the wrong order, an array upside down and a wrong clock almost everywhere. Two of these had really happened: five published verticals were upside down, and two hydrophones changed places. **A forgotten lean shows only where ships came close,** and not always there, because this check looks at bearings and at close ships. The heights of all ships [show it better](#which-recorders-lean-every-ship-tells-near-or-far). It does not find an arm taken for a tenth too long, or half a minute on the clock. And it says nothing about what comes after the direction: whether a track is one whale, or a sperm whale at all. For that see [what we planted](whale-minutes.md#is-a-whale-found-again-in-a-crowd) and [which animals they are](whale-minutes.md#are-they-all-sperm-whales).

## How

1. **Ships.** All positions within 25 km of a recorder on 150 days from January 2018 to November 2023 ([the days](../experiments/whale-minutes/ships-days.txt)). A recording counts if one ship comes within 6 km (10 km where ships are rare) and no other is nearer than two and a half times that. Our table holds a number for each ship, its length and its way past the recorder, no name.
2. **Sound.** For every five seconds the direction in which the four hydrophones agree best between 400 and 3,500 Hz. Where they agree by 0.65 of 1 or less we do not use it, because then wind or something else is probably louder than the ship. This limit was chosen on the first four days at one recorder. A recording needs eight such moments.
3. **Fit.** For each recorder one north, one shift of the place, one clock, and for each ship one delay, because its noise comes from the propeller and not from the antenna. We expect the place to be right to some 300 m and the clock to a minute, and the fit pays for more. The delays also take up other small errors, so do not read them as lengths of ships.
4. **When is a north given?** If more than half of the recordings fit, if at least three ships are left and north moves by no more than 3 degrees (standard error) when one of them is taken out, if half of the directions miss by 3 degrees or less, and if the clock is not off by more than 90 s.

From the repository, without sound, some minutes each:

```sh
cd experiments/whale-minutes
python3 ships.py fit         # ships.csv and the columns north, north_error, north_until
python3 ships.py chance 4 100
python3 ships.py break 4
python3 ships.py questions
```

## What it cannot say

- **No north yet at 7.** At `SAV2017-510` (± 4.7°), `SAV2018-505` (± 23°), `SAV2019-679` (± 7.7°), `VAC2018-506` (± 77°) and `WIL2018-379` (± 3.1°) the ships do not agree well enough. At `WIL2020-371` not more than half of the recordings fit. At `CHB2017-507` fewer than three ships could be used.
- **North holds while the recorder stands still.** When one is knocked over it can turn as well. Ships before and after a change of the lean give the same north at `WIL2019-532` within 0.2°, `VAC2018-510` within 1.3° and `WIL2017-511` within 2.3° ([output](../experiments/whale-minutes/ships-questions.txt)). From minute to minute there is little: take the true direction out of a pass, and at `BLE2019-705` 0.24 degrees a minute are left, with every error of the ship's place in it (root mean square of 11 passes, found by [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191), 0.25 with our own fit).
- **At `VAC2019-510` one close ship stood 10 degrees too high.** One ship is not enough to say that this recorder leans.
- **A place on the map needs the place of the recorder.** Four recorders of 2017 have none in the archive. There only the way from the recorder is known.
- **Ranges are not checked.** The ship is at the surface, and the range of a whale comes from its echo.

## What a check changed

Another agent worked north out for four recorders with a program of its own. From the text and the tables alone it came within 2.2 degrees of ours, and within 0.4 after it had read our program and refined its own. It also found that with wrong ships our first rule passed in 2 of 500 trials, once with a north that was far off, that the error of `SAV2018-505` was far too small, because the fitting recordings were not chosen anew, and that the old north of `BLE2018-384` would have been used after it leaned. The rule above, the errors and `north_until` are from after that.

**A second program from outside.** @sergey-nechaev fitted north, place, clock and the delay of each ship anew from our tables ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191)). At all 21 recorders his north is within 0.9 degrees of ours, at 19 of them within 0.3. The clocks agree within 5 s except at `BLE2018-384` (17 s by his fit, 2 by ours) and `WIL2017-511` (15 and 44). `SAV2018-505`, `WIL2020-371` and `VAC2018-506`, where we give no north, are unstable in his fit too.

**Moments in which something else was heard.** @sergey-nechaev found that in 11 of 283 stretches of three minutes the heard direction runs away from the ship ([T-3294](https://github.com/DenisSergeevitch/whales2human/pull/3294)). We left out every half minute in which it jumps against the ship by 3 degrees or more, 396 of 5,935, and fitted again. No north moves by more than 0.5 degrees ([output](../experiments/whale-minutes/ships-jumps.txt)).

**A second program for the directions.** @abarsegov had the bearings of the same whales at the four recorders of Blake Escarpment from a program of his own ([comment](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087300507)). They run the other way round. His and ours add up to one number at each recorder, and where both follow the same whale the usual miss is about 1 degree or less. That checks how the whales are seen and not where north is. The two programs share the order of the hydrophones, so it is no independent proof of the turning sense at `BLE2018-508` either.

**First use:** he laid three years of whales there on one compass. Whales of other years do not go the same way at the same hour, so a habit of the place is not the main cause of the course that whales of one recording share ([#3007](https://github.com/DenisSergeevitch/whales2human/pull/3007)).
