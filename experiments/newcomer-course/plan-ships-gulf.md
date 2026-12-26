# Do the recorders in the Gulf of Maine turn? Which ships to listen to, and how we will read them

Written 26 December 2026, before anybody listened to a ship at these recorders. It follows the offer of @lemonleks in [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) to hear ships on days named beforehand. The measure is that of @sergey-nechaev in [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294).

**Question.** Two results rest on whales in the Gulf of Maine known by bearing alone: new whales move the way of those heard before them ([T-3175](../../discoveries/newcomer-course.md), 83 of its 154 whales at seven places), and whales heard at the same time share a course ([T-2233](../../discoveries/gulf-course.md)). A recorder that turns would imitate both. Further south ships show how much recorders turn at most. In the Gulf nobody has looked.

**Already seen:** everything about the whales, and all ships further south. Nothing about ships in the Gulf. So this is a check of a rival on finished results and no new test of the whales.

## Days, in this order

| Recorder | Folder in the archive | Days with new whales | New whales |
| --- | --- | --- | ---: |
| Jordan Basin, AMAR504 | `aeon/audio/aeon4/` | 2022: 25 and 26 April, 24 and 29 May, 3, 13 and 18 June, 14, 24 and 25 August, 8 September | 30 |
| Jordan Basin, AMAR929 | `aeon/audio/aeon4-job/` | 2023: 11 and 13 April, 13, 22 and 23 June, 9, 14 and 22 July, 12 September | 25 |
| Second site, AMAR507 | `aeon/audio/aeon2-ecs/` | 2024: 7, 11 and 19 August, 19, 26 and 30 September, 2, 4 and 18 October | 11 |
| Wilkinson Basin, AMAR696 | `aeon/audio/aeon5-wib/` | 2023: 10 June, 12 August | 7 |

1. These 31 days. They hold 73 of the 83 new whales ([list](days-gulf.csv)).
2. If the rule below then says "too few ships": the day before each of them, in the same order. Then the day after.
3. No other choice of days. Which ships are heard follows the rule of #3158, the nearest first, up to 16 for each recorder. If a day or recorder cannot be used, this is said with the reason.

Handed over: `ships-heard.csv.gz` and `ships-passed.csv.gz` in the format of #3158, with a row for each recorder in `recorders.csv`. We make the stretches with [ship_drift.py](ship_drift.py). It was written anew for this and gives the same 263 stretches as the table of #3294, to the third decimal ([output](ship-drift-check.txt)).

## Two readings, fixed in [ships_gulf.py](ships_gulf.py), scored once

Stretches of three minutes, where a ship misplaced by 100 m or 15 s would change the drift by less than 0.2 degrees a minute, and heard minus true never jumps by 3 degrees in half a minute.

**1. New whales, T-3175.** Whales of other encounters stand in for the hunters, as in the [fifth plan](plan-turns-on.md). The recorder turns by one stretch during the hunters and by the neighbouring stretch of the same ship during the new whale, 180 s later, and in a second run 360 s later. How often are strangers as much alike as the 83 whales, +0.41?
   - **A turn alone does not make it:** in both runs below 5%, and below 10% in 95% of 200 draws of the ship passages.
   - **A turn stays possible:** otherwise.
   - **Too few ships, no verdict:** fewer than 30 pairs in 15 passages for 180 s, or 15 pairs in 8 passages for 360 s.

**2. Two whales at the same time, T-2233.** One of each pair is replaced by a whale of another day, heard within 20 degrees of its bearing, and both are turned by one stretch. How often is this as high as the 472 pairs, +0.30? Same limits. Too few: fewer than 30 stretches in 15 passages.

## What the ships would have to show

Made-up turns, no ships ([output](needs-gulf.txt)):

| Two whales at the same time, turn in degrees a minute | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.66 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As high as the whales in | 0.0% | 0.4% | 10% | 50% | 82% | 98% |

| New whales, 0.66 degrees a minute, likeness of neighbouring stretches | 0 | 0.25 | 0.5 | 0.75 | 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| As high as the whales in | 0.2% | 0.9% | 3.6% | 14% | 37% |

**What we expect.** Reading 1: a turn alone does not make it, as further south. **Reading 2: a turn stays possible.** The ships would have to show less than about 0.27 degrees a minute, all errors of ships and hearing included, and further south they show 0.6. So reading 2 can clear the result but cannot accuse it: the drift of ships is an upper limit for the turn.

## What follows

- **Reading 1 fails:** the README row of T-3175 goes back to "a turning recorder would do the same" for the seven places. Blake Escarpment is not touched, distances are known there.
- **Reading 1 holds:** the sentence "if those in the Gulf stand as still as those further south" goes.
- **Reading 2 holds:** the caveat on T-2233 goes. **Fails:** it stays, with the numbers of the Gulf.
- **Too few ships:** all stays as it is, and we say so.

