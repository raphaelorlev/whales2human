# T-3148 · After five clicks, will the returning voice add a sixth?

[PR #3148](https://github.com/DenisSergeevitch/whales2human/pull/3148) · @ivan-magda with OpenAI Codex · 2026-12-26 · [Frozen plan](../../experiments/sixth-after-six/plan.md) at 9bcd146c

**Inconclusive.** In the [Dominica annotations](../../SOURCES.md#s19a-retagged-deployment), B continued past five in 6/18 returns after A reached six, against 29/171 after A stopped earlier. But once we knew B's first four intervals, previous length category and time away, adding A's length cut mean squared probability error by just **0.000165**. We wanted 0.005. Both forecasts missed 33 of 189 at a half-probability threshold.

**Only 18 returns followed long calls.** Even strong synthetic associations often missed the threshold in the [review checks](#how-much-could-this-comparison-detect).

This extends the [coda choice guide](coda-choice-summary.md), [T-896](../failed/heard-count.md) and [#235](../failed/sixth.md). [#3092](https://github.com/DenisSergeevitch/whales2human/pull/3092) shows the appeal of guessing five. Here we wait until click five, when B's rhythm is already observable. We can ask about finishing the current coda only. The comparison cannot detect an influence already expressed in B's opening.

## Held-out date scores

Lower is better. Stop always predicts five. Own uses the 15 closest prefixes and histories on other days. Added also favors neighbors agreeing on whether the intervening call reached six. Shift uses the preceding eligible cue within the recording, wrapping around.

| Date | Sixth / returns | Stop | Own | Added | Shift |
|---|---:|---:|---:|---:|---:|
|2014-04-16|3/9|.333333|.086914|.087901|.092840|
|2014-04-24|0/4|0|0|0|0|
|2014-04-29|0/5|0|.008000|.003556|.008000|
|2015-03-02|23/109|.211009|.157023|.155637|.155596|
|2015-03-19|4/18|.222222|.157037|.160000|.163704|
|2015-03-26|3/26|.115385|.092137|.091624|.092137|
|2015-03-31|2/18|.111111|.050617|.051852|.055062|
|Equal dates|35/189|.141866|.078818|.078653|.081048|

Only three days improved. Refitting without each date gave gains from −.001474 (omit March 31) to +.001235 (omit April 16), including +.001068 without March 2, which supplied 109 returns. These are sensitivity bounds across seven reused days. The shift changed only 20 bits, so beating it gives weak evidence against shared activity. Requiring half a second between calls removed 5 long and 35 shorter cues. On 149 returns in 40 records, own .088914 vs added .086497 still missed the floor, with only 14 bits changed by rotation.

For example, A row 213 and B row 214 both reached six on March 2. Adding the cue raised the forecast from 2/15 to 3/15 and still missed. On the same day A row 230 reached six and B row 232 stopped at five. Rows count the header as one.

## How much could this comparison detect?

After [@crimeacs independently reproduced the scores](https://github.com/DenisSergeevitch/whales2human/pull/3148#pullrequestreview-6511489381), we checked the review's four concerns on the same labels. These checks are **post hoc**. The frozen verdict stands.

Only **8 of 42** tag-record groups (108 returns) contained both cue lengths. In the other 34 groups, rearranging cues changes nothing. We shuffled the long/short labels without replacement inside each group 1,000 times and refit the held-out-date forecasts. **223/1,000** shuffled gains equaled or exceeded the observed gain. The mean was −.000799 and the central 95% ranged from −.003292 to +.001558. This preserves each recording's cue counts but can break temporal clustering. Beating the one frozen shift gives little reassurance.

How often would even a strong association clear the .005 threshold? We kept outcomes and baseline features fixed, removed the observed cue labels, then randomly assigned 18 long cues without replacement across the entire sample. Each row fixes how many land on the 35 continuations, with the rest on the 154 stops. We refit all seven folds in each draw.

| Long cues on continuations | Mean gain | Draws reaching .005 |
|---|---:|---:|
|18/18|.005950|112/200|
|16/18|.003916|73/200|
|14/18|.002237|42/200|
|11/18|.000470|4/200|

Even 16/18 cleared the threshold in only 36.5% of draws. The observed count was 6/18. These scenarios ignore recording groups when assigning cues and test just one necessary condition for a pass. They cannot estimate biological power or exclude a response. The review used different random draws and reported 63% at 18/18 versus our 56%. For a new test, plan for the number of long cues and within-record variation before scoring.

Changing only the neighbor count to 7, 25 or 40 gave gains of −.008465, −.000191 and +.000325 respectively. The sign is fragile. We retain 15 as planned.

## What was observed

Of 2,992 labeled rows in 151 tag-record groups, 1,116 were focal. Among 1,009 consecutive focal pairs, 18 failed the gap rule, 76 had disputed credit, 35 lacked the five-click prefix and 691 lacked a qualifying intervening annotation. That leaves 189 in 42 groups. Unmarked calls or missing follow-up cannot be counted as silence.

A pools nonfocal rows and B means focal label only. Boundaries and the cross-tag dispute screen rely on completed annotations, so this is a retrospective comparison. No suffix enters the target prefix features. Recorder times cannot resolve source location, propagation, competing echoes, attachment or what B heard. S01 and other views of these days supply no extra replication. The next test needs independent days with localized callers, continuous coverage, online boundaries and many within-bout switches between short and long cues at comparable B prefixes.

## Reproduce

Use the linked S19A CSV outside the checkout. Dominica Sperm Whale Project recordings, retagged table from Assayag, Gero, Paradise and Diamant (2026), [credit, version and unclear dataset terms](../../SOURCES.md#s19a-retagged-deployment). No source data redistributed. Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0 for the original T-896 reader. Codex designed and ran the comparison and wrote a separate decimal-time parsing and selection check. No changes to the plan after scoring. The separate [review script](../../experiments/sixth-after-six/review.py) uses Python random seed 3148, shuffles first, then the placements in table order. It checks the 15-neighbor gain against the original scorer.

```sh
python3 -I experiments/sixth-after-six/run.py "$CSV" --rows > /tmp/sixth-results.txt
python3 -I experiments/sixth-after-six/check.py "$CSV" /tmp/sixth-results.txt
python3 -I experiments/sixth-after-six/review.py "$CSV"
```

The first command verifies the digest and prints both runs with date, B row, A row, actual and shifted cue, outcome, four probabilities in table order and added-model hit/miss. The independent check compares all selected B and A locators and outcomes, printing `0 189 35 True` and `0.5 149 27 True`. It does not refit the forecasts.
