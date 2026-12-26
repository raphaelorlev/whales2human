# T-2150 · Hunting whales 3 km apart click at a similar pace too

**Two sperm whales that hunt 3 km apart or more click at a similar pace.** This held in a frozen test on two seasons at one site: +0.41 (+0.16 to +0.92), where 0 means no relation. So the likeness is not only one between closest neighbours.

**Their course passed the same test, +0.91 (+0.16 to +1.73), but on narrow ground.** Only whales on different sides of the recorder show it: 90 degrees apart or more +1.14 (+0.38 to +2.32), less than 90 degrees -0.86 (-2.86 to +0.16). Without its two heaviest days it is +0.42 (-0.11 to +0.73), and if every day counts alike the interval starts at zero ([output](../experiments/moves-together/limits.txt)). We do not claim that far whales in general share a course.

**Whether closer whales are more alike is open.** The difference between whales within 1.5 km and those beyond 3 km is -0.06 for pace, but anything from -0.45 to +0.21 fits. For course the test could hardly have seen one.

**Most of it is what the place has in common for an hour or two.** Take out what whales in other recordings within two hours foretell, and little is left at either distance: [pace +0.06 near and +0.05 far](../experiments/moves-together/weights.txt). Any value that the whole site shares gives this picture, from one big group or common prey to the sound conditions at the recorder. We cannot tell which.

