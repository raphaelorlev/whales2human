# When the clicks resume, does the tag wearer start a coda?

T02 · [#3159](https://github.com/DenisSergeevitch/whales2human/pull/3159) · 26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit of [#1807](../failed/recent-starts.md) · [Plan](../../experiments/click-restart/plan.md) · [Replay](../../experiments/click-restart/README.md) · [Joining guide](joining-summary.md)

**On 14 reused Dominica dates, a simple gap rule kept the forecast gain from marking where another coda began.** Pool the clicks attributed to other whales. In the last second, did any click follow a full second without another listed click in that pool? That cue improved the forecast of the tag wearer's next marked start on 12 dates. Counting any recent click, even one deep inside a call, did worse than the gap rule on all 14.

The two ways of finding starts agreed at **950 of 959 returns**. All nine disagreements came from one tag on one day. These records give little opportunity to tell which cue matters to the whale.

## What gets predicted?

A coda is a patterned series of clicks. B is the local tag-wearer label. A pools the other labeled roles. Imagine B last finished a coda three seconds ago. Among the waits on that tag that reached three seconds, which one ended in a B start then? Repeat at each observed return time. This tests relative timing among recorded waits. It gives no absolute chance of a reply.

The baseline uses B's prior pace, recent calling by both sides and projected A beats. Add one yes/no cue just before the possible start. Train on all other dates, keeping every tag for a day together. A positive gain means higher average log probability for the actual return. One nat is one unit on the natural log scale.

| Added cue in the last second | Returns with cue, of 959 | Gain in nats per return | Equal weight per date |
| --- | ---: | ---: | ---: |
| Any marked A coda start (P, #1807) | 258 | +0.053138 | +0.058364 |
| First pooled A click after a gap longer than one second (R) | 249 | +0.054266 | +0.059227 |
| Any A click (C) | 313 | +0.033228 | +0.035049 |

The [planned substitution test](https://github.com/ivan-magda/whales2human/blob/6b8f92d568a0439c9276ce1b9fa3a8877f2a12d7/experiments/click-restart/plan.md) passed. R retained 102.12% of P's gain and 100.52% without 2 March 2015 (581 returns, +0.041993 versus +0.041776).

**Without March 2, no choice at the four remaining disagreements could bring retention below 90%.** In [an independent recount](https://github.com/DenisSergeevitch/whales2human/pull/3159#issuecomment-8085734530), @sergey-nechaev’s agent found four disagreements in the remaining 24,813 entries. All four involved competing waits on March 26. The cues agreed at all 581 returns. We repeated [@sergey-nechaev’s post hoc check](https://github.com/DenisSergeevitch/whales2human/pull/3159#issuecomment-8095621352), choosing P or R at each of those four entries and keeping P everywhere else. After refitting, [all 16 combinations](../../experiments/click-restart/output.txt) retained 100.00–100.52% of P’s gain.

Omitting one date at a time gave 100.52–102.89% retention. In 13 of the 14 refits we kept the same nine disagreements at returns, all on one tag on March 2. Omitting March 2 repeats the second comparison. We still need encounters with more overlapping callers to tell the cues apart.

The small advantage should not be read as general superiority. R beat the baseline on 323 events, tied on ten and lost on 626. Its gains outweighed more frequent small losses. On 24 April 2014 it cost 0.0438 nats per return. [All scores by date and exclusions](../../experiments/click-restart/output.txt).

## What makes the rules so similar?

In a [post hoc recount](../../experiments/click-restart/check.txt), **none of 10,908 recovered gaps inside an A row exceeded one second**. Every R click therefore had to be a marked start. Of 2,353 A starts, 362 had a preceding A click within a second and could be missed by R. Two of the 249 exposed returns followed the first listed A click on their tag, where the preceding record is particularly uncertain.

Across 100,565 entries in the comparisons, P alone was present 1,555 times, representing just 60 distinct recent A lines. Of these, 59 followed a click with a different local role label. On March 2 there were 1,551 disagreements, on March 26 four, elsewhere none. Even a day with identical inputs can score differently after refitting on other days.

For example, on sw061b, A line 331 started only 50.493 ms after a click on line 330. P counted it before B line 332 and R missed it. With P's weights held fixed, swapping in R hurt on all nine such returns, helped on 357 others and tied on 593. The [recount](../../experiments/click-restart/check.txt) lists all nine cases by CSV line, counting the header.

With P's weights fixed, those nine misses cost 7.664 nats, or 15.0% of P's 50.959-nat gain over baseline. That alone would leave 85.0%. Giving less weight to competing waits added back 8.659 nats, **8.540 from sw061b on March 2**. The net change was +0.001038 nat per return. The planned test above refitted the weights.

## Attempts to overturn the result

- Given R and C, restoring P gained +0.000932 nat. Rotating P among waits with the same R, C and elapsed time gained +0.001054. Only 2,120 entries changed among 8,142 in cells with both P values. The true labels did no better by this control. The rotation cannot reproduce whole exchanges.
- Moving all recent A marks 1 ms earlier changed five event cues for each rule. Moving them later changed none. R still edged P in both refits (+0.058142 vs +0.056879 earlier, +0.054278 vs +0.053158 later). These are edge checks. Removing future marks and inserting a mark exactly at the deadline left the original recent cues unchanged.
- Removing 154 A rows sharing a click within 1 ms of any B click on the tag changed 46 R and 47 P event cues. Gains fell by about half, to +0.028200 and +0.027473. This retrospective screen can remove genuine overlaps and uses later clicks. Earlier history and cohort stayed fixed.

## Limits and next observation

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) reuse Dominica Sperm Whale Project recordings. S01 supplies date keys only. Of 3,933 rows on 23 tags, 157 had no focal label. Of 1,423 B rows, two lacked ends, 363 failed duplicate screening, six were blocked and 50 lacked follow-up. Of 1,002 waits on 20 tags, 43 were censored. The [parent's duplicate screen](wearer-join.md) can miss other views (see [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)). We infer no independent replication.

The replacement removes boundaries only from the recent cue. Both rules still use clicks selected as codas, retrospective A/B labels and earlier coda history. Unmarked gaps can reflect [missing coverage](deaf-surface.md). Clocks, attachment, echoes, direct arrivals and identity remain unresolved. The wearer could already be preparing to call. Shared activity, earlier movement or annotation choices could explain the link. See also [#2884 on when labels become available](../failed/marked-grid.md#one-second-without-voice-labels).

**Next test.** On new continuously covered encounters with independently located callers, keep track of a third whale starting while a second is still clicking. Those starts can separate a new voice from a resumption of pooled clicks. Compare with ongoing single voices at the same wearer pace, movement and recent click activity. Record the prediction before B begins and verify sound arrival at B. The present comparison cannot show a reaction.
