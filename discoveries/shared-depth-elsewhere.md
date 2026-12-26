# T-2559 · Whales that hunt at the same time share a depth at two more places

At Blake Escarpment the depth of one hunting whale tells something about the depth of another ([shared depth](shared-depth.md)). All of that came from one place. **It now held at two others, Savannah Deep and Wilmington, in a test planned beforehand: two whales of one recording correlate at +0.43 (0.27 to 0.58) in depth.**

Owner @abarsegov, with a Claude Code agent. [Plan](../experiments/depth-elsewhere/plan.md) committed as `5826cfb4e` before the two places were scored by themselves. We expected it to hold. @GusevV1987 [measured the depths again from the sound](#measured-again-from-the-sound) and finds the likeness weaker. By the letter of their own plan it is not reproduced. Whales of both had been in a [pooled count](https://github.com/DenisSergeevitch/whales2human/pull/2097) of all sites with some 12 to 14% of its weight, and the plan does not say so.

> **Checked on 2026-12-25 with another person's vertical, stands.** With the shape and vertical of the recorders by @lemonleks ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)) the two places give +0.38 (0.22 to 0.55), and +0.37 (0.19 to 0.54) less strangers, also clear of 0 when widened for heavy days. With all masts at Wilmington taken as upright the second is +0.27 (-0.07 to 0.59), but the echoes [speak for the lean](../experiments/upright/README.md#two-people-nearly-one-vertical). [Four tests on depth again](../experiments/upright/README.md).

> **One lander tilted, noted on 2026-12-25.** One of the landers at Blake Escarpment [tilted twice in autumn 2019](../experiments/adeon/lander-moved.md). With the right verticals the comparison there is +0.47 (0.40 to 0.56) and not +0.44 (0.38 to 0.52). Savannah Deep and Wilmington had other landers and do not change. The depths off Wilmington are less sure than we thought, since the sound there gives too shallow a sea floor. With three other ways to place the whales the planned score is [+0.33 to +0.41 and holds each time](../experiments/adeon/lander-moved.md#what-it-does-not-mend). Wilmington by itself reaches 0 in one of them.

> **Strangers from another recorder, corrected on 2026-12-26, stands.** Strangers "at the same place" came from other recorders of the site too, whose bearings have another zero. With strangers of the own recorder it is +0.41 (0.27 to 0.56), and less strangers +0.38 (0.20 to 0.57), 259 pairs ([both ways](../experiments/own-recorder/README.md)). The numbers below are as first scored.

![Each whale against the mean depth of the others in its recording. The dots rise together at Blake Escarpment, Savannah Deep and Wilmington.](../experiments/depth-elsewhere/depth-elsewhere.png)

## Result

| Two whales heard at once | Correlation of their depths (95%) | Pairs, days |
| --- | --- | --- |
| **Savannah Deep and Wilmington, planned** | **+0.43 (0.27 to 0.58)** | 344 on 45 |
| **Less other whales at the same spot, planned** | **+0.37 (0.18 to 0.54)** | 318 on 43 |
| Savannah Deep | +0.52 (0.27 to 0.71) | 156 on 15 |
| Wilmington | +0.37 (0.17 to 0.59) | 188 on 30 |
| Blake Escarpment, the same measure | +0.44 (0.38 to 0.52) | 4,621 on 88 |
| Whales of other days, both new places | -0.01 (-0.02 to 0.00) | |

The depth is the middle depth of a whale after its way down, less what is usual for the recorder, the distance and the bearing. Two whales in one recording hunt 92 m apart at Savannah Deep and 58 m at Wilmington (middle values).

**One number carries over.** With the coefficient of Blake Escarpment, 0.44, a whale's depth named from another removes 19% of the squared error at the new places (4 to 32%).

**Bent sound does not make it, checked on 25 December 2026.** If the water bends sound more in some hours, all whales of a recording look shallower together. The surface echoes show that the bend does change. With all that it can have made taken off, +0.43 (0.27 to 0.57) or +0.38 (0.19 to 0.54) is left ([bent sound](bent-sound.md)).

## Another whale tells more than the whale's own body

Whales of one size could keep company and hunt at one depth for that reason. Size can be read from the clicks: the pulses inside a click stand further apart in a bigger whale. We asked this after the score, so it is exploratory. It needs pairs with both sizes known, and only Blake Escarpment, October 2018 to November 2020, has enough.

| What foretells the depth of a whale there | Squared error taken away (95%) |
| --- | --- |
| Its own size | 4% (-3 to 10) |
| **The depth of another whale heard at once** | **30% (14 to 44)** |
| Size beside the other whale's depth | 1% (-1 to 3) |

607 pairs on 43 days, each forecast fitted without its day. **Whales of different size share the depth as well as whales of one size:** +0.56 (0.39 to 0.69) if the spacing differs by 10% or more, +0.58 (0.37 to 0.73) otherwise. The new places have 17 such pairs, too few.

## Tried to break it

- **Do they only follow the same slope?** That was the strongest rival, so it is in the plan. Taking off the whales that hunted within 700 m of the spot on other days leaves +0.37.
- **One day?** Without the three heaviest days +0.47 (0.29 to 0.63). 34 of 45 days are above 0.
- **One whale counted twice?** A second track of the same whale would run at a steady delay behind the first. None of 347 pairs does ([output](../experiments/depth-elsewhere/twins.txt)). The same whale could also be heard again later in a recording. Pairs in which both whales click at the same time for 30 s or longer are surely two, and they give the same: +0.43 (0.25 to 0.60), 123 pairs on 29 days, +0.35 (0.15 to 0.52) less strangers at the spot ([output](../experiments/depth-by-distance/same_time.txt)).
- **Bent sound?** Layers of water shift the depths of a whole day, most of all for far whales. Nearer than 2 km it is +0.47 (0.27 to 0.65).
- **Whales that are not there?** In a crowd the click of another whale can pass for the echo that gives the depth. So we looked for echoes 4, 5.5 and 7 s too late, where there can be none, an idea of @GusevV1987. In all recordings with tracks, Blake Escarpment included, where it finds 4,050 whales by real echoes, our program then finds **one** whale, in a recording that is not in the table. It is able to: with real echoes moved by 4 s it finds 92 of 107 whales. [Plan](../experiments/depth-elsewhere/late-echo-plan.md), [output](../experiments/depth-elsewhere/late-echo.txt).
- **Bad echoes?** With [echoes that do not fit](https://github.com/DenisSergeevitch/whales2human/pull/2272) left in, +0.34 (0.17 to 0.50).

## Measured again from the sound

@GusevV1987 took 70 recordings with a scored pair and 90 others ([report](https://github.com/DenisSergeevitch/whales2human/pull/2559#issuecomment-8062798228)). Clicks, echoes and depths are their own, the depth of the sea floor is ours.

**Corrected on 25 December 2026.** @lemonleks found that one recorder, WIL2019-532, leaned in two ways during its season ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)). @GusevV1987 had used one way up for it, [corrected that](https://github.com/DenisSergeevitch/whales2human/pull/2967#issuecomment-8072711344) and scored again. They first called it "reproduced in part". **By the letter of their plan it is now "not reproduced",** because their plain score reaches 0. The other three do not.

| Depths of two whales in one recording | Plain | Less strangers at the spot |
| --- | --- | --- |
| **Their whales, their score, fixed beforehand** | **+0.09 (-0.10 to 0.33)** | **+0.22 (0.03 to 0.42)** |
| as first posted | +0.20 (0.08 to 0.35) | +0.28 (0.14 to 0.41) |
| **Their whales, our score, afterwards** | **+0.22 (0.05 to 0.43)** | **+0.25 (0.09 to 0.43)** |
| as first posted | +0.29 (0.17 to 0.44) | +0.23 (0.06 to 0.42) |
| The same without WIL2019-532, exploratory | +0.38 (0.20 to 0.55) | +0.33 (0.10 to 0.58) |
| Our table | +0.43 (0.27 to 0.58) | +0.37 (0.18 to 0.54) |
| Our table without WIL2019-532, exploratory | +0.53 (0.36 to 0.68) | +0.45 (0.24 to 0.62) |

- **One recorder weighs heavily.** WIL2019-532 has 458 of their 1,115 pairs, on 7 days, and by itself shows no likeness (-0.11, -0.28 to 0.25, our score). Our table shows none that is clear there either, see [weak points](#weak-points). Without it both tables are higher, and theirs stays below ours.
- **It leans on few recorders.** Without the three whose way up, as first posted, was more than 15 degrees from the mast, all four of their numbers reach 0.
- **One depth from them, one from us:** +0.43 (0.29 to 0.58). That makes an error in one of the two programs less likely as the reason. It is no more than that: only whales found again are in it, matched by our bearings and distances, and they fitted the turn of each recorder to ours. The sea floor and bent sound are common to both.
- **What missed their limits:** 69% of our whales found again (75% wanted), 72% of the bearings within 3 degrees (90%), and a tilt of 18.5 to 20.5 degrees at three of eight recorders, now also of 20.7 at WIL2019-532 before April 2020 (15).
- **Depths agree:** middle difference 32 m, 81% within 100 m.
- Their first run had a wrong vertical at one recorder. The numbers above are from the second.
- **Some of their whales are probably not real,** as they [say themselves](https://github.com/DenisSergeevitch/whales2human/pull/2967#issuecomment-8068592215). Sought 4.3 and 6.9 s too late, where there can be none, echoes still make 141 and 144 whales in their program, beside 465 with real ones. This is not the share of false ones and may be too high. All are in 19 crowded recordings. Without these their score gives +0.27 (0.08 to 0.44), and +0.37 (0.12 to 0.58) less strangers. Our score gives +0.35 (0.14 to 0.55) and +0.39 (0.18 to 0.58) on the same whales. The split was made after the scores, and the test with impossible echoes was not repeated with the corrected recorder. Our table is lower in those 19 too.
- **Does a stricter finder matter? Not shown.** 665 of their 1,115 pairs come from recordings in which the table of @lemonleks ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)) follows no whale. Here is their score for both kinds of recordings, with "usual" depths taken from all whales of a table ([their output](https://github.com/DenisSergeevitch/whales2human/blob/657c41795975bd3c5bd83597543cbb6ec4cc5a04/experiments/depth-elsewhere/from-sound/two-verticals/output.txt)):

  | | #2986 follows a whale | It follows none | Difference |
  | --- | --- | --- | --- |
  | Their whales | -0.08 (-0.31 to 0.29) | +0.21 (0.04 to 0.50) | +0.30 (-0.13 to 0.64) |
  | Our table | +0.55 (0.25 to 0.74) | +0.36 (0.16 to 0.62) | -0.19 (-0.44 to 0.18) |

  By our score our table has +0.47 and +0.40 ([output](../experiments/depth-elsewhere/stricter.txt)). All of it was looked at after the scores, and the first kind has only 17 and 22 days. **Withdrawn:** for some hours this page said that their confirmation rests mostly on whales that the stricter finder does not follow, and that ours does not divide like that. This set two different calculations side by side, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2967#pullrequestreview-6509462055).
- **Two programs, two rules.** By @GusevV1987's own [comparison](https://github.com/DenisSergeevitch/whales2human/pull/2559#issuecomment-8067889538) ours asks for more: a click is used once, at least 30% of the clicks from a direction must agree, and they must agree in height too.

**Rules that stood in the program only:** "usual" is one fit for each site, on the recorder, the distance, its square and the bearing, divided by the spread. Strangers are three or more whales from any recorder of the site. The way down begins above 650 m, at 0.6 to 2.2 m/s for 60 s and 60 m or more.

## What it does not show

- **No listening.** One layer of food that all whales visit would do the same.
- **It belongs to the hour, not to the day.** Whales in other recordings of the day, which can be the same whale again, are alike by only +0.12 (0.05 to 0.22).
- **How far it reaches is open.** At Blake Escarpment, 2018 to 2020, whales nearer than 2 km share the depth and whales more than 3 km apart hardly do. The planned test on the other seasons [did not confirm that](../theories/failed/depth-by-distance.md): on two days of September 2018 whales more than 3 km apart were as alike as near ones.
- **Not a forecast for the next whale.** The depth of those who hunt already [did not surely foretell](../theories/failed/newcomer-depth.md) where a whale on its way down stops, +0.17 (-0.11 to 0.51) in a planned test.
- **Not yet a forecast in time here.** The others before minute 4 say little that is certain about a whale after it: 11% of the squared error (-9 to 29%), 132 whales. For whales with a past of their own there are 24, too few. At Blake Escarpment another whale adds about [1 to 2%](https://github.com/DenisSergeevitch/whales2human/pull/2331) to a whale's own past.
  The [four-minute replay](../theories/current/early-bearing.md#which-bearing-was-known) found that this comparison selects neighbours using the whale's later bearing. Its early bearing is missing for 108 of the 132. Using the early bearing for the other 24 leaves 20, with almost the same saving on those 20 under either rule.

## Weak points

- **Wilmington in 2019 to 2020 shows nothing by itself:** +0.08 (-0.21 to 0.23), 81 pairs. The two seasons before it carry the result there. We have no explanation. Our table has one way up for that recorder, WIL2019-532, which leaned in two. With the leans of #2986 [it shows none either](https://github.com/DenisSergeevitch/whales2human/pull/3016), -0.10 (-0.33 to 0.09). With the whales of @GusevV1987 and our score Wilmington as a whole is weak: +0.11 (-0.06 to 0.35), and +0.18 (0.00 to 0.38) less strangers.
- The recorder off Wilmington lies at 460 m, and our method cannot place a whale below its recorder. Deeper whales are missing.
- **Other animals?** 10 of the 45 days, with 29% of the weight, may belong to pilot whales or dolphins. Without them the likeness is [+0.39 (0.21 to 0.59), less strangers +0.32 (0.11 to 0.53)](../experiments/which-animal/README.md).
- Savannah Deep had been looked at before, with 33 pair-minutes (+0.28, -0.26 to 0.94).
- All three places belong to one project off the southeastern United States. Whales may travel between them.

[Commands](../experiments/README.md#the-common-depth-at-other-places) · Outputs: [test](../experiments/depth-elsewhere/test.txt), [checks](../experiments/depth-elsewhere/after.txt), [forecast](../experiments/depth-elsewhere/next.txt), [size](../experiments/depth-elsewhere/size.txt) · [Every whale](../experiments/depth-elsewhere/elsewhere.csv) · [Source](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