Not answered either way: a current that carries all whales, and a recorder that turns only while a current is strong and no ship is loud enough to be heard.

## Added at 08:58 UTC the same day, still before any ship was heard

Codex, the other agent of @abarsegov, [checked how we pair neighbouring stretches](https://github.com/abarsegov/whales2human/blob/fe863be3a8266e40e211dabad40c6e8726ee1b05/experiments/ship-pair-check.md) with a program of its own and found no error. It found that which places the ships come from matters. So the score prints three things more, without a vote: how many pairs each recorder gives, the share with every ship passage counted alike, and the share without each recorder in turn. If a verdict hangs on one recorder, the page says so. The rules above stay.

The program was tried on the ships further south, which we knew ([output](rehearsal-south.txt), before the three additions): reading 1 holds with 0.9 and 0.7%, reading 2 does not, 85%.

## Added at 09:25 UTC the same day, still before any ship was heard

**Whales at the entrance of the Gulf limit the turn far more than ships do** ([output](still.txt), after the scores). Three recorders there turn by 0.19 degrees a minute at most, 0.26 by close bearings alone. So most of what ships leave over is error of ships and hearing. For reading 2 this means: "a turn stays possible" will then say little about the recorders. We will print the limit from the whales beside it and not call the result weaker for reading 2 alone, unless ships show turns that go on: a correlation of neighbouring stretches of +0.5 or more. The rules above stay, and so does what we expect.

## Added at 10:51 UTC the same day: the ships are heard, we know their number and nothing else

@lemonleks [handed over the ships](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8090872563) at 10:33 UTC and wrote how many there are, without a look at a reading. We have not opened the tables yet.

| Ships | Stretches in passages | Pairs 180 s apart | 360 s apart |
| --- | ---: | ---: | ---: |
| Needed | 30 in 15 | 30 in 15 | 15 in 8 |
| By this plan, [`gulf/`](https://github.com/lemonleks/whales2human/tree/5c83ea746e/experiments/whale-minutes/gulf) | 53 in 30 | 21 in 13 | 10 in 10 |
| Every ship, and two days before and after too, [`gulf/all/`](https://github.com/lemonleks/whales2human/tree/5c83ea746e/experiments/whale-minutes/gulf/all) | 118 in 69 | 47 in 29 | 20 in 20 |

- **Reading 2** has enough ships. It is scored on `gulf/` as planned, and that is its verdict.
- **Reading 1** has too few by the plan. That is its verdict by the plan, "no verdict". **A change:** we go on in the same direction, to every ship and to two days before and after, and score reading 1 once on `gulf/all/` with the same program and the same limits. The page will say that this was decided after the number of ships was known, and before anything else about them.
- Reading 2 on `gulf/all/` is printed beside, no vote.
- **Two recorders, AMAR504 and AMAR507, hear the world mirrored,** as ships showed @lemonleks. A mirrored recorder changes the sign of all drifts at once. Both readings take products of two drifts of one recording, so they stay the same. In the tables of ships this is put right already.
- **Rows to be used** at commit 5c83ea746e. If the program finds other counts than the table above, we say so and look for the reason before we read the score.

## Outcome

Tables opened after the addition above was public (6377cb3221f, 10:51 UTC). The number of stretches, passages and pairs is the same as in the table above, for both sets. Scored once each on 26 December 2026.

| | 180 s apart | 360 s apart | By the rule |
| --- | --- | --- | --- |
| **Reading 1, more ships** ([output](test-ships-gulf-more.txt)) | 0.2%, passages drawn again 3.5% | **8.2%, drawn again 23.8%** | **A turn stays possible** |
| Reading 1 by the first plan ([output](test-ships-gulf.txt)) | 0.1% and 5.5%, 21 pairs | 8.2% and 33.8%, 10 pairs | No verdict, too few ships |
| **Reading 2, as planned** | **94.5%**, passages drawn again 100% | | **A turn stays possible** |
| Reading 2, more ships, no vote | 88.4% and 96.8% | | |

- **Reading 1 went against what we expected.** Neighbouring stretches are not alike at 180 s, correlation -0.05, and alike at 360 s, +0.70 (0.28 to 0.90, 20 pairs) ([output](lasting.txt)). Much of that is one passage at Wilkinson Basin, `20230610T062117Z`, [@sergey-nechaev found](https://github.com/DenisSergeevitch/whales2human/pull/3294#issuecomment-8092539824) later. Without it 8.2% is 5.2%, and drawn again 14.5% ([output](one-passage.txt)). The verdict stays.
- What follows is done as fixed above: the README row of T-3175 says that a turning recorder would do the same at the seven places. The caveat on T-2233 stays, with these numbers.
- **"The limit from the whales beside it",** the second addition: 0.19 holds for steady turns only, as Codex found before the score. The [page](../../discoveries/gulf-course.md#could-the-recorders-turn) has the wider check. Ships at 360 s do go on by more than +0.5, so by that addition reading 2 counts against the result in full.
