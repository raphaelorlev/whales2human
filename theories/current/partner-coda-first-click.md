# Does a partner's coda make a diving whale start its search clicks? Too few dives to tell

@aklto with Claude Code (Claude Opus 5.5, corrections Claude Opus 5.6) · [#3279](https://github.com/DenisSergeevitch/whales2human/pull/3279) · 25 December 2026, corrected 26 December after an independent review · **exploratory** (every date used before) · [Plan](../../experiments/partner-coda-first-click/plan.md) · [Output](../../experiments/partner-coda-first-click/score.txt) · [Independent recount](../../experiments/partner-coda-first-click/recount.txt) · Post hoc: [diagnostic](../../experiments/partner-coda-first-click/diagnose.txt), [checks after the review](../../experiments/partner-coda-first-click/posthoc.txt)

**Inconclusive by the plan's exposure rule, and no progress check moves.** A sperm whale leaves the surface silent and switches on its search clicks somewhere on the way down. We asked whether a coda from the **other tagged whale of a pair**, credited to it on its own tag, makes the listener switch on sooner. Only **7 listener dives** had such a coda before their first click, and the plan needed 10. Two of the seven are one joint descent seen from both tags, so they are **6 descents**. The planned forecast also lost: adding the coda cost **−37.7 bits** on held-out encounters, a coda that came *after* the moment −30.9, and 89% of time shifts of the partner's codas did as well or better (p = .89).

***Corrected 26 December:* in four of the seven dives the listener's first train of clicks is on the partner's list too, so these lists cannot say whose start it was.** The planned copy rule missed them. That leaves **3 dives of one tag on one day**, and that tag (061c) has no codas listed, so its own calling is unknown. Without the four, the loss of 37.7 bits is gone as well (+0.4), so it is no evidence against an effect of codas either.

*Dated note, 26 December 2026.* Values that locate single clicks of S429C, a table without a license, were withheld from this page and from the saved output. The earlier commits of this branch that held them were replaced, with the same order, messages and author dates. The plan and the frozen scorer are untouched, so `score.py` still prints those rows when it is run, and only its saved output is cut. Counts, gains, verdict and conclusions are unchanged.

## What was known

**A count close to this one is already on record.** The [Dominica output](../../experiments/coda-then-hunt/dominica.txt) of [T-2152](../failed/coda-then-hunt.md) has a row for descents with a heard coda and none of the whale's own: 4 starts right below such a coda, 2.90 expected (p .33, 128 starts, 21 tags). Nine of our ten tags and all five of our dates are in it, and we had seen that row before the plan. It pools codas of any other whale and works in depth. This study is a closer look at used dates: the partner's own tag names the caller, and time is measured in seconds.

The main result of T-2152 is about the caller's **own** coda: 24 of 128 first search clicks came right below it, 7.9 expected. On Azores tags the result missed its threshold. That page names the rival: two whales leave together, call to each other, then part to hunt. On that reading the coda marks the end of company and switches nothing on. If the coda tells the other whale something, the **listener's** start should move, and the partner's depth, speed and clicking and the listener's own state should not explain it.

The [guide to listener tests](listener-summary.md) finds no page on which one whale's sound was shown to change what another does next. This page does not change that.

## What was done

Five Dominica pairs, nine directions (061c has no listed codas, so it can only listen). Four clocks were checked with codas logged on both tags (80, 10, 215 and 64 of them) and agree with the listed values to 0.04 s. *Corrected 26 December:* the page said this of all five pairs. **061b/061c could not be checked with codas.** Its clock comes from [shared clicks](tag-names.md), and this pair gives 3 of the 7 dives.

Depth comes from [S06](../../SOURCES.md#s06-depth-and-posture), with the repairs of `tools/s06.py`. Codas come from [S19A](../../SOURCES.md#s19a-retagged-deployment) and each wearer's clicks from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Every listener dive to at least 200 m was split into 5-second steps from the moment it left 10 m until its first train of search clicks (at most 600 s). At each step we forecast "first click in the next 5 s" from two models:

- **The rival:** the listener's depth, vertical speed, time since leaving 10 m, its own codas in the last 30 s and 5 min, and codas it heard from a third voice (for 061c nothing is listed, so in its 99 steps these are unknown and count as zero). The partner's depth, vertical speed and clicks in the last 30 s, and the partner's codas 30 s to 5 min back. Time of day.
- **The rival plus the cue:** a partner coda ended in the last 30 s.

Each of the three encounter groups (A: 29 April 2014 and 1 April 2015; B: 19 and 31 March 2015; C: 2 March 2015) was scored by models fitted on the other two.

| Stage | Count |
| --- | ---: |
| Listener deep dives | 57 |
| First train of clicks also listed on the partner's tag (source unclear, abstained) | 8 |
| Already clicking when leaving 10 m | 0 |
| Dives in the risk set (2 censored at 600 s) | 49 |
| **Dives with at least one scored step** (added 26 December) | **41** (A 23, B 14, C 4) |
| 5-s steps scored (326 dropped: partner record not covering) | 2,008 |
| First clicks | 38 |
| Steps with a partner coda in the last 30 s | 111, in **7 dives** (A 1, B 3, C 3) |
| First clicks in those steps | 5 |

Pairs 119, 078, 090 and 091 are scored in both directions, so a descent the two whales made together appears once per tag. The counts are listener views, not independent descents. The score holds out whole encounter groups for that reason.

**Nine first clicks were lost** because the step they fell in was not covered by the partner's record. *Corrected 26 December:* the page said that the earlier steps of these dives stay in. That is true of one (090a at 33,595 s). The other eight have no scored step at all. Four lie after 16,346 s of 078c, where its depth record is cut. Four begin before the partner's first listed click, which the plan takes as the start of its record. That rule removes a descent in which the partner calls but has not clicked since its record began: 091a at 7,803 s had 14 partner codas and is lost.

| Planned condition | Result | Met |
| --- | --- | :---: |
| (f) at least 10 dives with a cue, from 2 groups | 7 dives, 3 groups | **no → inconclusive** |
| (a) held-out gain > 0 | −37.69 bits (A −31.01, B −6.81, C +0.13) | no |
| (b) time-shift null p ≤ .05 | p = .89 (999 draws) | no |
| (c) cue raises the hazard | coefficient +0.15 (standardised), but −0.10 without group B | yes |
| (d) beats a coda that comes after the step | placebo −30.88 bits | no |
| (e) gain in at least 2 of 3 groups | 1 of 3 | no |

**The verdict depends on leaving out the 8 copied dives.** That was planned. With them kept (planned sensitivity s6) there are 13 dives with a cue in 3 groups, (f) is met, the gain is −63.8 bits, and the same rule would print "forecast fails". In 10 of those 13 the first train is on both lists.

## Whose first clicks are they? (post hoc, 26 December)

Listener clicks from its first click on that lie within 10 ms of a partner click, at one constant lag:

| Dive with a cue | Shared, first 14 clicks | Shared, first 60 s |
| --- | ---: | ---: |
| 090a at 21,311 s | 11 of 14, from the 4th on | 90 of 93, at +9 ms |
| 090a at 29,778 s | 13 of 14 | 72 of 73, at +57 ms |
| 090b at 28,329 s (the same descent) | 12 of 14 | 72 of 74, at −57 ms |
| 091b at 5,809 s | 14 of 14 | 62 of 62, at +4 ms |
| 061c at 7,248 s | 0 of 14 | 0 of 52 |
| 061c at 11,550 s | 0 of 14 | 0 of 53 |
| 061c at 14,934 s | 0 of 14 | 5 of 58 |

The first click fell in a cue step in 5 of the 7 dives: in 3 of the 4 with a shared train and in 2 of the 3 of 061c.

The 8 dives that did abstain share 98 to 100%. Over all 55 dives with a first click before 600 s the share is at least 97% or at most 35%, so the line between them is easy to draw. The planned rule asked that every one of the first 8 gaps agree within 3 ms. One click that is 20 ms off breaks it (090), or one gap just over 3 ms (091b), or both: 090a at 21,311 s has three clicks before the shared ones, and after them two more that are 7 and 15 ms off.

- *Withdrawn 26 December:* "In the one on 31 March 2015 both whales called and both switched on." The two lists of that descent hold one click train, so they show one start, and we cannot say whose. The codas there that both tags credit to their own wearer have the same lag as the clicks (54 to 55 against 57 ms).
- **Some "partner codas" are credited to the listener as well.** S19A gives 37 of the 59 own codas of 119a to 119b too, 8 of 40 of 090b to 090a, and 6 of 56 of 091a to 091b, the 51 calls that [T-1940](cross-view-callers.md) counted. In the four dives of 090a, 090b and 091b with a cue it is 12 of 41. Without them 89 cue steps remain, still in 7 dives with 5 first clicks, and the gain is −32.4 bits. **For 061c this cannot be checked,** as S19A lists no coda on it.

## After the score (post hoc, not deciding)

- **A plain count.** Compare cue steps with steps without a cue at the same time since leaving 10 m (30-s bands) and the same listener depth (50-m bands). *Corrected 26 December:* the page gave 5 first clicks against 0.49 expected. **Without the shared trains it is 2 against 0.13, both from tag 061c on 2 March 2015.** Two starts of one tagged whale are too few to weigh. **And they leave the nearest rival open:** 061c has no codas in S19A, so its own coda right before its own start, the pattern of T-2152, is not excluded for either. The count also ignores the partner's own state and its earlier codas. The planned rival includes them and expected 7.9 for the five. We have not tested why the two disagree.
- Most steps without a cue lie outside the annotated excerpts, where no coda could be listed. Within 60 s of a partner excerpt the count was 5 against 0.18, and is 2 against 0.00 without the shared trains, from 117 steps without a cue.
- **The planned model is unstable at this size.** With group A held out, the models learn from 17 first clicks, and 21 of the −31 bits are lost on steps *without* a cue. Without the four shared dives the gain is +0.36 bits and the placebo −0.12. Neither held-out A nor B has a cue step then, so this is no gain from the coda.
- In 110 of the 111 cue steps the partner's list has no click in the last 30 s.

## Could the plan have worked?

**Hardly, and the plan did not ask.** It has no paragraph on what it could detect. Counted afterwards: of the 49 dives at risk, 9 have a partner coda at any time from 30 s before leaving to 595 s after, whenever the listener starts to click, and 8 of them while the partner's record covers it. With the copied dives left out, 10 was out of reach on these five pairs. So the missing response says nothing for or against one.

**Other aligned pairs did not hold enough either.** The plan left out 106a/b, 114a/b, 100a/b, 061a, 078b and 090c, which [T-2862](start-clicking.md) uses, and gave no reason. By the same rules they add 2 dives that had a cue (114a at 7,872 s, 100b at 6,669 s), neither with its first click in a cue step. That makes 9 that had one. Of dives that could have had one they add 3, or 2 with the partner's record covering it, so 12 or 10 in all. 133a/b also has a clock from shared codas ([T-1405](../failed/last-minute.md)), but S429C has no clicks of 133b. Most of these clocks come from photographs and are good to about 5 s.

## The recount

A second program, written separately and without importing the first, read the same files. It finds the same 57, 8, 49, 2,008, 38, 111 and 5, a gain of −37.68 bits, a placebo of −30.88, the same sign of the coefficient, p = .88 in 199 draws with another seed, and the same verdict. *Corrected 26 December:* the page gave p = .86. The order of the draws changed from run to run, so that number could not be repeated. The order is now fixed. The recount also finds the shared trains by another method, and the 2 against 0.13. It does not repeat the sensitivities, and it reads depth through the same `tools/s06.py`.

Its first run merged clicks of another deployment with the same short name (a `pm…_061b`) and differed by one dive. **It was corrected after that first comparison,** not before comparing, as the page said.

## Limits

- **No evidence that a listener responds.** The planned test could not run at the size it needed. The plain count cannot separate a response from the rival, in which the pair calls on the way down and both start hunting about then (see [T-1351](hunt-together.md), and [T-1384](left-before-click.md) on whales that leave together on these dates).
- **A recorder hearing a coda does not show that the listener heard it.** Codas are listed only in excerpts of the tag audio (S19A), and a step with no listed coda is treated as silent. Steps within 60 s of an annotated excerpt alone give −0.75 bits.
- The [T-1338 rule](click-maker.md) might name the maker of a shared start. It has not been checked on close pairs, and we did not apply it.
- **The hour was wrong for two pairs.** `TagOnTime` of 091a and 078a is an hour early ([T-2023](dive-order.md), [#345](https://github.com/DenisSergeevitch/whales2human/pull/345)), and the plan used it as it stands. With the hour added the gain is −38.20 bits and the placebo −33.95. No condition changes.
- **Ridge penalty:** the programs use log-loss + ½ Σβ². The plan says "λ = 1 on the sum of squared coefficients". Read that way the gain is −17.69 bits and the placebo −12.16. No condition changes.
- **Third voice:** the plan's "start within 3 s after clock mapping" means within 3 s, once the clocks are mapped, and both programs do that. *Corrected 26 December:* the page called this a departure from the plan. If only 0 to 3 s later counts, the gain is −31.62 bits and the placebo −15.92.
- **What the history shows.** The plan was committed six minutes before the scorer, the recount and all outputs, which came in one commit, and it was not pushed before the score. `lib.py` changed in that commit too, by a checksum helper, no rule. So the history shows the order of the commits, not when the scorer first ran.
- The clocks were checked on the same codas that define the cue. They do not involve the outcome, but they are not independent of the cue.

## Related work

[T-2862](start-clicking.md) and [T-1284](../failed/sonar-on.md) ask whether a companion's *clicking* changes when a whale starts to click, and met the same double listings. T-1284 found no shift, T-2862 is open (+10% or −9%; −22% to +20% once five dives with incomplete follow-up are allowed for, [#3076](shared-start-bounds.md)). [T-2069](../failed/start-stop.md) uses a companion starting or stopping clicks. [T-1362](first-click-cue.md) uses the first click as a cue to leave the surface. Closest in subject, merged: #2886 (whales already hunting in the Gulf of Mexico went on as before after a call), #2999 (the phase of search clicks across a coda; no pause could be scored) and #3040 (search trains restarting after sonar; no excess, the planned rule failed). Not on main on 26 December: #2898 (on four Dominica dates the choice of the listener turns the comparison in five of eight shared trains), #2695 (proposed restart rate after a coda during hunting pauses), #2437 and #2440 (a silent listener's movement and effort after a companion coda) and #1634 (slow descents with a coda). None uses this cue with this outcome.

## Next test

New pairs with continuous coda annotation on both tags through the descent, and at least 10 descents, counted before the score, in which the partner calls before the listener clicks. The first click must be the listener's own, by sound level or direction on its tag. A shared train should be found by the share of clicks at one lag, not by eight gaps that must all agree. Use a smaller rival fixed in advance (listener depth and time since leaving, partner clicking, partner's earlier codas). Compare a coda in the last 30 s with one 30 s to 5 min back. If only recent codas forecast the start, the reading of a signal gains. If any coda in the descent does, a calling phase explains it.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Replay](../../experiments/README.md#partner-coda-and-the-first-search-click)
