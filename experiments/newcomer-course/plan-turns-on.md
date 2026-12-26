# Plan: does a turn of the recorder go on for long enough?

26 December 2026, 08:24 UTC · @abarsegov with Claude Code · written and pushed before `turns_on.py score` was run

**This is a second try, after the first failed.** [The first plan](plan-turns.md) asked whether a turning recorder can make newly heard whales move the way of the others at seven places. By its rule a turn stays possible, and that verdict stands on the page whatever comes out here. We ask again because the first plan gave the rival more than ships allow. It let the recorder turn at one rate for the whole ten minutes.

**The point.** A new whale is followed *after* its hunters: the middle of its first minutes lies 225 s after the middle of theirs (medians 90 s after and 135 s before its first click). So a turn makes the two alike only if it goes on, at the same rate and in the same sense. If the recorder swings to and fro, it does not. Passing ships can tell: their stretches of three minutes follow each other.

**Known before:** everything named in the first plan, its scores, and that at six recorders two thirds of the passages of a season lie within 0.9 to 1.6 degrees of one direction ([#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294)). From this we expect turns that do not go on. **Not looked at:** how the rates of neighbouring stretches go together. We counted them only.

## Method

1. Whales, strangers and score as in the first plan. The likeness of the whales is +0.328.
2. **Two rates for each recording,** drawn as a pair from ships: two stretches of one passage. The hunters get the first, the new whale the second.
3. **Two distances in time:** the second stretch begins 180 s after the first (110 pairs in 59 passages), or 360 s (53 pairs in 36 passages). The true distance lies between. At 180 s the two stretches share half a minute of sound at their border. An error there would make them look opposite and would favour us, so 180 s alone is not enough.
4. The same stretches as before: a wrong place would change them by less than 0.2 degrees a minute, and less than 3 degrees a minute are left over. Errors that last, such as a wrong place of the recorder, look like a turn that goes on. That favours the rival.
5. Pairs are drawn from all places together. There are only 8 from Virginia canyons, 14 from Hatteras, and none from the Gulf of Maine, where no ships were measured.
6. 4,000 tries. Then the passages of the ships are drawn again 200 times, 400 tries each, because there are few of them.

## Reading

**"A turn alone does not make it"** only if, at 180 s *and* at 360 s,

- fewer than **2.5%** of the tries reach the likeness of the whales (half the limit of the first plan, because this is a second try), and
- in 95% of the draws of passages the share stays below 5%.

**"A turn stays possible"** otherwise.

No vote: the Gulf of Maine and the southern places alone, and made-up rates of 0.66 degrees a minute with a correlation of -0.5 to 1 between hunters and new whale, to see how much of a turn has to go on.

## What this cannot show

- **In the Gulf of Maine the recorders themselves were not measured.** A pass says "if they stand as still as those further south".
- Ships and whales were heard on different days. A turn only in a strong current would escape.
- A current that carries all whales is not touched, nor is anything said about listening.
- It is no new evidence for the likeness itself, only about one rival.
