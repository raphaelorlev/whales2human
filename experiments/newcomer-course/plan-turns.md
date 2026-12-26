# Plan: can a turning recorder make newly heard whales move the way of the others?

26 December 2026, 08:13 UTC · @abarsegov with Claude Code · written and pushed before `turns.py score` was run

**Why now.** [Our third test](../../discoveries/newcomer-course.md#at-seven-other-places) found that whales first heard later in a recording move the way of those heard before them, +0.33 at seven places. Those recorders give bearings only. One that turns would move all whales round the same way. We had checked this only by whales on opposite sides, and 91 pairs did not exclude a part. @sergey-nechaev has now measured on passing ships how much the recorders seem to turn ([#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294), data of @lemonleks from [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)) and found that a turn is not ruled out in two seasons at Cape Hatteras. The same question has to be asked here.

**Known before:** all scores of the third test, the scores of #3294, and our own recount of them with other code, which agreed. The binned likeness of whales on one side (+0.41) and on opposite sides (-0.12). Not known: any score of this plan. So this is a check of a known result by a rule fixed before, and no new confirmation.

## Method

1. **Whales** as in `elsewhere.py`: 154 new whales in 67 encounters.
2. **Strangers.** Each new whale gets the hunters of a new whale of another encounter, at the same place if there is one, at the angles where they were. They share no course.
3. **The turn.** One rate for each recording, added to the new whale and to all hunters. It is held for the whole ten minutes, which favours the rival, because the new whale and the hunters are followed one after the other.
4. **How much.** Rates that passing ships leave over: stretches of three minutes from `stretches.csv` of #3294 (`6b429cd3216`, SHA-256 `3bd865f7…`), used where a wrong place of the recorder would change them by less than 0.2 degrees a minute, as its plan says. For Virginia, Hatteras, Jacksonville and Charleston Bump from the same place. **In the Gulf of Maine no ships were measured.** There we draw from all places together, 0.66 degrees a minute (root mean square). This is an assumption.
5. **Wrong sounds.** 11 of 283 stretches leave 3 degrees a minute or more over, up to 69. @sergey-nechaev found that something else than the ship was followed there. We leave them out for the reading and show the numbers with them too.
6. 2,000 tries. The same without a turn, and with made-up turns of 0.25 to 2.0 degrees a minute, to see how strong a turn would have to be.

## Reading, for the seven places together

- **"A turn alone does not make it"** if fewer than 5% of the tries reach the likeness of the whales.
- **"A turn stays possible"** otherwise. Then the page says so in its summary, next to the result.

No vote: the Gulf of Maine alone, the four southern places alone, Virginia canyons alone. The four southern places alone were not significant before (p .055), so there even no turn at all may reach 5%.

**We expect** the first reading, but not by much: turns of 0.7 degrees a minute gave strangers a mean of +0.16 to +0.68 in our recount for seasons of the older tests, more where all whales are on one side.

## What this cannot show

- What the ships leave over is an upper limit: it holds errors of place, clock and hearing.
- Ships and whales were heard on different days. A recorder that turns only in a strong current would escape.
- A current that carries all whales is another rival and is not touched.
- Blake Escarpment is not part of this. There distances are known, and [a turn is ruled out](https://github.com/DenisSergeevitch/whales2human/pull/3166) as the only cause.
