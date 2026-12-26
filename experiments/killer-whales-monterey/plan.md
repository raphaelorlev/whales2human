# Plan: do sperm whales fall silent when killer whales call?

@lemonleks with omp (Claude Opus 5.6). Written on 24 December 2026, **before any month that counts was opened**. Programs: [monterey.py](monterey.py) for the recordings, [silence.py](silence.py) for the score, [hidden.py](hidden.py) for the check of a yes to question 2, [look.py](look.py) for the pictures. [How to run them](../README.md#killer-whales-and-sperm-whales-off-monterey).

**Changed on 24 December, while the scan was running and before we had looked at one of its lines: [what and why](#changed-before-the-score).** The first version is [`0c4101e1d`](https://github.com/lemonleks/whales2human/blob/0c4101e1d/experiments/killer-whales-monterey/plan.md).

## Questions

Killer whales hunt sperm whales. Off Norway people played killer whale calls to five tagged male sperm whales. The males broke off their dives and clicked less. Two of them were also played noise, and that did not do it ([Curé and colleagues 2013](https://doi.org/10.1038/srep01579)). What happens when real killer whales call, and nobody plays anything?

**Asked before in this project:** [T-2672](https://github.com/DenisSergeevitch/whales2human/pull/2672) by @NikitaZhidkov, off Alaska. In the hours after the first calls of 85 visits 7% of the clicking was missing (-11 to +23%), and he left the question open. The times of the killer whales had to be read off printed drawings, and most of the callers there probably eat fish. His page says what would settle it: mammal-eating killer whales, sperm whales clicking nearby, and certain times.

A hydrophone off Monterey may have that. The killer whales heard there are mostly of the kind that eats mammals, say the makers of the detector that we use, and we take both species from the same recording.

Take a stretch of time. Sperm whales were heard in the three hours before it. Do they click less in it than their last hours let us expect, if the stretch is

1. **after the call:** the hour after a killer whale call has become certain?
2. **around the call:** the two hours that begin one hour before that?

**What a yes would mean.** To question 1: after a call there are fewer whale minutes than the whales' own last hours let us expect. To question 2 alone: silence and calls go together, and the silence may begin before we hear a call. It would not say who began.

**What we expect:** a yes to question 2. For question 1 we are not sure. In the months that we have looked at, the sperm whales were last heard before the call was certain, so there was little clicking left that could stop. Off Alaska, too, there was a fifth less clicking already in the three hours before the first call (at one recorder, seen afterwards).

## Recordings

The MARS hydrophone of MBARI lies at 891 m in Monterey Canyon and has recorded since July 2015, with a few breaks. We use the daily files at 16 kHz ([AWS Open Data](https://registry.opendata.aws/pacific-sound/), CC BY 4.0, [S470M](../../SOURCES.md#s470m-monterey-recordings)): 3,816 complete days up to 1 December 2026.

- **Development:** April 2018, October 2020 and April 2026, 91 days. The detector for killer whales was trained on these months, so they cannot count. Their minutes and alarms are [here](development), and `python3 tables.py development` runs the whole score on them ([too few encounters](development.txt), as expected).
- **Test:** the other [3,725 days](days-test.txt). We have listed their names and sizes and opened none.

**Seen before.** In the development months we looked at both species together. By the rule below there are six encounters in April 2018, none in October 2020 and one in April 2026. Before two of them sperm whales had been heard in the last three hours. In neither of the two hours after the call did we hear one. The last minute with clicks was 54 and 74 minutes before the call was certain. (The first version of the rule found twelve encounters, five of them with sperm whales before, and in none of the five hours after the call did we hear one.)

The public table of sperm whale clicks for 2015 to 2022 ([S470O](../../SOURCES.md#s470o-monterey-catalogue)) was used alone, to choose the comparison and to see how often the rule errs with made-up encounters. Its 164 visits from 17 December 2018 on are [reserved](../monterey-accuracy-reserved.csv) for later plans by [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670). Of these, too, we used the minutes in which whales clicked, and nothing about their pace or their trains. The test covers the days of 160 of them. The other four fall into October 2020. It needs the times of the clicks to find a whale, but does not look at their pace.

The authors of the detector name the days of May 2018 on which they heard killer whales. Nobody has told us anything about sperm whales on those days.

## What is counted

**Killer whales.** The detector [orca_v10](https://doi.org/10.5281/zenodo.22574816) of Duane Edgington and John Ryan (MBARI, 2026), with their own limit of 2.31, in every window of 5 s. In April 2018, a month it was trained on, it finds 360 of the 374 windows again in which they had confirmed a call by ear, although our files have half their sampling rate, and gives no alarm in 400 random windows. An alarm counts only if

- it is also at least 2 above the detector's value for humpback song. That keeps 93% of the 374 windows,
- and humpback whales were rare just before: in the hour before its minute the value for humpback song was above its own limit, 0.79, in fewer than a tenth of the windows.

**We take a call as certain** with the fifth such alarm within an hour.

Why so strict? Humpback whales set the detector off. Its makers looked at the 25 strongest alarms of an earlier version in April 2026, and [every one was a humpback](https://github.com/mbari-org/perch-hoplite-orcas-MBNMS/blob/7b4359070/docs/METHOD.md). In September 2024 they found [one to eight alarms on every day](https://github.com/mbari-org/perch-hoplite-orcas-MBNMS/blob/7b4359070/docs/RESULTS.md) and no sign of an encounter. In April 2018 they confirmed five encounters by ear, and these have 29 to 218 alarms each. Our rule finds these five and one more in that month, and one in April 2026. In May 2018, a month that the detector was never trained on, they confirmed calls on eight days. Whenever they heard three within an hour, they heard five.

**An encounter** begins with a certain call after twelve hours without one. It counts if sperm whales were heard in the three hours before the stretch, nothing is missing from the recording, the background stays about the same, and there are enough moments to compare it with.

**Humpback season.** Humpback whales sing here from autumn to spring. By this rule 13% of the hours of October 2020 can hold an encounter, 62% of April 2026 and nearly all of April 2018. We lose encounters in winter, but we could not trust them.

**Sperm whales.** In every minute we search for the chain of clicks of one whale, as in [T-2565](../../discoveries/air-guns.md), between 2.5 and 7.5 kHz. A minute with such a chain is a **whale minute**.

**Background.** Noise can hide clicks, and boats may come with the killer whales. In April 2018 a whale that we laid into the sound was found in 65% of the quieter minutes and in 35% of those that were 9 dB louder. So a moment counts only if the background between 2.5 and 7.5 kHz changes by at most 3 dB against the last three hours, and what we expect takes the background into account.

## Compared with what

With at least 200 other moments at the same hydrophone, more than twelve hours away from any certain call and with humpback whales as rare as before an encounter, after which **we would expect the same**.

What to expect we learn from all these other moments together, by least squares, separately for every length of the silence just before (0, 1, 2 ... minutes since the last whale minute, in 16 steps). The forecast uses

- the number of whale minutes in the last 5, 10, 30, 60, 90, 120, 150 and 180 minutes,
- the background in the last three hours and in the stretch itself.

For each encounter we then take the 200 or more moments whose forecast is most like its own. **Expected** is what really followed at those.

In the public table, which has no background, such a forecast explains 46% of the differences in the next hour, on days from which it has not learned. The last 6, 12 and 24 hours add 0.02 points to that, the time of day and the month nothing. Nor do surprises come again: how far an hour differs from its forecast says almost nothing about the hours 4 hours to a year later (18 distances, correlations between -0.03 and +0.03).

## Rule

Each question has a limit of 1.25%.

- **Yes** needs three things, and to question 2 a fourth.
  - If we take one of these moments at random for each encounter, so few whale minutes in all, or fewer, come out in at most 1.25% of cases. This chance is calculated exactly.
  - If all encounters are moved together by 4, 5, 6 ... days through the whole record, they fall as far short of what is expected in at most 1.25% of these moves.
  - We could hear them as well as before. Whales that we lay into the sound, no louder than those heard before the call, are found equally often in the stretch and in the three hours before, up to a factor of 0.8. And if they are found less often in the stretch, what we expect is reduced by as much for the two tests above.
  - For question 2: we would have noticed the killer whales almost as often if the sperm whales had clicked, see [the check](#the-check-of-a-yes-to-question-2).
- **No:** the whales keep more than 70% of what was expected, with the lower end of the 95% interval, and we could hear them as well as before. If the moved encounters spread more than they should by chance, the interval is widened as much.
- **Undecided** otherwise. **Too few** with fewer than 12 encounters.

**Also reported, not part of the verdict:**

- the same hour up to six hours earlier and later, which shows whether the change sits at the call,
- both questions (question 2 without [its check](#the-check-of-a-yes-to-question-2)) without the encounters on the days that [#1670](https://github.com/DenisSergeevitch/whales2human/pull/1670) has reserved,
- the same without the encounters that have alarms in the middle of humpback song in the twelve hours before them, and how many these are. The killer whales may have come hours earlier there, and we would begin too late,
- question 1 from the first of the five alarms on. That is up to an hour earlier, but only those moments are then taken after which more calls came, so clicks that hide calls could fool it,
- question 1 whatever the background does, with comparable moments 6, 24 or 48 hours away from any call, with one, three or ten alarms in place of five, and by the first version of the rule,
- how often there is a ship in the hour after the call and otherwise,
- the same for dolphins, found by the same detector with the same rule. The check of question 2 is made for killer whale calls only,
- [pictures](#do-the-encounters-look-like-killer-whales) of the sound of every encounter, judged blind.

## How the answer will be worded

Fixed now, because it is easy to say too much afterwards.

| After the call | Around the call | What the first sentence says |
| --- | --- | --- |
| yes | any answer | Once the call is certain, sperm whales click less than their last hours let us expect |
| no | yes | Silence and calls go together, and no further loss is seen once the call is certain. When it began, and who began, cannot be told |
| no | undecided or too few | Once the call is certain, they do not lose 30% or more of the expected clicking. **Whether they fell silent at the first calls stays open** |
| no | no | They do not lose 30% or more of the expected clicking, neither after the call nor around it |
| undecided or too few | yes | Silence and calls go together. What happens once the call is certain stays open |
| undecided or too few | no, undecided or too few | Open |

So a no to question 1 alone never means that nobody reacts. If the call always becomes certain 48 minutes after the first one, and the whales are silent for the first hour only, question 1 says no in 364 of 400 made-up worlds.

- **Every yes and every no is given with its ratio and interval.** "Fall silent" is used only if the ratio is below 0.3, otherwise "click less". A yes may be small: the rule asks if there is a change, not how large it is.
- **A yes for killer whales and a yes for dolphins to the same question:** the first sentence and the title name both. "Sperm whales click less after the calls of killer whales, and just so after those of dolphins". Nothing is then said about killer whales as hunters. If dolphins get a no, the first sentence says that too. If they get no clear answer, it says that this could not be told.
- **The encounters must be killer whales.** A no rules out a loss of half of the clicking only if at least six in ten of them are, each weighted with the clicking that is expected of it. If fewer are, and nothing happens in the others, the ratio stays above 0.7 although the whales lose half. In the [rehearsal](#do-the-encounters-look-like-killer-whales) both readers of the pictures saw killer whales in four of the five encounters that had been confirmed by ear. So if both see them in fewer than half of the encounters of the test, their number stands in the first sentence. A no is then called open, and a yes speaks of alarms, not of killer whales.
- **1.25% is the limit for each question, not the rate of mistakes.** In the made-up worlds without a reaction a yes to question 1 comes in 0 to 2.8% of cases, and nearly always if the killer whales only come on days on which the sperm whales fall silent anyway.

## What could this study detect?

The smallest change that we care about is a loss of **half of the clicking** in the hour after the call, on average over all encounters. We tried the rule on made-up encounters in the real sperm whale minutes of the public table, 400 worlds of each kind ([program](worlds.py), [all 51 lines](worlds.txt)). The made-up killer whales call in the pattern of one of the seven encounters of the development months, drawn at random. In three of these seven the call becomes certain only 41, 42 or 81 minutes after the first alarm. The random numbers of world i with k encounters are `default_rng([i, k])`. No world failed to give an answer. Too few encounters count as open.

- **If they fall silent for an hour from the first call on**, question 1 finds it in 48% of the worlds with 32 encounters that count, question 2 in 62%, and at least one of them in 78%. With 17 encounters it is 21%, 24% and 38%.
- **If they stay silent until half an hour after the last call**, question 1 finds it in 95%, and with 16 encounters in 60%. Question 2 does as well.
- **If half of the whale minutes are gone**, until half an hour after the last call, question 1 finds that in only 29%, and with 17 encounters in 7%. But it says no in 0 and 2 of 400. If they are silent in every second encounter only, it says no in 2%.
- **If nobody reacts** and the killer whales call at any time, question 1 says yes in 1.0% and no in 38%, question 2 yes in 2.2%. In the other worlds without a reaction question 1 says yes in at most 11 of 400, with one exception: nearly always if the killer whales only come on days on which the sperm whales fall silent anyway.

So a yes and a no will mean something, but an "undecided" is likely, and it leaves a halving open. How many encounters there will be we do not know. The development months gave two with sperm whales before them in 91 days, and these months were chosen because killer whales had been heard. We go on, because a silence that lasts until half an hour after the last call would more likely than not be found with 16 encounters, and because the recordings exist already.

| World | Count | After the call: yes / no / open | Around the call: yes / no / open |
| --- | ---: | ---: | ---: |
| **Nobody reacts.** The killer whales call | | | |
| at any time | 34 | 4 / 150 / 246 | 9 / 159 / 232 |
| in April, May, September and October only | 30 | 3 / 155 / 242 | 3 / 172 / 225 |
| from November to February only, when sperm whales are heard half as well | 38 | 11 / 19 / 370 | 20 / 15 / 365 |
| at any time, and humpback whales sing for days and hide a fifth of the whale minutes | 20 | 4 / 105 / 291 | 5 / 103 / 292 |
| at any time, and every second encounter is 6 dB louder | 21 | 0 / 91 / 309 | 3 / 83 / 314 |
| at any time, and something hides 17% of the whale minutes | 34 | 7 / 34 / 359 | 10 / 62 / 328 |
| at any time, and something hides 65% of the whale minutes | 33 | 0 / 0 / 400 | 0 / 0 / 400 |
| at any time, and clicks hide half of the calls | 33 | 7 / 129 / 264 | 6 / 124 / 270 |
| only five times each, 12 minutes apart, and clicks hide half of the calls | 34 | 6 / 62 / 332 | 0 / 1 / 399 |
| on 60 following days | 9 | 2 / 30 / 368 | 3 / 34 / 363 |
| only when sperm whales are around, and it is 2.5 dB louder each time | 39 | 1 / 48 / 351 | 2 / 174 / 224 |
| only when the clicking has dwindled | 49 | 2 / 209 / 189 | 188 / 13 / 199 |
| only two minutes after a last click | 49 | 10 / 262 / 128 | 0 / 400 / 0 |
| only after 30 silent minutes | 147 | 3 / 240 / 157 | 400 / 0 / 0 |
| only on days on which the sperm whales fall silent anyway | 33 | 393 / 0 / 7 | 306 / 0 / 94 |
| **They react.** From the first call on they are | | | |
| silent until half an hour after the last call | 31 | 379 / 0 / 21 | 380 / 0 / 20 |
| the same, half as many encounters | 16 | 239 / 0 / 161 | 241 / 0 / 159 |
| silent for one hour | 32 | 191 / 0 / 209 | 249 / 0 / 151 |
| the same, half as many encounters | 17 | 84 / 8 / 308 | 97 / 1 / 302 |
| silent for one hour, and the call becomes certain only after 48 minutes | 30 | 0 / 364 / 36 | 347 / 0 / 53 |
| silent for one hour, and humpback whales sing for days | 19 | 114 / 0 / 286 | 138 / 1 / 261 |
| silent until half an hour after the last call, and already 45 minutes before the first | 27 | 43 / 0 / 357 | 397 / 0 / 3 |
| heard in half as many minutes until half an hour after the last call | 33 | 116 / 0 / 284 | 113 / 0 / 287 |
| the same, half as many encounters | 17 | 29 / 2 / 369 | 30 / 1 / 369 |
| silent until half an hour after the last call, in every second encounter | 32 | 98 / 7 / 295 | 112 / 7 / 281 |
| heard in half as many minutes, in every second encounter | 33 | 22 / 29 / 349 | 18 / 48 / 334 |
| silent for 15 minutes | 33 | 6 / 133 / 261 | 12 / 81 / 307 |

"Count" is the median number of encounters that count for question 1, "open" is undecided or too few. A silence that is common to all sperm whales in the same hours, whatever brings it, looks like a reaction: no rule can tell it apart. "Around the call" also says yes if killer whales call only after half an hour of silence, and often if they call when the clicking has dwindled. That is no error, it is what the question asks. The check of question 2 is only imitated in these worlds: how many calls the clicks hide is known there.

## Changed before the score

**24 December 2026, 22:21 UTC, commit [`5e4de3982`](https://github.com/lemonleks/whales2human/commit/5e4de3982).** The changes were made between 21:15 and 22:20 UTC. By then 8 of the 240 parts of [the scan](https://github.com/lemonleks/whales2human/actions/runs/51660303246) were finished. We have not opened, counted or drawn any line of it, and shall not before the score. What led to the changes: a look at pictures of the development months, what the makers of the detector write about it, a review by @DenisSergeevitch, and a fourth attack on the rule.

1. **A call is certain with the fifth alarm within an hour. It was the third.** Of the eight encounters that the first version found in April 2018, only five had been confirmed by ear. (The authors had checked every alarm of an earlier version of their detector there. The one that we use finds more, so the other three could be real.) Of all twelve, two blind readers of pictures both took four for killer whales. One of these four, on 20 April 2018, had only three alarms, and the new rule loses it. In our made-up worlds, false encounters in every second place cut the chance to find a silence from 95% to 24%.
2. **No alarm counts in the middle of humpback song.** Before three of the four encounters of April 2026 humpback whales filled 42 to 91% of the hour. Before the five confirmed ones it was at most 0.3%. The moments that we compare with must meet the same condition.
3. **The check of question 2** uses only calls that were found without clicks, and also makes them 6 dB fainter. Until then it could understate what clicks hide, as the review pointed out.
4. **The wording of every answer is fixed**, above all what a yes for dolphins means.
5. **New among what is only reported:** the result without the reserved days, the result by the first version, and the pictures.
6. **The made-up encounters** now have the pattern of alarms of the seven real ones in the development months, and there are new worlds. That lowers what we expect to find. The first version promised to find an hour of silence in 84% of the worlds with 32 encounters. Its made-up calls became certain within minutes. In three of the seven real ones that takes 41 to 81 minutes. It is 48% for question 1 and 62% for question 2.

**24 December 2026, 22:59 UTC, in the commit after it.** The rule is the same. After a second look by @DenisSergeevitch and our own:

1. The numbers of all made-up worlds are those of the changed rule.
2. What a no to question 1 means is fixed for every answer to question 2.
3. Also reported: both questions without the encounters that may have begun in the middle of humpback song.
4. The first commit said that the authors had checked every alarm of April 2018 by ear. That was an earlier version of their detector.
5. The minutes and alarms of the development months are in the repository, and the sample that will be made again from the sound is fixed.

**24 December 2026, 23:28 UTC** (this line said 23:50 until 26 December, the commit is from 23:28). The output now also says how many encounters do not count and why, as @DenisSergeevitch asked. In the development months all seven drop out of question 1: five had no sperm whales before, and two fall into classes with fewer than 200 yardsticks. No number of the score changes.

The scan itself, the questions, the limits and all other parts of the rule are as they were.

## Scored on 26 December 2026, 07:11 UTC

Once, after all 240 parts of [the scan](https://github.com/lemonleks/whales2human/actions/runs/51660303246) were complete at 07:01 ([run](https://github.com/lemonleks/whales2human/actions/runs/51912853854), [output](score.txt), [result](../../theories/failed/killer-whales-monterey.md)). **After the call: no. Around the call: no.** The rule was not changed after 24 December.

**What this plan had not said.** The minutes of the development months in this folder were made without two settings that the [steps](#every-step) below name: the detector calculates in 32 bits on every machine, and a laid whale counts only if at least half of the clicks found are its own. The scan of all days had both from its start on 24 December, 20:19 UTC. So the development months, scanned again with all other days, are not digit for digit the same. No whale minute differs, all 732 alarms of killer whales are there again with 11 more, and they make the same seven encounters. But dolphins have 3,951 alarms, not 3,318, and laid whales are found in 5% fewer minutes ([again](development-again.txt), [minutes](development-again)).

## Checked before the test

**The rule.** Three sessions of another model (GPT-6.3 Astra) were asked to break it, and did so four times. They made up worlds in which nobody reacts and the rule said yes, or in which half of the clicking stops and it said no. Each time it was changed and tried on the same worlds again. All this was before anything was published. The worst of these worlds are in the table. After publication a model of another maker (Claude Fable 5.2) tried it again and found no world that breaks question 1. It found that a call that becomes certain late can turn a real silence into a no. That is now in the table and in the wording. @DenisSergeevitch [rebuilt the rule and the worlds](https://github.com/DenisSergeevitch/whales2human/pull/2734#pullrequestreview-6501144383) of the first version from this text: with 200 encounters question 1 said yes in 2 of 93 worlds without a reaction and in 78 of 93 with an hour of silence. Then he did the same with the changed rule: an hour of silence is found in 42 of 99 worlds with 200 encounters and in 20 of 99 with 100, and without a reaction question 1 says yes in 1 of 99.

**The programs.** Two more sessions of that model, which did not know our programs, wrote both of theirs from the last section of this plan alone.

- **From the whale minutes to the answer:** [their program](second/second.py) gives the same as ours in [52 of 52 answers](second/compare.txt) in made-up worlds, with the same encounters, chances and intervals. (The check of question 2 needs the sound and is not part of it.) It was written again after every change of the rule, from the new text.
- **From the sound to the whale minutes:** [their program](second/scan.py) agrees in twelve stretches of ten minutes from the development months: 120 of 120 minutes, 18 of them with a whale and 1,057 clicks, 120 of 120 values of the background, 102 of 102 laid whales and all alarms. Of 7,200 values of the detector two differ, by 0.01.

**The machines.** The same day (18 April 2018) on six rented machines with five kinds of processors: 21 of 86,400 values of the detector differ, by 0.01, and nothing else.

**When it runs.** The scan of 3,725 days takes about a day and a half on 20 machines and gives no answer by itself. The score comes after it, once. If somebody finds a mistake in the rule before that, it will be corrected here with the date. Until then we do not look at the lines of the scan.

**After the score** the second program makes a sample of the test again from the sound. Of the encounters that count for question 1 we take the twelve whose t, written as "YYYY-MM-DD HH:MM", has the smallest SHA-256 (all, if fewer count), and of each the ten minutes that hold minute t - 1 and those that hold minute t - 121. The minutes and alarms of all days go into the repository in the same form as those of the development months, so that anybody can run the score without any sound.

## What could fool us

| Danger | What we do |
| --- | --- |
| Killer whales call because the sperm whales have already gone or are about to go | Question 1 compares with moments after which the last hours let us expect the same. Question 2 cannot tell, and does not claim to |
| Something else drives the sperm whales away in the same hour in which the killer whales come: food, weather, a boat | **We cannot rule this out.** The hours before and after the call show whether the whole day turned quiet, and the ship alarms whether boats came |
| Loud clicks hide calls from the detector, so that we notice killer whales only when the clicking stops | Question 1 compares with moments after which the last hours let us expect the same. Even if clicks hide 60% of the calls, it errs in at most 8 of 400 made-up worlds. Question 2 has [its own check](#the-check-of-a-yes-to-question-2) |
| Boats or weather hide clicks | At most 3 dB of change, and the background is part of the forecast |
| The calls themselves or anything that comes with them hide clicks | The laid whales: what we expect is reduced by as much as they are missed. In the development months those no louder than the whales heard before were found in 31% of the minutes in the next hour and in 32% of the three hours before, at 3,387 moments far from any call |
| Any sound would do it | The same questions for dolphins, and [what a yes there does to the wording](#how-the-answer-will-be-worded) |
| False alarms, above all humpback whales | Five alarms in place of three, none in the middle of humpback song, and the [pictures](#do-the-encounters-look-like-killer-whales). False encounters hide a reaction and push the answer towards no |
| The call becomes certain so late that the silence is over, or the killer whales came in the middle of humpback song | Question 2 begins an hour earlier. Encounters with alarms in humpback song in the twelve hours before are counted, and both questions are answered without them too. In the seven encounters of the development months it took at most a minute twice, and 3, 4, 41, 42 and 81 minutes from the first alarm. What a no means then is [fixed](#how-the-answer-will-be-worded) |
| Dolphins or other whales click like a sperm whale and flee | A steady train of clicks of a sperm whale's pace would count. A fast one, as of dolphins, passes in 2 of 30 minutes. We cannot rule it out |
| Encounters follow each other closely, or whole seasons differ | The moved encounters keep their order and distance |

## The check of a yes to question 2

If clicks hide the calls, we notice the killer whales only after the sperm whales have stopped, and question 2 says yes although nobody reacted.

**How much do clicks hide?** We took 60 calls that the authors had confirmed by ear and that our rule finds in minutes without a sperm whale. We laid them over 480 windows from whale minutes and 480 from other minutes, all from April 2018 and more than twelve hours away from any certain call ([trial](hidden-trial.txt)):

| The call is fainter by | Found over clicks | Found elsewhere |
| ---: | ---: | ---: |
| 0 dB | 78% | 79% |
| 3 dB | 69% | 71% |
| 6 dB | 59% | 66% |
| 9 dB | 50% | 56% |
| 12 dB | 43% | 50% |
| 15 dB | 33% | 39% |

So clicks hide hardly any of the loud calls and 10 to 15% of the fainter ones. An encounter needs five alarms within an hour. If clicks hid many of them, few encounters would be left that begin over clicks.

**The check** does the same with each encounter's own calls. We take only calls that were found in minutes without a sperm whale. A call that was found under clicks says nothing about those that clicks have hidden. They are laid over the hours before the encounter, once over windows of 5 s from whale minutes and once over windows from other minutes, as loud as they were and 6 dB fainter, as if the killer whales were twice as far away. We count how many are still found. From that follows the chance that the encounter would have been noticed, over clicks and elsewhere. **A yes to question 2 is reported as a yes only if this chance, over all encounters together, is at least 0.8 times as high over clicks as elsewhere, at both levels.** If fewer than half of the encounters can be checked, the answer is undecided.

Why 0.8? The worst case are encounters with exactly five alarms, 12 minutes apart. In made-up worlds of this kind, in which nobody reacts, question 2 without this check says yes in 7 of 400 if this chance is 0.80 times as high over clicks, in 15 at 0.61, in 38 at 0.36, in 78 at 0.19 and in 158 at 0.04. (Clicks then hide 5, 10, 20, 30 and 50% of the calls. There are 300 encounters, and the chance is the mean over the worlds that say yes.) With the real patterns of alarms it says yes in at most 14 of 400 without the check, even if clicks hide 60% of them. Without anything hidden it is 9. All these runs are in [worlds.txt](worlds.txt), and [worlds.py](worlds.py) prints both numbers, with and without the check.

In both encounters of the development months that can be checked, all would have been noticed over clicks and elsewhere, also 6 dB fainter. The steps are at the end.

**What this cannot see:** encounters in which the killer whales call much more faintly while sperm whales click than afterwards. Clicks may hide them, and the check would not notice. This error goes one way: it can let a wrong yes to question 2 pass. It cannot make a yes to question 1.

## Do the encounters look like killer whales?

Not part of the verdict, but it says what a no is worth. After the score, [look.py](look.py) draws every encounter that counts for one of the questions: three times 10 s of sound around the last three alarms before minute t. (The alarm that makes the call certain lies in the minute before t.) The rows are mixed in an order of chance with controls:

- calls that the authors confirmed by ear, and windows in which they heard none although the detector had proposed them (April 2018),
- windows that the detector takes for killer whales, but nearly as much for humpback song (development months),
- the windows of the encounters some hours earlier.

Two readers, AI models of two makers, get the pictures and [these instructions](look.txt), nothing else. No person takes part. We report how many rows of each kind they take for killer whales, and question 1 with only those encounters that both do.

**Rehearsed on the development months**, with fresh readers for each round:

| Rows | Both readers saw killer whales |
| --- | ---: |
| Confirmed by ear | 20 of 20 |
| Heard by ear, no killer whale | 0 of 13 |
| Some hours before an encounter | 0 of 7 |
| Nearly as much humpback song | 4 of 20, three of them inside encounters confirmed by ear |
| **Encounters by the rule above** | **5 of 7** |
| Encounters by the first version of the rule | 4 of 12 |

Of the two that not both saw, one was confirmed by ear by the authors. The other, on 29 April 2018, was not.

## Limits

- **A no would not say that no whale reacts.** We hear whether any sperm whale clicks. If a whale near the killer whales falls silent and one far away clicks on, the minute still counts. Silences of a few minutes are missed too.
- **A no to question 1 would not say that killer whales do not matter.** If the sperm whales had already fallen silent before the call was certain, their last hours are changed, and so is what we expect. That is why there is a second question.
- **Silent or gone?** One hydrophone cannot tell a whale that stops clicking from one that leaves.
- **Killer whales are often silent when they hunt.** We only see the encounters in which they call, and the sperm whales may know of them earlier.
- **What kind of killer whale?** The detector cannot tell. Its makers have validated it only on those that eat mammals.
- **Silent, or talking?** A whale minute needs 25 clicks at a steady pace. Sperm whales that stop hunting and make codas count as silent.
- **Mostly spring and summer.** In the season of humpback song few encounters count.
- **Who hears whom?** We do not know the distances. The two species may be heard here from different distances.
- **We have not seen the animals,** and no person has listened to the alarms of the test.
- **One place.**

## Every step

Exact enough to get the same numbers without our program. "Rounded" means to the nearest whole number, a half to the even one. A stretch from a to b holds the minutes a, a+1, ... b-1.

**Sound.** `s3://pacific-sound-16khz/YYYY/MM/MARS-YYYYMMDDT000000Z-16kHz.wav`: 332 bytes of header, then 16,000 samples a second, signed, 24 bits, little-endian, one channel, 86,400 s from midnight UTC. Samples are divided by 2^23. A day is read in stretches of ten minutes from midnight. Nothing is taken out, also not the constant offset.

**Killer whales, dolphins, ships.** Each stretch is cut into 120 windows of 5 s.

1. A window is resampled to 32 kHz (scipy `resample_poly(x, 2, 1)`). The result y becomes 0.25 y / max |y|.
2. Google's Perch V2 in the [port to PyTorch](https://github.com/duane-edgington/perch2-pytorch-port) by Duane Edgington (commit 761abac5d) gives 1,536 numbers. Weights from `justinchuby/Perch-onnx` by its `extract_weights.py`. The front end of the port stays as it is and works in 64 bits. The network and step 3 run in 32 bits, not in 16: some machines take 16 unless told not to, and then the results of step 3 differ by up to 0.4, and an alarm can come or go.
3. [orca_v10](https://github.com/mbari-org/perch-hoplite-orcas-MBNMS) (commit 7b4359070) multiplies them with its weights and adds its bias. Its file `orca_v10.pt` is JSON: `beta` is 1,536 rows of 5 numbers and `beta_bias` 5 numbers, both 32 bits, little-endian, in base64. The results are kept to 0.01. An **alarm** is a window with more than 2.31 for `orca_call`, 1.93 for `dolphin_call` or 1.81 for `ship_noise`. These limits are the authors'. For a killer whale `orca_call` must also be at least 2.00 above `humpback_song`. Windows are numbered from the first midnight of the scan, 12 a minute.

**Sperm whales.** The same ten minutes.

1. **Level.** The whole stretch is transformed at once, not minute by minute. Its mean is taken out, and it is filled up with zeros to the next length N' whose only prime factors are 2, 3 and 5 (9,600,000 samples need none). From its spectrum we take the lines from int(2500 N' / 16000) up to, not including, int(7500 N' / 16000), times a Tukey window with 0.1, at the start of a row of M values, the rest zero. M is the smallest power of two that is at least twice the number of lines and gives a value at least every 0.25 ms (8,388,608). The size of the back transform times 2 M / N' is a row of values 0.0715 ms apart. The root mean square of every w = 3 of them in turn is the level, a value each 0.2146 ms at the middle of its three. (w is the number of values in 0.25 ms, rounded, at least 1.) An incomplete last group is dropped.
2. **Minutes.** Minute i of the stretch holds the levels from i x 60 s on and before (i + 1) x 60 s. From here each minute stands on its own.
3. **Background.** 20 log10 of the median of these levels, in whole tenths of a dB.
4. **Peaks and chain** as in [T-2565](../air-gun-pause/plan.md#every-step) ("Clicks", "The whale", "Spelled out later" and what they link to). For the peaks the squared level is averaged over 1 ms, here 5 values, with zeros outside the minute. Peaks of 7 dB and more over the median of blocks of 2 s (round(2 / step) values, from the first level on), 30 ms apart, the 400 highest. What T-2184 does between 25 and 45 kHz is not used. Heights are those over the background, to 0.1 dB. A peak of h dB counts as 1.5 x (h - 5) dB. A chain needs 25 clicks over more than 20 s, and must be worth more than 1.5 times the best of five scrambled ones. The random numbers are `default_rng([20261223, c + i])`, with c the crc32 of "YYYY-MM-DD start" modulo 2^31, and start the first second of the stretch.
5. A minute with a chain is a **whale minute**.

**Minutes.** All minutes from the first day of the scan to the last are numbered from 0. A minute that is not in the files counts as not recorded.

**Calls.** The minute u of an alarm is the number of its window over 12, rounded down. An alarm of a killer whale counts only if the 60 minutes before minute u (u - 60, u - 59 ... u - 1) hold fewer than 72 windows with more than 0.79 for `humpback_song`. Windows that were not recorded hold none. For dolphins and ships every alarm counts. An alarm is certain if it counts and the fourth alarm before it, of those that count, is at most 720 windows older. An encounter begins with a certain alarm that comes at least 8,640 windows after the certain alarm before it, or is the first. t is the first whole minute after its window: u + 1.

**A moment.** For question 1 the moment is t and the stretch after it lasts 60 minutes, for question 2 it is t - 60 and 120 minutes. The same holds the other way round for any minute that is taken as a moment: its t is the minute itself for question 1, and the minute + 60 for question 2. A moment can count if

- all minutes from 720 minutes before it to the end of the stretch were recorded,
- the 180 minutes before it hold a whale minute,
- the mean background of the stretch differs from that of the 180 minutes before it by at most 3 dB, and
- the 60 minutes before minute t - 1 (t - 61, t - 60 ... t - 2) hold fewer than 72 windows with more than 0.79 for `humpback_song`. Encounters always meet this, because the alarm that makes them certain lies in minute t - 1.

Its **class** is the number of minutes between the last whale minute and the moment (0 if the last whale minute is the one just before): 0, 1, 2, 3, 4, 5, 6-7, 8-10, 11-14, 15-19, 20-29, 30-44, 45-59, 60-89, 90-119, 120-179.

**Yardsticks.** The minutes 0, 5, 10 and so on that can count as moments and, themselves times 12, are more than 8,640 windows away from every certain alarm of a killer whale. A class with fewer than 200 of them is not used, and moments of this class do not count.

**Forecast.** For each class, by least squares over its yardsticks: the number of whale minutes in the stretch from a constant, the numbers of whale minutes in the last 5, 10, 30, 60, 90, 120, 150 and 180 minutes before the moment, the mean background of the 180 minutes before it and that of the stretch, in dB. (In some classes some of these numbers are always 0. Then many solutions fit equally well, and we take the one of numpy `lstsq`.) It is rounded to hundredths of a minute. For an encounter we take from its class all yardsticks whose forecast differs from its own by at most e, with the smallest e, in hundredths, that gives at least 200 of them.

**Expected and chance.** These yardsticks say how often 0, 1, 2 ... whale minutes follow. Expected is their mean. If laid whales are found less often in the stretch than before it, h is the one share over the other (see "The laid whale"), otherwise it is 1, also if the share before is 0. Every whale minute at the yardsticks is then kept only with the chance h, which gives each encounter a new, reduced distribution (binomial). Taking one yardstick for each encounter from the reduced distributions, all independent, gives the distribution of the sum (by convolution). The chance is the part of it at the sum of the real whale minutes or below.

**Moves.** All encounters, also those that do not count themselves, are moved by d = 4, 5, ... D - 4 days. D is the number of days from the first to the last of the scan, both included, also those without a recording. What is moved is the minute t, and who passes the end goes on at the beginning. A moved encounter counts only if t times 12 is more than 17,280 windows away from every certain alarm of a killer whale. Everything else stays the same, also the yardsticks. For each move z is the sum of the whale minutes less the sum of what was expected, over the square root of the sum of the variances of their yardsticks (divided by their number, not by one less). For the real encounters z is the same with the reduced distributions, and the sum of the variances is taken as at least 10^-12. A move without an encounter that counts, or with a variance of 0, is not used. The share is the number of moves with a z not above the real one (within 1e-9), plus one, over the number of moves plus one.

**Interval.** All of this without the reduction. The ratio is the sum of the whale minutes over the sum of what was expected. Its error is the square root of the sum of the variances over the sum of what was expected, times the root mean square of the z of all moves if there are any and it is above 1. The interval goes 1.96 errors to either side.

**Answer.** In this order: too few (fewer than 12 encounters count, or without the reduction nothing is expected or the variance is 0), yes (chance and share are both at most 0.0125), no (the lower end of the interval is above 0.7), undecided. A yes and a no both become undecided if laid whales are not found equally often in the stretch and before it (see "The laid whale"), and a yes to question 2 also if its check fails.

**The laid whale.** [library.json](library.json) holds 173 minutes with a whale from April 2018: the times of its clicks and their heights in dB of full scale. In minute i of a stretch we take the one with the number `default_rng([c, i]).integers(173)`. For each click we add 10^(height / 10) to the squared level over 5 values, the first one round((time - time of the first value) / step - 2.5) values from the beginning. The times in the library count from the beginning of the minute. A click of which one of the 5 values would lie outside the minute is left out. Then peaks and chain are searched again, with the random numbers started anew from the same seed. The whale is found if there is a chain and at least half of the clicks of this chain lie within 5 ms of a laid one.

The **loudness** of a whale is the median height of its clicks, for a heard one plus the background of its minute, rounded to tenths of a dB. For each encounter that counts we take the median loudness of the whale minutes in the 180 minutes before the moment. Only laid whales that are not louder than that, and only in minutes without a chain of their own, are looked at. Over all encounters together: the share of them that is found, in the stretch and in the 180 minutes before the moment. In both, each laid whale counts with the weight of what is expected of its encounter (without the reduction), because it matters how we hear where whales are expected. The share is 0 if there are none. They are found equally often if the smaller of the two shares is at least 0.8 times the larger one, and above 0.

**The check of a yes to question 2.** The alarms of an encounter are those that count from 61 minutes before t to 60 minutes after t, n in number. For each encounter that counts for question 2 we take those of them that lie outside whale minutes, in order of time, permute them with `permutation` of `default_rng(crc32("YYYY-MM-DD HH:MM"))` of the minute t, and keep the first 24. These are its calls. The hosts are windows from t - 240 minutes to t - 60 minutes: those in whale minutes and those in other minutes, each kind permuted by the same generator, in this order, and cut to eight times the number of calls. The mean is taken out of each window with a call. Call number k modulo their number, times 1 or times 10^(-6/20), is added to host k, and the detector decides as above, without looking at the hour before. An encounter with fewer than 10 hosts of either kind cannot be checked. That gives two shares of hosts in which the call is found, for each level.

The chance that the encounter is noticed, for a share q: of all its n alarms, we keep those with `default_rng(20261224).random((2000, n)) < q`, 2,000 times, and count how often a kept alarm is certain. We compare the sums of these chances over the encounters, for each level. The check fails if at one of the two levels the sum over clicks is less than 0.8 times the sum elsewhere, if the sum elsewhere is 0, or if fewer than half of the encounters could be checked.