> **One lander tilted, noted on 2026-12-25.** The numbers of 2018-2019 rest nearly all on a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right verticals far whales give +0.68 (0.32 to 1.11) for course and +0.27 (0.14 to 0.44) for pace over all three seasons, not +0.70 and +0.30. In the [table of depths](#depth-for-the-record) 2018-2019 becomes +0.26 (0.06 to 0.50) and not +0.38. The planned test had other landers and does not change.

**How far it reaches is open.** Inside the Gulf of Maine whales at two stations 85 km apart or more show no common pace, +0.03 (-0.03 to +0.10). But two whales heard together there are not shown to share one either, [+0.22 (-0.15 to +0.58)](#the-same-question-inside-one-sea-basin), so no drop is shown. Off the coast they do, +0.33 against +0.05, but [that difference hangs on how days are weighed](#how-far-at-most-the-next-station). Between 5 and 85 km we know nothing.

**It shows no contact between whales**, and rules none out.

> **Corrected on 2026-12-23 after review.** The page had said that whales 3 km apart are "as alike as close neighbours" and that this is "not a matter of close company". A test that finds no difference does not show that there is none, as @RenatBogdanov and @siriusfreak pointed out. @GusevV1987 found a fault in our ranges. With [the right range](#the-range-was-slightly-wrong) all verdicts stay. After the review of @DenisSergeevitch on 24 December the page leads with the pace and with the corrected numbers, and the title no longer names the course.
>
> **Corrected again on 2026-12-24.** The second and third test called every two rows of one recording "two whales for certain". A whale that falls silent and starts again gives two rows. @DenisSergeevitch found this. With pairs that were heard at the same time the third test is **not confirmed**, and the second gets a little weaker. The first test had left such pairs out from the start.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/moves-together/reach-plan.md) frozen in 46ad075bb before any likeness was sorted by distance in the two test seasons. The seasons had been used before for other questions. @siriusfreak [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2150#pullrequestreview-6481278882) both tests off the coast from our tables with their own code and got every number.

![Likeness of course and of click pace by the distance between two whales of one recording. It does not fall with distance. Whales of other days show none at any distance.](../experiments/moves-together/reach.png)

## The test

A seafloor lander tells the direction and the distance of every whale. We took two whales of one recording, heard at the same time and at least 15 degrees apart, so they are certainly two. Likeness is 0 for none and about 1 for the same.

| 97.5% intervals, 2017-2018 and 2019-2020 | Closer than 1.5 km | 3 km apart or more | Near less far |
| --- | --- | --- | --- |
| Course | +0.48 (+0.18 to +0.77), 203 pairs | **+0.91 (+0.16 to +1.73)**, 210 pairs | -0.44 (-1.30 to +0.37) |
| Click pace | +0.35 (+0.15 to +0.62), 315 pairs | **+0.41 (+0.16 to +0.92)**, 425 pairs | -0.06 (-0.45 to +0.21) |

With the [right range](#the-range-was-slightly-wrong) ([output](../experiments/moves-together/range-fix/reach-test.txt), [checks](../experiments/moves-together/range-fix/reach-after.txt)).

| Prediction | Verdict |
| --- | --- |
| Whales 3 km apart are alike in course and in pace | **Held for both as planned**, for course on narrow ground |
| Closer whales are not more alike | **Undecided.** No difference shown, none excluded |

2018-2019, where the plan was made, gave the same: pace +0.18 near and +0.21 far ([output](../experiments/moves-together/reach-development.txt), [test](../experiments/moves-together/reach-test.txt)). Whales of other days at the same distances give -0.04 to +0.01.

**The test can see closeness in pace, hardly in course.** We gave a shared part of 40% to close whales only, [200 times](../experiments/moves-together/reach-plants.txt). For pace near less far is then +0.35 on average (+0.16 to +0.54 in 90% of runs), and the test sees it in **84%** of them. @DenisSergeevitch finds +0.33 and 75% in 60 runs of their own. For course it sees it in **30%** only. With nothing planted it is seen in 2 to 3%. An earlier version of this page showed one planted run with +0.45, which was a lucky draw.

## The range was slightly wrong

@GusevV1987 [saw](https://github.com/DenisSergeevitch/whales2human/pull/2150#issuecomment-7996838637) that our programs turned the horizontal range into a horizontal range a second time. It makes near whales nearer, half of them by less than 2%. The [correction](../experiments/adeon/range-fix.md) of the programs is [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), merged on 25 December. The tables in `range-fix/` can be made again with it. The table above and the figure have the right range. **As first scored:**

| 97.5% intervals | Closer than 1.5 km | 3 km apart or more | Near less far |
| --- | --- | --- | --- |
| Course | +0.47 (+0.18 to +0.74), 199 pairs | **+0.96 (+0.24 to +1.76)**, 214 pairs | -0.50 (-1.32 to +0.26) |
| Click pace | +0.36 (+0.15 to +0.67), 323 pairs | **+0.41 (+0.15 to +0.92)**, 419 pairs | -0.05 (-0.46 to +0.25) |

[Output](../experiments/moves-together/reach-test.txt), [checks](../experiments/moves-together/reach-after.txt).

## Does it hang on the weight of a day?

Both tests give a day with n pairs the weight root n. That stood in the frozen programs, not in the words of the plans, as @siriusfreak found. So we weighed [in other ways](../experiments/moves-together/weights.txt), with the right range, 97.5% intervals.

| 3 km apart or more | Course | Click pace |
| --- | --- | --- |
| As planned | +0.91 (+0.16 to +1.73) | +0.41 (+0.16 to +0.95) |
| Whole weeks drawn | +0.91 (+0.18 to +2.19) | +0.41 (+0.20 to +1.03) |
| Every pair alike | +0.86 (+0.12 to +1.68) | +0.22 (+0.05 to +0.59) |
| Every day alike | +0.97 (0.00 to +1.90) | +0.68 (+0.27 to +1.34) |
| Less the hour of the place | -0.04 (-0.32 to +0.22) | +0.05 (-0.08 to +0.29) |

In pace far whales are alike under every weight. In course the interval starts at zero if every day counts alike. The last row takes from each whale what whales in other recordings of the station within two hours foretell. For course near whales keep +0.10 (0.00 to +0.21) then, far ones nothing. That may be a sign of closeness, but we looked for it after the score.

**Few days carry the course.** Two days hold 62% of it in @siriusfreak's count, 11 September and 4 October 2018. Without both it is +0.42 (-0.11 to +0.73), and no longer certain. Nearly all far pairs are 60 degrees apart or more and nearly all near ones less, so for course distance and angle cannot be told apart.

## Tried to break it

[Output](../experiments/moves-together/reach-after.txt), made after the score, 95% intervals, ranges as first scored.

- **Wrong distances?** If both ranges were a third too long, pairs that are still 3 km apart give +0.48 (+0.09 to +1.18) for pace. For course only 49 pairs are left, +0.81 (-0.33 to +2.20), too few.
- **One day?** Without any single station-day the far whales stay at +0.75 to +1.15 for course and +0.30 to +0.48 for pace.
- **Only whales in one direction?** No. Far pairs 60 degrees apart or more give +0.99 (+0.35 to +1.67) and +0.32 (+0.13 to +0.66).
- **The last point disagrees with our [test at Hatteras and Virginia Canyons](https://github.com/DenisSergeevitch/whales2human/pull/2135).** There whales 60 degrees away, up to 45 minutes earlier, added nothing to a forecast. Those landers give no distances and stand in shallow water, where whales pass on one side.

## How far at most? The next station

[Second plan](../experiments/moves-together/wide-plan.md), frozen in d15af84c3 before whales of two stations were compared in the two test seasons. Seven stations off the coast recorded at the same time, 97 km apart or more. We took the click pace of two whales from different recordings, at most 12 hours apart. Each pace is counted from the mean of its own recorder.

| 95% intervals, 2017-2018 and 2019-2020 | Same station | Another station | Difference |
| --- | --- | --- | --- |
| **As planned** | +0.31 (+0.22 to +0.43) | +0.02 (-0.07 to +0.12) | **+0.28 (+0.18 to +0.42), held** |
| Only whales that have both kinds of partner | +0.25 (+0.15 to +0.44) | +0.05 (-0.06 to +0.16) | +0.20 (+0.09 to +0.38) |
| Without Blake Escarpment | +0.46 (+0.35 to +0.60) | +0.03 (-0.14 to +0.20) | +0.43 (+0.24 to +0.64) |
| Two whales for certain (corrected) | +0.33 (+0.23 to +0.45) | +0.05 (-0.12 to +0.18) | +0.28 (+0.12 to +0.48) |

One whale can be heard twice at one station but not at two. The planned rows do not exclude it. In the last row the two whales of one station are heard at the same time for two minutes or more, 12 degrees apart, and those of two stations at most 3 hours apart ([output](../experiments/moves-together/certain.txt)). It stands with root n. If every pair counts alike nothing is left of it, 0.00 (-0.15 to +0.30). **We had published +0.41 and +0.36 here,** with 6,557 pairs of one recording. 1,752 of them were never heard at the same time and may be one whale. 3,527 are left.

**The first row hangs on the weight of a block.** If every pair counts alike, one station gives +0.13 (+0.08 to +0.27), another +0.07 (-0.01 to +0.16), and the difference is only **+0.05 (-0.02 to +0.21)**. If every block of two days counts alike it is +0.74 (+0.48 to +1.00). Blocks with few pairs are much more alike, and they are also the ones in which one whale is most easily heard twice. @siriusfreak found this, [our own count](../experiments/moves-together/wide-weights.txt) agrees. **So off the coast it is open whether the likeness reaches the next station.**

Only the first row was planned. With root n the difference stands in each season and without any one station ([test](../experiments/moves-together/wide-test.txt), [checks](../experiments/moves-together/wide-after.txt)).

**A weak common part of the whole coast is not excluded.** We planted one that changes every 12 hours. If it carried 30% of the spread in pace, the interval of another station would lie above 0 in 68% of runs, and at 10% in only 10%.

## The same question inside one sea basin

[Third plan](../experiments/moves-together/gulf-wide-plan.md), frozen in da8ddd548 before any whale in five recorders inside the Gulf of Maine was tracked. A basin with one deep entrance and strong tides is a better place for a common rhythm than an open coast. 1,505 new whales, January 2022 to April 2025, compared with each other and with 5,247 older ones.

| Likeness of click pace, 95% intervals | As scored | Heard together, so two for certain |
| --- | --- | --- |
| One recording | +0.41 (+0.21 to +0.63), 452 pairs | **+0.22 (-0.15 to +0.58)**, 208 pairs |
| Same station, within 12 hours, may be one whale | +0.26 (+0.16 to +0.40) | |
| **Another station, 85 km away or more, within 12 hours** | **+0.03 (-0.03 to +0.10)**, 17,500 pairs | the same |
| One recording less another station | +0.38 (+0.18 to +0.58) | **+0.18 (-0.17 to +0.53), not confirmed** |

**The plan asked about two whales of one recording, and the program did not make sure of two.** It passed, but 127 of its 452 pairs were never heard at the same time. 84 of these lie less than 12 degrees apart, and their likeness is +0.80 (+0.57 to +1.07): most likely one whale that paused. With the rule of [`pace.py`](../experiments/adeon/pace.py), two minutes together and 12 degrees apart, 208 pairs are left and the difference is **not confirmed**, however days are weighed ([program](../experiments/moves-together/certain.py), [output](../experiments/moves-together/certain.txt)). @DenisSergeevitch found this in review. It agrees with [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022), which had scored the same 1,505 whales with that rule: at four places inside the Gulf the common pace was [not confirmed](shared-pace-north.md#inside-the-gulf), +0.24 (-0.08 to +0.46). This page should have said so.

**What stays is the other half.** Two stations never hold the same whale at once, so the +0.03 does not change. A rhythm common to the whole Gulf that carried 20% of the spread in pace would have been seen in 98% of [planted runs](../experiments/moves-together/gulf-wide.txt), and 10% in 70%. **So whales of the Gulf do not follow one clock.** Whether they share a pace at one place inside the Gulf this test cannot say.

## Depth, for the record

Depth was left out, because it is measured together with distance. But we checked whether the [shared depth](shared-depth.md) could be an error that goes with the place. We replaced both whales of a pair by whales of other days [at the same places](../experiments/moves-together/place.txt), same range and same bearing.

| Season | Real pairs | Strangers at the same places | Difference |
| --- | --- | --- | --- |
| 2017-2018 | +0.24 | 0.00 | **+0.25 (+0.14 to +0.66)** |
| 2018-2019 | +0.39 | +0.02 | **+0.38 (+0.19 to +0.57)** |
| 2019-2020 | +0.23 | +0.20 | +0.03 (-0.16 to +0.34) |

The place does not explain the shared depth in two seasons. In 2019-2020 nothing certain is left, as [@yesetsissenov's check of the range](shared-depth.md#is-it-only-the-range) had shown.

## What it does not show

- **Other sites.** Nearly all pairs come from Blake Escarpment, 850 to 900 m deep.
- **Where it ends.** Beyond 5 km there are few pairs and rough distances, and the next stations are 85 to 97 km away. For course only the first test was made.
- **Very close companions.** Whales less than 15 degrees apart are left out.
- **Why.** One group, one patch of prey and one state of the water around the recorder look the same here. Loudness and noise taken out leave most of the shared pace [at the Northeast Channel](https://github.com/DenisSergeevitch/whales2human/pull/2022), which speaks against the last, but does not settle it here.

**What would refute it:** another site with distances where whales 3 km apart are no more alike than whales of other days.

**One more limit.** The common course of far whales shows across the recorder. Whales 2.4 km apart or more and 90 degrees apart or more give +0.90 (+0.51 to +1.38, 231 pairs, all three seasons), those less than 90 degrees apart +0.03 (-0.38 to +0.29, 216 pairs). A course that all share should show in both. We do not know why it does not ([output](../experiments/moves-together/weights.txt)).

[Commands](../experiments/README.md#how-far-apart-whales-are-still-alike) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
