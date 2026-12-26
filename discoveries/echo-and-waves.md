# T-2891 · The echo of a whale's click tells how rough the sea is

25 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#2891](https://github.com/DenisSergeevitch/whales2human/pull/2891) · [Plan](../experiments/echo-and-waves/plan.md) · [Replay](../experiments/README.md#what-the-echo-of-a-click-tells-about-the-sea)

**The rougher the sea, the longer the tail of the echo.** A microphone near the sea floor hears every click of a sperm whale twice, straight and off the sea surface. On 78 recorder days in the Gulf of Mexico, on 71 dates, we measured from the sound alone how long the second one is drawn out, wrote an equation for it, and put both online. Only then did we fetch the wind and the waves of the same hours. The tail follows them: +0.66 with the wind (95% limits 0.46 to 0.80) and +0.78 with the height of the waves (0.66 to 0.87), where 1 is full agreement and 0 is none. It is also nearly as long as the physics of a wavy mirror says. **So on average these echoes meet the sea surface.** The test does not show the path of each echo line, and one echo gives a depth only together with the distance of the whale. So it speaks against a doubt about the depths that were read from these echoes, but does not end it.

This page says nothing about what whales do or mean. It is about how far their second sound can be trusted and used.

**Read again on 26 December** ([#3248](https://github.com/DenisSergeevitch/whales2human/pull/3248)). Our click finder had misread the noise after very loud sounds. With that mended the link is +0.65 with the wind (0.45 to 0.79) and +0.79 with the height of the waves (0.67 to 0.87). The finding stands. This page keeps the numbers of the first reading, and [both stand side by side here](../experiments/gulf-mended/README.md).

![Top: the echo dies away more slowly when the sea is rough. Middle: the length of the tail on 78 recorder days against the wind, near the lines that physics gives. Bottom: the agreement is best with the weather of the same hours, still there one day before, and gone four days off](../experiments/echo-and-waves/figure.png)

*Top: the echo itself. Middle: every recorder day of the test, with nothing fitted. Bottom: the same test with the weather of other hours.*

## Why ask

Whales at these microphones carry no tag. How deep they are is read from the delay between a click and its echo off the surface. [Fast calls and diving](../theories/failed/gulf-fast-start.md) rests on that, and so does the open [#2886](https://github.com/DenisSergeevitch/whales2human/pull/2886) on what others do after a call.

But a flat surface turns a sound upside down, and only about half of these echoes were upside down ([#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730), [#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800)). We found that the sign cannot be read here, because the echo lasts about ten times as long as the click. So a doubt stayed. Do these echoes come from the sea surface at all?

@Tenischev saw a measurement in this. Click and echo are one wave, and the way has changed the second one. **How it is changed should tell what changed it:** the waves at the surface, or the ground at the sea floor. This page takes the waves.

## The idea, step by step

1. A sperm whale's click is short. Nine tenths of its energy pass within a millisecond.
2. A flat sea is a mirror. Its echo is as short as the click.
3. Waves break the mirror into many small ones, each tilted a little. A small mirror off to the side can also send the click to the microphone, if its tilt is right. That way is longer, so its sound comes later. The echo gets a tail.
4. The steeper the waves, the further off such mirrors lie, and the longer is the tail.
5. Wind makes waves steeper. By how much is known from photographs of the sun's glitter on the sea ([Cox and Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf)). Without its finest ripples, a sea under a wind of U m/s has a mean square slope of m = 0.008 + 0.00156 U.

In short, **T = 2 h m / c.** T is the length of the tail, c the speed of sound, and h = R1 R2 / (R1 + R2) comes from the two parts of the way, up to the surface and down to the microphone.

If something else than the sea surface made these echoes, the tail would not know the weather.

## What the weather says

**How to read the table.** 1 means that the longest tails always fall on the windiest days, 0 means no link, −1 the reverse. The limits say where the true number lies with 95% confidence. Only days of the same recorder are compared. **A day is a recorder day:** all encounters of one recorder with less than a day between them. There are 78 of them on 14 recorders. They fall on 71 dates, because some dates were heard at two places.

| What we compare | Link | 95% limits | In plain words |
| --- | ---: | ---: | --- |
| **the tail of the echo and the wind,** the test | **+0.66** | **+0.46 to +0.80** | The stronger the wind, the longer the tail. We gave the days each other's weather by lot, 100,000 times. Not once did it fit as well (p = 0.00001, the plan needed 0.01) |
| the tail of the echo and the height of the waves | +0.78 | +0.66 to +0.87 | The higher the waves, the longer the tail. This link is closer still |
| the click itself and the wind, a control | −0.74 | −0.85 to −0.60 | We expected 0, because the click never meets the surface. Noise hides its weak end, so it looks shorter in wind. Noise shortens the echo too, so it cannot make the first line |
| the noise of the sea and the wind, a check | +0.77 | +0.63 to +0.87 | Wind is known to make the sea louder. So we took the weather of the right place and hours |

| When the sea gets twice as steep, the tail grows | |
| --- | ---: |
| measured | 2.05 times (1.66 to 2.57) |
| by the equation above | 2 times |
| by the full calculation, whales 300 to 900 m deep | 1.5 to 1.9 times |

*Only the first line of the first table had a vote ([output](../experiments/echo-and-waves/compare.txt)).*

**The echo feels the sea, not the wind.** We had expected a weaker tie with the height of the waves, and it is the stronger one. On days of the same wind, higher waves still go with a longer tail (+0.59). On days with waves of the same height, the wind adds little (+0.25). Waves need hours to grow, and so the wind that fits best is the one of six hours before (+0.71). All this was seen after the test ([output](../experiments/echo-and-waves/afterwards.txt)).

**The length itself fits too, nearly.** The equation of the plan is good for an echo that comes back steeply. For a whale kilometres away we have to sum over the whole surface around the mirror point ([program](../experiments/echo-and-waves/length.py)). With the measured slopes of the sea and nothing fitted, an echo 200 ms after its click should have a tail of 4.4 ms if the whale is 300 m deep, up to 7.0 ms if it is 900 m deep. We measure 4.7 ms in the middle. This too came after the test ([output](../experiments/echo-and-waves/length.txt)).

## What else could explain it

- **Noise.** Wind also makes noise. And the click itself, which never meets the surface, gets shorter when it blows (−0.74), where we had expected no change. That is our measure and not the sea: noise covers the weak end of a sound. So we laid noise over 17 quiet encounters. With 6 dB more, the tail of the echo becomes 0.95 times as long (0.80 to 1.11) and that of the click 0.59 times (0.36 to 1.07). With 12 dB more, both lose more than half ([output](../experiments/echo-and-waves/more_noise.txt)). Noise makes tails shorter, so it works against the finding and cannot make it. On days of the same noise the tail still goes with the wind (+0.39) and with the waves (+0.66).
- **Slow weather.** Weather lasts for days, so even a wrong pairing could look right. The weather of the last hours fits best: +0.71 with the wind of six hours before, +0.78 with the waves of the same hour. The weather of one day before fits nearly as well (+0.53 and +0.58), that of one day after less (+0.16 and +0.33). Two days off it is +0.26 to +0.35, three to ten days off −0.07 to +0.29 ([output](../experiments/echo-and-waves/afterwards.txt)). So the tail knows the weather of its own day and the one before, not the exact hour.
- **Place, season, loudness.** Only days of one recorder are compared with each other. Less a steady change over its months, the agreement with the waves is +0.76. On days when the clicks stand out equally it is +0.78.
- **Other whales in other weather.** Deeper and more distant whales have longer tails. The delay of the echoes does not go with the waves (+0.10), and the measure takes it out. The distance is not known. When it is noisy only near whales are heard, and at the same delay their tails are shorter by the calculation. That too works against the finding.
- **One program.** A second one shares no line with the first and fits nothing. It takes the mean delay of the energy after the echo begins. It finds +0.57 with the wind and +0.59 with the waves, p = 0.0001 each ([output](../experiments/echo-and-waves/second.txt)).
- **One reading of the sound.** @GusevV1987 [read it again](https://github.com/DenisSergeevitch/whales2human/pull/2891#issuecomment-8074730344) with a program of their own, from the recordings and not from our tables: twelve of the 83 encounters, six with a calm and six with a rough sea, chosen by the waves and not by the tails. The agent that measured saw no date, weather or tail. For each of the twelve it finds nearly our tail, .85 to 1.06 times as long, and puts them in nearly the same order (rank .99). The rougher sea has the longer tail in five of six pairs with their own echo lines and in six of six at ours. By their plan five of six alone would not be enough. **One step they do not confirm:** we take out that the tail grows with the delay, to the power .51, and in these twelve they find .10 (−.27 to .37). Twelve encounters chosen for contrast say nothing on how strong the link is over all days.

## What it does not give

- **Not the path of a single echo.** The link is an average over days. Whether one given line came by the sea surface needs a whale with a depth tag near such a recorder. [T-2800](../theories/current/echo-direction.md#in-the-gulf) keeps that question open.
- **No wind gauge yet.** The wind of a day, read from the tail, is off by 1.4 m/s in the middle. The usual wind of the place is off by 1.5. What is missing is the distance of the whale, which makes the tail longer too.
- **No buoy was read.** The weather is ERA5, which a model computes from the observations of the world, on a grid of a quarter of a degree.
- **Winds of 1 to 10 m/s, one sea, one kind of recorder.** Nothing here is about storms.

## Of use to others

- **The late second arrival of a click is worth using** at this kind of recorder. On average it is an echo off the sea surface. For a depth in metres one also needs the distance. Do not ask for its sign. Look at its length.
- **How wide to look.** Half of the energy of an echo comes in the first 3.0 ms when the sea is calm and in 4.3 ms when it is rough, nine tenths in 10.6 and 13.3 ms. A program that looks for a spike of one millisecond throws most of it away.
- **Every minute of every echo line** is in [pieces.csv](../experiments/echo-and-waves/pieces.csv), 14,565 in all, with its delay, drift and tail. The recordings around the encounters are pinned by SHA-256 in [recordings.csv](../experiments/gulf-fast-start/recordings.csv), so anybody can open them and measure again. [waves.csv](../experiments/echo-and-waves/waves.csv) and [weather.csv](../experiments/echo-and-waves/weather.csv) have the 83 encounters.
- **The curves behind the lengths** are in [courses.csv](../experiments/echo-and-waves/courses.csv): for each of the 83 encounters the mean course of the click and of the echo, step by step. Anybody can fit them again. So far there are four such fits, two of ours ([output](../experiments/echo-and-waves/courses.txt)) and two by the maintainer ([review](https://github.com/DenisSergeevitch/whales2human/pull/2891#pullrequestreview-6508937526)):

  | Fit to the mean curves | with the wind, ours | theirs | with the waves, ours | theirs |
  | --- | ---: | ---: | ---: | ---: |
  | each echo where its line is | +0.60 | +0.63 | +0.67 | +0.69 |
  | the beginnings of all echoes laid together | +0.47 | +0.57 | +0.64 | +0.73 |

  All four are lower than minute by minute (+0.66 and +0.78). The link with the wind loses most when the beginnings are laid together. Its sign never changes.

## Next

- **The sea floor.** The microphone hangs 10 m above it. So every click also comes once more off the bottom, up to 13 ms later. How strong that copy is should tell mud from sand. Its delay gives the angle to the whale, and with the echo off the surface the distance and the depth. Then the tail can be computed whale by whale. This gets its own plan before any map of the sea floor is opened.
- **Finding faint whales.** Click, copy and echo with the right width make one shape. Does looking for that shape find more whales, at the same number of false finds?

## Closest results, and thanks

- **The doubt and the echo lines:** @crimeacs in [#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730) and [#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800), which also shows on a tag that the drift of an echo tells diving from rising.
- **Whales and wind:** [T-1609](../theories/failed/wind.md) by @boris-timofeenko asked whether calls change with the wind. No change was seen.
- **The physics:** [Cox and Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf) for the slopes, [Thorsos 1984](https://apps.dtic.mil/sti/tr/pdf/ADA150115.pdf) for the drawn-out echo under water, [Barrick 1968](https://doi.org/10.1109/TAP.1968.1139220) for the sum over the surface. We found no earlier work that reads the sea from the echoes of whale clicks.
- **Sound:** BOEM, Cornell University and WHOI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). **Weather:** ERA5, Copernicus Climate Change Service and ECMWF ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)), as served by Google ([SERA5G](../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5)).
