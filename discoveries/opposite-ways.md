# T-2158 · Whales that swim opposite ways hunt at a common depth too

**Two sperm whales that hunt within 1.5 hours of each other share a depth even if one goes where the other comes from.** Likeness +0.55 (+0.18 to +0.92) for opposite ways and +0.44 (+0.20 to +0.70) for the same way, in a frozen test on two seasons at one site. 0 is none, 1 the same. So a common depth does not need whales that travel together. It fits a depth that the place and the hour set, such as a layer of prey: less what other recordings of the same two hours foretell, [nothing is left](../experiments/moves-together/weights.txt) for either kind.

**Two days supply more than half of these pairs**, 10 and 11 September 2018, 296 of 512. Without them the depth on opposite ways is +0.33 (+0.10 to +0.63).

**The click pace is alike on opposite ways too**, +0.31 (+0.17 to +0.45).

> **One lander tilted, noted on 2026-12-25.** The numbers of 2018-2019 rest nearly all on a lander that [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right verticals the depth on opposite ways is +0.54 (0.32 to 0.78) over all three seasons and not +0.49 (0.26 to 0.74). The planned test had other landers and does not change.

**Withdrawn: "whales on the same way click more alike".** The planned test at this site passed, +0.17 (+0.02 to +0.39), but only because days with few pairs count for more. If every pair counts alike it is +0.04 (-0.05 to +0.28), and the paces of two whales on the same way lie no closer than on opposite ways. [Details below](#the-pace-withdrawn-at-this-site).

**For a listener this narrows the search.** Depth is no sign of contact between whales. No contact is shown.

> **Corrected on 2026-12-23 after review.** @siriusfreak found that the result for the pace hangs on the weight of a day, which the plan had not named. @lwroo showed that the paces are no closer. @GusevV1987 found a fault in our ranges. With [the right range](../experiments/adeon/range-fix.md) the planned verdicts stay. That correction is [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272), merged on 25 December, and the tables in `range-fix/` can be made again with it. After the review of @DenisSergeevitch on 24 December the depth of certain pairs and the two heavy days were added.

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/moves-together/company-plan.md) frozen in d80277311 before pairs were sorted by course in the test seasons. The seasons had been used before for other questions. @siriusfreak [recounted](https://github.com/DenisSergeevitch/whales2human/pull/2158#pullrequestreview-6480936316) the test from our tables.

![Likeness of depth and of click pace for whales that swim the same way and opposite ways. Both kinds are alike in both. In click pace whales on the same way seem more alike, which depends on the weight of a day. Three days apart there is none.](../experiments/moves-together/company.png)

## The test

A seafloor lander shows how a whale moves across the line of sight. We took pairs of whales within 60 degrees of one line through the recorder, both clearly moving, at least 15 degrees apart, and asked whether they go the same way.

| 97.5% intervals, 2017-2018 and 2019-2020 | Same way | Opposite ways | Same less opposite |
| --- | --- | --- | --- |
| Depth | +0.44 (+0.20 to +0.70), 1,528 pairs | **+0.55 (+0.18 to +0.92)**, 512 pairs | -0.12 (-0.32 to +0.13) |
| Click pace | +0.48 (+0.30 to +0.72), 1,698 pairs | +0.31 (+0.17 to +0.45), 557 pairs | **+0.17 (+0.02 to +0.39)** |

| Prediction | Verdict |
| --- | --- |
| Whales on opposite ways share a depth | **Held** |
| Whales on the same way are more alike in pace | Held as planned, **withdrawn after review** |

Whales of days three apart or more give 0.00 to +0.01 for both kinds ([test](../experiments/moves-together/company-test.txt)). 2018-2019, where the plan was made, gave depth +0.41 for opposite ways and pace +0.24 for the difference ([output](../experiments/moves-together/company-development.txt)).

With the right range: depth +0.45 (+0.21 to +0.72) and **+0.59 (+0.20 to +0.98)**, pace +0.47 (+0.30 to +0.71) and +0.31 (+0.17 to +0.45), difference +0.16 (+0.01 to +0.39) ([output](../experiments/moves-together/range-fix/company-test.txt), [checks](../experiments/moves-together/range-fix/company-after.txt)).

## The pace: withdrawn at this site

A day with n pairs has the weight root n in the frozen program. The plan did not say so. We weighed in other ways, with the right range, 97.5% intervals ([output](../experiments/moves-together/weights.txt)).

| | Depth, opposite ways | Pace, opposite ways | Pace, same less opposite |
| --- | --- | --- | --- |
| As planned | +0.59 (+0.21 to +1.00) | +0.31 (+0.17 to +0.45) | +0.16 (+0.01 to +0.38) |
| Whole weeks drawn | +0.59 (+0.19 to +0.92) | +0.31 (+0.16 to +0.44) | +0.16 (0.00 to +0.41) |
| Every pair alike | +0.78 (+0.19 to +1.30) | +0.32 (+0.14 to +0.49) | **+0.04 (-0.05 to +0.28)** |
| Every day alike | +0.49 (+0.07 to +0.96) | +0.32 (+0.15 to +0.50) | +0.30 (+0.04 to +0.60) |

Our measure of likeness multiplies two scores. It grows when both whales are far from the usual pace, not only when they are close to each other. The mean gap between the two paces is 0.68 of the usual spread on the same way and 0.65 on opposite ways, difference +0.04 (-0.08 to +0.15). So depth and pace on opposite ways stand under every weight, and the difference in pace does not.

## Tried to break it

Made after the score and before the review, 95% intervals, root n, all three seasons where nothing else is said ([output](../experiments/moves-together/company-after.txt)).

- **One whale heard twice, for the depth?** A whale that turned back would count as a pair on opposite ways, and nine in ten of these pairs come from two recordings. Pairs that are two whales for certain are few ([output](../experiments/moves-together/company-depth.txt), test seasons, ranges as first scored):

  | Depth on opposite ways, 95% | All days | Without 10 and 11 September 2018 |
  | --- | --- | --- |
  | All pairs | +0.55 (+0.22 to +0.88), 512 pairs on 28 days | +0.33 (+0.10 to +0.63), 216 on 25 |
  | One recording | **+0.93 (+0.12 to +1.46)**, 49 on 8 | +0.33 (+0.03 to +1.01), 16 on 6 |
  | Too far apart to be one | +1.37 (-0.11 to +2.25), 51 on 6 | +0.46 (-0.38 to +2.37), 10 on 4 |

  So one whale that turned back does not make it, but the certain pairs are few and come mostly from two days. With the right range the numbers are nearly the same.
- **One whale heard twice, for the pace?** It would swim the same way and click the same. In one recording there are two whales for certain, and the difference in pace is as large, **+0.23 (+0.01 to +0.53)**, 238 and 82 pairs. Counting whales that move slowly too, it is +0.12 (-0.02 to +0.30).
- **An error in depth that goes with the place?** Less the usual depth at the same bearing and range, opposite ways still give +0.44 (+0.16 to +0.72).
- **One side of the recorder?** Whales on two sides that swim opposite ways share a depth, +0.73 (+0.19 to +1.35, test seasons).
- **One day?** Without any single station-day of the test the depth on opposite ways stays at +0.38 to +0.60, and the difference in pace at +0.14 to +0.20.
- **One season?** In 2019-2020 alone neither stands by itself: depth on opposite ways +0.14 (-0.09 to +0.28), pace difference +0.14 (-0.10 to +0.40). For depth 2017-2018 carries the test.

## Other stations: the same for the pace, but this is exploratory

Pace and way need no distance, so other recorders can be asked. We took ADEON 2017-2019 off Virginia, Hatteras and Jacksonville and three years at the Northeast Channel of the Gulf of Maine, 6,759 whales.

| Click pace, 95% intervals | Same way | Opposite ways | Same less opposite |
| --- | --- | --- | --- |
| Up to 1.5 hours apart, 2,277 and 1,322 pairs | +0.54 (+0.42 to +0.67) | +0.17 (+0.07 to +0.26) | **+0.37 (+0.24 to +0.51)** |
| One recording, 255 and 163 pairs | +0.40 (+0.25 to +0.56) | +0.08 (-0.10 to +0.25) | **+0.33 (+0.10 to +0.55)** |
| Both heard at once for two minutes, 172 and 115 pairs | +0.47 (+0.28 to +0.69) | +0.17 (-0.02 to +0.38) | +0.30 (+0.01 to +0.59) |
| ADEON 2019-2020, looked at first, 464 and 145 pairs | +0.35 (+0.21 to +0.53) | +0.29 (+0.09 to +0.56) | +0.05 (-0.22 to +0.30) |

**Here the weight does not matter.** Up to 1.5 hours apart the first row is +0.35 (+0.22 to +0.49) if every pair counts alike and +0.41 (+0.23 to +0.59) if every day does, and the paces of whales on the same way do lie closer, by 0.12 (0.05 to 0.19) of the usual spread. In one recording the same holds, by 0.18 (0.02 to 0.35). It comes from the Northeast Channel. At the ADEON stations of the first row one recording gives nothing, -0.02 (-0.23 to +0.19) ([output](../experiments/moves-together/elsewhere-weights.txt)).

**Do not count it as a test.** We gave the answer away to ourselves before the plan was committed, by planting a likeness without shuffling the real paces first. [What happened](../experiments/moves-together/gulf-plan.md), [output](../experiments/moves-together/elsewhere.txt). Most of the signal comes from the Northeast Channel. At Virginia Canyons there is hardly any, +0.05 (-0.09 to +0.21). **The +0.37 is too large.** One whale heard twice swims the same way and clicks alike. With whales heard at once, or with the later whale behind the first, where it had come from, it is **+0.17 (+0.05 to +0.30)** ([output](../experiments/moves-together/elsewhere-certain.txt)). That rule errs the other way. A whale that turned back is found behind, on the opposite way and with its own pace, which makes opposite ways too much alike. Only whales heard at once are free of both, the third row of the table. We first took any two rows of one recording for two whales, +0.19 (+0.07 to +0.31). One whale that falls silent and begins again gives two rows as well.

**A current does not explain it.** Whales on the same way also meet the water the same way. If a whale clicked faster against a current than with it, that alone could make them alike. But a steady current lasts for days, and the main tide turns after 6 hours and is back after 12. In the Gulf of Maine, where tides are strong, same way less opposite ways is +0.46 up to 1.5 hours, -0.06 (-0.25 to +0.12) at 1.5 to 3 hours, +0.08 (-0.08 to +0.24) around 6 hours and -0.04 (-0.16 to +0.07) around 12 ([output](../experiments/moves-together/elsewhere-after.txt)). It is gone within the time a company needs to pass by.

**The clean test did not settle it.** We tracked whales in five recorders inside the Gulf of Maine that nobody here had used, [plan](../experiments/moves-together/gulf-plan.md) frozen in 6e34a87e5. One recording gave +0.50 (-0.05 to +1.24), but with only 28 pairs on opposite ways there is no verdict. With later whales from behind added it is -0.02 (-0.29 to +0.22) by the rule of the plan and -0.11 (-0.38 to +0.12) if whales of one recording must be heard at once. We had predicted a difference. A whale that turned back can hide one there. **So whether whales on one way click more alike is open everywhere**, with the Northeast Channel as the best lead ([output](../experiments/moves-together/gulf.txt), [two for certain](../experiments/moves-together/gulf-certain.txt)).

## What it does not show

- **That the whales on opposite ways are two companies.** Members of one company may cross each other while they hunt. Whales that each have a companion going their own way give the same picture, but only 123 pairs: depth +0.54 (+0.04 to +1.12).
- **That depth is no more alike in a company.** With two companies [planted](../experiments/moves-together/company-planted.txt) in each day the test finds a difference in only 35% of runs.
- **What the whales on one way have in common.** A company, a size, kinship or one kind of prey all fit.
- **What sets the depth.** We saw no prey.
- **Depth at other sites.** Nearly all pairs come from Blake Escarpment.
- **That the pace gives the way of a whale away.** At the other stations two whales that click within 5% of each other swim the same way in 65% of pairs, and two that differ by a third or more in 57%.

**What would refute it:** another site with distances where whales on opposite ways do not share a depth, or do not click alike.

[Commands](../experiments/README.md#must-whales-swim-the-same-way-to-be-alike) · [Sources](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
