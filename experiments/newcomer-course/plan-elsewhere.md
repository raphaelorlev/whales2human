# Plan: do newcomers swim the hunters' way at other places too?

Written on 26 December 2026, 03:51 UTC, before the score. Owner @abarsegov, with a Claude Code agent.

## The question

[Whales that have just begun to click](plan.md) already swim the way of those that hunt. Nearly all of that comes from one place, Blake Escarpment. Ten other recorders, in the Gulf of Maine and from Virginia to Charleston Bump, give the direction of every whale but not its distance or depth. Is it so there?

## Who counts

- **Newcomer:** a whale that is first heard 150 s or later in a recording, and in four windows or more. A window is 60 s long, one every 30 s. We cannot see whether it is on its way down. No track may have ended within 30 degrees of it, since that could be the same whale.
- **Hunters:** whales 12 degrees away or more, heard in four windows or more that end before the newcomer's first window can begin, and heard on for 30 s beside it.
- All tables were made and published for older tests. No track is made for this one.

## The score

As in [far.py](../adeon/far.py): a whale that is carried or swims with a common velocity turns round the recorder one way or the other, by where it is. Drift of the newcomer times drift of the hunter times cosine of the angle between them, summed and divided by the sum of the sizes. Each drift is divided by its error and cut at 3, the error has a floor of 0.05 degrees of scatter and is multiplied by the root of 2, and a newcomer with n hunters counts as the root of n hunters. +1 is always the same way, 0 no relation.

**Unit: a whole encounter,** that is all recordings of a place without a break of more than 24 hours between tracked whales. **p:** all newcomers of an encounter are turned round together or not, at random, 10,000 times.

## Rule, one score

154 newcomers in 67 encounters: 83 in the Gulf of Maine, 49 at Virginia canyons, 16 at Hatteras, 5 at Jacksonville, 1 at Charleston Bump ([counts](count-elsewhere.txt)). **HOLDS if the score is above 0 with p below .025.** Else NOT CONFIRMED.

**Can the method see it?** At Blake Escarpment 2018-2019, where the answer is known, bearings alone give **+0.34** (0.13 to 0.50), p .007, from 164 newcomers in 21 encounters ([output](explore-elsewhere.txt)). The settings were chosen there. The newcomer's whole track in the recording serves better than its first 150 s, +0.27.

| Made-up whales, share of the velocity that is common | Score | The rule is met |
| --- | ---: | ---: |
| 0 | 0.00 | 2.5% |
| 0.15 of 0.65 m²/s² | +0.17 | 37% |
| 0.20 | +0.22 | 58% |
| 0.25, as at Blake Escarpment | +0.28 | 79% |

[400 trials each](worlds-elsewhere.txt). So a common velocity half as strong would often be missed, and NOT CONFIRMED would not mean that there is none.

**No vote:** breaks of 6, 48 and 72 hours, hunters 18, 25 and 40 degrees away, lost tracks up to 60 degrees, the first 150 s, without the heaviest encounter, hunters of other encounters in their place, each place alone, and the Northeast Channel. A strong tide runs there, and it turns whales the same way whether they mind each other or not.

## What we have seen

- In these tables whales *heard at the same time* are alike: +0.30 (0.14 to 0.43) in the Gulf of Maine, +0.59 at Hatteras, +0.04 to +0.64 at Virginia canyons by season. The newcomers are among them, but had never been looked at alone, nor against what hunters did *before* they were heard.
- At Blake Escarpment the likeness falls with the angle: +0.22 (0.04 to 0.41) for hunters 25 degrees away or more, +0.17 (-0.03 to 0.49) for 40. With distances it did not fall, so this may be chance, or a whale counted twice after all.
- **We expect it to hold,** with a score of +0.15 to +0.35, and give that three chances in five.

## What it cannot say

A current, a slope, food and a plan made at the surface would each do the same. A recorder that slowly turns would do it too for whales on the same side.

## Outcome, added after the score

**HOLDS:** +0.33 (0.12 to 0.53), p .002 ([output](test-elsewhere.txt), [page](../../discoveries/newcomer-course.md#at-seven-other-places)). Hunters 40 degrees away or more give +0.04 (-0.36 to 0.46), where made-up whales give +0.24 ± 0.15 ([later looks](after-elsewhere.txt)). At Blake Escarpment 13 of the 37 "newcomers" that can be looked up in the tracks with echoes had been clicking for longer. So this is a test of whales newly heard, not of whales that begin.

**A wrong count above:** "ten other recorders" should read seven other places, several of them with more than one recorder over the years: 85 km inside the Northeast Channel, Jordan Basin and Wilkinson Basin in the Gulf of Maine, Virginia canyons, Hatteras, Jacksonville and Charleston Bump. Georges Basin has no such whale. The counts, the rule and the score are not touched.
