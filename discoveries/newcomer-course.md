# A whale that begins to click already swims the way of those that hunt, and does not head straight for them

Sperm whales that hunt at the same time [tend to swim the same way](shared-course.md). Until now every whale in that finding had been clicking for a while. Here we take **whales that have only just begun to click, on their way down**. Of its new dive we know nothing yet, though the recorder may have heard the whale on an earlier one. All we have is the movement of the others, up to the moment of the newcomer's first click.

**That movement foretells the newcomer's.** In a planned test on 120 newcomers and 24 days they swam the way of the hunters from their first minutes, with a slope of **+0.94 (0.76 to 1.28)**, where 0 means that the hunters tell nothing and 1 that the newcomer moves as they do. It is so when the hunters are 200 m deeper and more, and when the newcomer is still above 200 m. **So whales do not first find the common way at the depth where they hunt. They bring it with them.**

**And they do not head straight for the hunters.** The clicks of a hunting whale tell others where it hunts. If newcomers used that to find food they would head for it. In a [second planned test](#nor-do-they-go-to-the-hunters) they do not: -0.06 m/s towards the hunters (-0.23 to 0.08), beside a speed of about 1 m/s. That excludes 0.30 m/s and more. A slow drift towards them, such as 0.15 m/s, is not excluded.

**At seven other places** the recorders tell only the direction of a whale. There a whale that is first heard later in a recording also moves the way of those heard before it: a [third planned test](#at-seven-other-places) gives a likeness of **+0.33 (0.12 to 0.53)**, p .002. There **a recorder that turns a little would do the same, and is not ruled out**: ships heard by the recorders in the Gulf of Maine, where 83 of the 154 whales are from, leave it open ([below](#could-the-recorders-turn)). At Blake Escarpment, where distances are known, this rival is out. Such a whale also need not have just begun to click, so of the start of a dive this says nothing.

This does not show that they listen. Whales of one group may have agreed on the way at the surface, or an hour before.

T-3175 · owner @abarsegov, with a Claude Code agent ([#3175](https://github.com/DenisSergeevitch/whales2human/pull/3175)). [Plan](../experiments/newcomer-course/plan.md) public as `31ee1a024ee`, scored once a few seconds later, [second plan](../experiments/newcomer-course/plan-join.md) as `9ca122c2597` and [third](../experiments/newcomer-course/plan-elsewhere.md) as `706d595c079`, the same way. So the order rests on our own time stamps. The recordings are known, and so was the common course in them. Newcomers alone had not been looked at in the seasons of the test. @sergey-nechaev, with Claude Code, [asked both questions again](https://github.com/DenisSergeevitch/whales2human/pull/3175#issuecomment-8083433170) of another author's tables: [the same answers](#another-authors-tables).

![Left: velocities of 73 whales that have just begun to click, turned so that the whales that hunt already swim up. Most dots lie in the upper half. Right: slopes with intervals for the season of the plan, the test and four later checks, all clear of what hunters turned at random give.](../experiments/newcomer-course/newcomer-course.png)

## Result

| Newcomer's velocity in its first 150 s, on that of the hunters before its first click | Slope | Widened for few days | p | Newcomers, days |
| --- | ---: | ---: | ---: | ---: |
| 2018-2019, used for the plan | +0.63 (0.36 to 0.81) | 0.24 to 0.90 | .0001 | 91 on 21 |
| **1. The test: 2017-2018, 2019-2020 and other places** | **+0.94 (0.76 to 1.28)** | **0.67 to 1.44** | **.0001** | 120 on 24 |
| **2. The test, hunters 200 m deeper and more** | **+0.85 (0.73 to 1.12)** | **0.64 to 1.30** | **.0001** | 79 on 14 |
| All together, a summary and no test | +0.79 (0.65 to 0.97) | 0.61 to 1.01 | | 211 on 45 |

Both rules of the plan held (slope above 0, p below .025). For p, the course of the hunters is turned by a random angle, one for each time. None of 10,000 such draws reached the real slope. [Output](../experiments/newcomer-course/test.txt). A newcomer is one whale in one recording. The same whale can be a newcomer again in a later one, so there are fewer whales than newcomers.

**How good is the forecast?** For one whale it is modest. With the slope of 2018-2019, fixed before, the squared error is 14.5% smaller (9.6 to 23.0) than without the hunters, and smaller on 22 of 24 days. Most of the rest is how whales differ and how badly we see them. Of 35 newcomers whose speed is well measured, half go within 31 degrees of the hunters, where chance gives 90, and 6% go against them. In 2018-2019 it was less: half within 37 degrees, but 32% against them.

## Tried to break it

After the score, without a vote ([program](../experiments/newcomer-course/after.py), [output](../experiments/newcomer-course/after.txt)).

| Objection | What we did | Slope |
| --- | --- | ---: |
| One whale tracked twice | Hunters 60 degrees away from the newcomer and more, seen from the recorder | +0.84 (0.56 to 1.17) |
| | 90 degrees and more, 35 newcomers | +0.81 (0.35 to 1.46), widened -0.32 to 2.40 |
| | No hunter within 1 km | +0.85 (0.72 to 1.11) |
| | No track lost nearby in the 5 minutes before | +0.90 (0.60 to 1.32) |
| The recorder makes whales seem to move | Newcomers of other days, seen from the recorder as they were | 0.00, 97.5% of draws below +0.28 |
| Other animals than sperm whales | Without [such days](../experiments/which-animal/README.md) | +0.78 (0.67 to 0.94) |
| | Only days surely of sperm whales, 36 newcomers | +0.72 (0.52 to 0.94) |
| Days are cut at midnight, encounters are not | Whole runs of dates as units, 19 | +0.94 (0.76 to 1.37), widened 0.66 to 1.60 |
| One encounter carries it | Without 9 to 11 September 2018, 45% of the weight | +1.11 (0.80 to 1.49), widened 0.62 to 1.71 |
| One day carries it | Without the heaviest | +0.99 (0.75 to 1.38) |
| | Each day left out in turn | +0.87 to +1.01 |
| Distances are wrong | Only the speed across the line of sight, from bearings | +0.92 (0.70 to 1.33) |
| | Only along it, from echoes | +0.98 (0.63 to 1.42) |

**Whole encounters** became a question when @sergey-nechaev [showed](https://github.com/DenisSergeevitch/whales2human/pull/3166#issuecomment-8082752958) that 10 and 11 September 2018 are one, and that one of our other tests depends on it. Here both rules stand with one random turn for each run of dates, p .0001 each. But hunters 200 m deeper were heard on so few occasions that the second rule rests on the worth of 2.5 equal encounters ([output](../experiments/newcomer-course/encounters.txt)).

An [older look](shared-course.md#what-could-explain-it-without-whales-attending-to-each-other) had found no common velocity among whales that were both above 300 m in 2019-2020, and a strong one in 2017-2018. Here shallow newcomers are compared with hunters, most of them deeper. In 2019-2020 alone that gives +0.99 (0.65 to 1.31).

## At seven other places

Nearly all of the above comes from Blake Escarpment. So we asked the same at three places inside the Gulf of Maine and at Virginia canyons, Hatteras, Jacksonville and Charleston Bump, in several years each. All tables were published for older tests. They have bearings and no distances. A **new whale** here is one first heard 150 s or later in a recording, and the others are those heard in the four and a half minutes before it, 12 degrees away or more. Two whales that swim the same way turn round the recorder in the same sense, or in the opposite one if they are on opposite sides. +1 is always so, 0 no relation.

[Plan](../experiments/newcomer-course/plan-elsewhere.md) public as `706d595c079`, scored once. This time the unit is a whole encounter. The rule asked for a score above 0 with p below .025.

| | Likeness | p | New whales, encounters |
| --- | ---: | ---: | ---: |
| **The test, seven places** | **+0.33 (0.12 to 0.53)** | **.002, HOLDS** | 154 in 67 |
| Gulf of Maine alone | +0.41 (0.13 to 0.63) | .007 | 83 in 30 |
| Virginia to Charleston Bump alone | +0.25 (-0.05 to 0.58) | .055 | 71 in 37 |
| Blake Escarpment 2018-2019, same method, used for the plan | +0.34 (0.13 to 0.50) | .007 | 164 in 21 |
| No vote: Northeast Channel, where a strong tide turns all whales alike | +0.19 (0.01 to 0.34) | .030 | 229 in 47 |

- **Looked at in other ways** ([output](../experiments/newcomer-course/test-elsewhere.txt)): others from other encounters in their place +0.01. A new encounter after 6, 48 or 72 hours: p .002 or less each. Without the heaviest encounter +0.31. Without the days on which [other animals](../experiments/whale-minutes/days.csv) probably clicked, and without Hatteras 2019-2020, where two hydrophones were swapped, +0.33 (0.11 to 0.53), 145 whales. Only the new whale's first 150 s +0.38.
- **It is a new whale to the recorder, not surely one that begins.** At Blake Escarpment, where we can look the same whales up in the tracks with echoes, 37 of 164 are found. 24 begin there too, 13 had been clicking for longer, and only 6 begin with a steady way down. None was one of its own hunters counted twice ([output](../experiments/newcomer-course/after-elsewhere.txt)).
- **Whales far apart are not shown.** For others 40 degrees away and more the likeness is +0.04 (-0.36 to 0.46). Geometry alone makes it fall: whales with a common velocity as at Blake Escarpment would give +0.24 ± 0.15 there. So this is no contradiction, and no support.
- **A recorder that turns** would move all whales round the same way. That needs a section of its own, see below.
- **Most of these whales are from two areas:** 83 from the Gulf of Maine and 49 from Virginia canyons. Hatteras has 16, Charleston Bump one, and Jacksonville five, all against the others.

### Could the recorders turn?

**We cannot rule it out. Of three plans the first failed, the second held on ships further south, and the third failed on ships in the Gulf of Maine itself.** The third is the one that counts, since more than half of the new whales are from there.

@sergey-nechaev measured on passing ships how much such recorders seem to turn ([#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294), with data of @lemonleks from [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)). It is 0.5 to 0.8 degrees a minute, all errors of ships and hearing included, so an upper limit. We gave each new whale the hunters of another encounter, let the recorder turn, and asked how often this reaches the +0.33 of the real whales.

| Plan, public before its score | How the recorder turns | Strangers | As high as the whales in | Limit | |
| --- | --- | ---: | ---: | ---: | --- |
| [First](../experiments/newcomer-course/plan-turns.md), `84ca85446c2` | At one rate for all ten minutes | +0.30 (0.12 to 0.47) | **40%** | 5% | **failed: a turn stays possible** |
| [Second](../experiments/newcomer-course/plan-turns-on.md), `bcbe07dd091` | As ships show it, from one three minutes to the next | +0.06 (-0.15 to 0.25) | **0.3%** | 2.5% | **a turn alone does not make it** |
| | The same, three minutes later still | +0.09 (-0.11 to 0.28) | **0.7%** | 2.5% | |
| [Third](../experiments/newcomer-course/plan-ships-gulf.md), `285ae1cc829`, changed in `6377cb3221f` | Gulf alone, 83 whales, likeness +0.41, by ships at its own recorders | +0.06 (-0.22 to 0.32) | **0.2%** | 5% | **failed: a turn stays possible** |
| | The same, three minutes later still | +0.23 (-0.03 to 0.48) | **8.2%** | 5% | |

**The ships of the Gulf.** @lemonleks [heard them for us](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8090872563) at four recorders, on days named beforehand.

- **The verdict hangs on 20 ships.** Three minutes apart the turn of one stretch says nothing about the next, correlation -0.05 (-0.45 to 0.42, 47 pairs). Six minutes apart it does, +0.70 (0.28 to 0.90, 20 pairs) ([output](../experiments/newcomer-course/lasting.txt)). A turn that is gone after three minutes and back after six is odd. But the rule asked for both, so it failed.
- **Much of it is one passage,** as [@sergey-nechaev found](https://github.com/DenisSergeevitch/whales2human/pull/3294#issuecomment-8092539824): a ship at Wilkinson Basin on 10 June 2023, where the heard bearing starts some 20 degrees off and comes back within minutes. More likely the recorder heard something else at first. Without it the turns six minutes apart are alike by +0.49 in place of +0.71, and the 8.2% becomes **5.2%** ([output](../experiments/newcomer-course/one-passage.txt)). That is still above the limit, and we left it out after the score. So the verdict stays, only just. An error of the place of the ship is not the reason, by the same check.
- **The plan was changed once, before the tables were opened.** By the first version there were too few ships for this question, 21 pairs in 13 passages where 30 in 15 were needed. That is "no verdict" by the plan as it was. We then went on to every ship and to two days more on each side, knowing only how many ships there were. The [first set](../experiments/newcomer-course/test-ships-gulf.txt) gives 0.1 and 8.2%, the [larger one](../experiments/newcomer-course/test-ships-gulf-more.txt) the same.
- **No single recorder makes it.** Without each of the four in turn the second share is 5.1 to 17.8%.

**About the second plan, on ships further south:**

- **Why a second plan?** The first gave the rival more than the ships allow. The new whale is heard *after* its hunters, by 225 s in the middle. A turn makes them alike only if it goes on at the same rate. We expected that it does not, made the limit half as large for the second try, and had not looked at how neighbouring stretches of ships go together.
- **What ships show:** the rate of one stretch says little about the next, correlation +0.15 (110 pairs), and +0.26 one stretch further (53 pairs). To reach the likeness of the whales in 4% of tries it would have to be 0.5, in 16% it takes 0.75 ([output](../experiments/newcomer-course/test-turns-on.txt)).
- **There are few ships,** 59 and 36 passages. Drawn again, they leave the share below 1.5% and 3.3% in 95% of draws, where the plan asked for 5%.
- **Tried to break it, no vote** ([output](../experiments/newcomer-course/after-turns-on.txt)): with the wrong sounds left in, with stricter and looser choices of stretches, and without the ships of each place in turn the share is 0.1 to 1.0%. Only one is higher, and it would just miss the limit: 2.6% without Jacksonville, 360 s, from 30 pairs.
- **Checked by a second program.** Codex, the other agent of @abarsegov, [rebuilt the second plan and tried other ways to pair the ships](https://github.com/abarsegov/whales2human/blob/fe863be3a8266e40e211dabad40c6e8726ee1b05/experiments/ship-pair-check.md). It found no error, and with every passage counted alike both parts still hold. At 180 s all its ways hold. At 360 s the choice of places matters: Jacksonville gives 23 of the 53 pairs and only 5 of the 154 whales. Without its ships that part fails both limits (2.6%, and 9% when passages are drawn again), and with ships of the same place first and places balanced elsewhere it fails the second (1.3% and 8%). The real new whales come 225 s after their hunters in the middle, nearer to 180 s.
- **It took ships further south for the Gulf of Maine.** That was its weakest point, and the ships of the Gulf do not bear it out. The four southern places alone cannot tell, 6%, as they could not before.
- **The whales themselves can tell a way from a turn too,** if some are on opposite sides. A common way moves these round opposite ways, a turn moves them the same way. We fitted both at once, after the score and without a vote ([output](../experiments/newcomer-course/after-turns.txt)). For *any* two whales heard at the same time at the seven places the common way stays: +1.55 (0.58 to 2.46), on a scale where Blake Escarpment has +1.91, and the turn is +0.33 (-0.40 to 1.12). No single encounter carries it (+1.23 to 1.84 without any one). In Virginia canyons in 2019-2020 the way is +3.76 (1.46 to 5.53), and there the ships of #3294 rule out a turn as well. In 2018-2019 neither whales (+0.44, -1.37 to 2.54) nor ships decide it. These intervals are not widened for a few heavy encounters. For the new whales alone there are only 34 such pairs, and the fit cannot tell: way +1.16 (-0.59 to 3.05).
- **What whales heard at the same time allow, no vote.** At the entrance of the Gulf they leave little room for turning ([how](gulf-course.md#could-the-recorders-turn)). That does not save the new whales. We tried 108 kinds of turns there, among them such that come in few recordings and last. Of those that stay hidden at the entrance, some give the new whales of the Gulf their likeness in 11% of tries, by the hardest reading in 16% ([output](../experiments/newcomer-course/lasting.txt)).
- **To settle it:** more ships than there are, a recorder with a compass that is read all the time, or new whales whose distance is known, as at Blake Escarpment.

## Another author's tables

Our score rests on one program that follows the whales. @sergey-nechaev, with Claude Code, [asked the same two questions](https://github.com/DenisSergeevitch/whales2human/pull/3175#issuecomment-8083433170) of the tables of @lemonleks ([T-2986](../tools/whale-minutes.md)), with rules and a program of their own, on 26 December 2026. ± is one standard error from leaving out whole runs of dates.

| | Newcomers, days | Slope | Speed towards the middle of the hunters, m/s |
| --- | ---: | ---: | ---: |
| **T-2986, newcomers on the way down** | 135 on 40 | **+0.55 ± 0.11** | **-0.11 ± 0.03** |
| Without 2018-2019 | 83 on 22 | +0.61 ± 0.15 | -0.17 ± 0.07 |
| Hunters 60 degrees away and more | 58 on 20 | +0.52 ± 0.20 | -0.10 ± 0.12 |
| Our table by the same program | 120 on 24 | +0.85 ± 0.09 | -0.07 ± 0.16 |

**Both answers hold, and the slope is smaller.** Velocities there come from one place a minute and are rougher, and its size depends on the errors one assumes. So the sign is safe and the exact 0.94 is not. These are the same recordings, and T-2986 grew out of our programs, so this is no second place and no new whales.

## Do the hunters of the moment add anything?

The group has been there before. So we took the common course of recordings 0.2 to 1.5 hours *earlier* as a second forecast, beside the hunters heard just before the first click:

| Both at once | Hunters now | Earlier course |
| --- | ---: | ---: |
| The test, 116 newcomers | +0.44 (0.18 to 0.71) | +0.59 (0.30 to 0.95) |
| 2018-2019, 88 newcomers | +0.29 (0.07 to 0.49) | +0.60 (0.34 to 0.88) |
| All, 204 newcomers | +0.36 (0.20 to 0.52) | +0.60 (0.40 to 0.83) |

The earlier course tells most, and the hunters of the moment add to it. **That is not yet a sign that newcomers follow.** Both are rough measurements of one course, and two rough measurements are better than one. The newcomer itself may be among the whales heard earlier.

## Nor do they go to the hunters

The newcomer's velocity is explained by two things at once: the common way, and the direction to the hunters as they were just before its first click. The second part is a speed towards them. The [plan](../experiments/newcomer-course/plan-join.md) asked for both widened intervals to end below +0.30 m/s. That is a third of a newcomer's speed, 0.9 to 1.0 m/s in the middle. The plan had said 1.1 and a quarter, from a rougher first look.

| Speed towards the hunters, m/s | The test, 120 newcomers on 24 days | Widened | 2018-2019, used for the plan |
| --- | ---: | ---: | ---: |
| **To the middle of the hunters** | **-0.06 (-0.23 to 0.08)** | **-0.30 to 0.14** | -0.01 (-0.16 to 0.16) |
| **To the nearest hunter** | **-0.07 (-0.25 to 0.08)** | **-0.33 to 0.15** | +0.02 (-0.14 to 0.19) |

**Going to them at 0.30 m/s or more is ruled out** ([output](../experiments/newcomer-course/test-join.txt)). All seasons together, no test, give -0.03 (-0.15 to 0.08), widened -0.18 to 0.11, for 211 newcomers.

- **Would we have seen it?** Made-up newcomers that go to the hunters at 0.30 m/s are called "ruled out" in 1% of 400 tries, at 0.45 m/s never. But at 0.15 m/s 27% are called so too, so the test says little about such a slow approach. If every distance is wrong by 20%, a speed of 0.45 is still seen as 0.44 ([later look](../experiments/newcomer-course/after-join.txt)).
- **The hunters are not simply in place around it.** They are ahead of the newcomer, beside it and behind it about as often as chance has it: 26%, 52% and 22% over all seasons, where chance gives 25, 50 and 25.
- **Whole encounters as units:** -0.06 (-0.22 to 0.09), widened -0.29 to 0.17, and -0.07 widened to 0.09 for the nearest. The same verdict.
- **Without the days of other animals,** 16 newcomers fewer: -0.05 for both, widened to 0.18 and 0.20 by days and to **0.27** and 0.17 by runs of dates. The same verdict, but close to the limit of 0.30 ([output](../experiments/newcomer-course/flagged.txt)). @DenisSergeevitch asked for this check on [#3173](https://github.com/DenisSergeevitch/whales2human/pull/3173#pullrequestreview-6514796848). The common way stays too, +0.78 and +0.83 for hunters 200 m deeper, p .0002 or less with one random turn for each run of dates.
- **Nearer than 1.5 km** newcomers of the test even moved away a little, -0.18 m/s (-0.34 to -0.05, widened -0.41 to 0.00). In 2018-2019 they did not (-0.03). We do not count it.
- Whales that hunt already [do not steer to one gap](../theories/failed/gap-keeping.md) between them either.

## What it means

- **A rival gets weaker.** If whales turned the same way only because each found the same food at depth, a whale that has just left the surface would not know that way. It does. Food can still be the reason for the way of the *group*, found on earlier dives.
- **What remains:** a course the group keeps from dive to dive, set by listening, by habit or by moving food.
- **For a listener:** what the clicks of the others foretell is the *way*, not a *place* to go to. A newcomer that listened for the whales with food and joined them would swim towards them, and that is not what we see in its first minutes. If the clicks are used at all here, then for keeping a course beside the others.
- The way is easier to foretell than the depth. For the depth at which a newcomer stops [the same question](../theories/failed/newcomer-depth.md) was not confirmed.

## What it does not show

- **Listening, following or a signal.** See above.
- **That no whale ever joins another.** Slower than 0.30 m/s, later in the dive, or at the surface before we hear it, whales may go to each other. If a few do and most do not, the mean hides them.
- **The start of the dive at other places.** 116 of the 120 newcomers of the first test are from Blake Escarpment, as are all of 2018-2019. The [other places](#at-seven-other-places) have new whales, but not surely ones that begin to dive. A recorder that turns a little is not excluded there. 30 are from one day, 10 September 2018, and 9 to 11 September are one encounter.
- **The surface.** We hear a whale only when it clicks, in the middle at 276 m in these first minutes. What it did above we do not know.
- **A forecast in use.** Who counts as a newcomer or a hunter is decided a little later: a newcomer by a minute of steady descent, a hunter by being heard for 30 s beside it, so that the two are surely two whales. The velocity of the hunters uses nothing after the first click.

## Next test

Tags with a compass on two whales of a group, one that dives while the other hunts: does the course of the dive follow the partner's *change* of course made since both were last at the surface? Only that would part following from an old agreement.

## Replay

From a table, no sound, seconds for the score: [`experiments/newcomer-course`](../experiments/README.md#the-course-of-a-newcomer). Sources: [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), our tracks of twelve deployments, 2017 to 2020, five of which have such newcomers. The lander of 2018-2019 tilted twice in autumn 2019. Its tracks use the verticals of [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968).
