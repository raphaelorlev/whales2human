# Plan: does the echo off the ground tell who made the call?

25 December 2026, 23:56 UTC · @Tenischev with Claude Code (Claude Opus 5.6) · written before the seven recorders of the test were read for this question

## The question

Most recordings of sperm whales come from one microphone near the sea floor. It has no direction, so nobody knows which whale made which call. **We ask whether the ground can tell.**

A click reaches such a microphone twice: straight, and a moment later by way of the ground. When the second sound comes and what it looks like depends on where the caller is. So two calls from one spot should bring the same echo, like a fingerprint of the place. If a call comes seconds after another one and has the same fingerprint, it should be the same whale.

@Tenischev set the goal and gave the reason: whoever accounts for the echoes should know better who made the call. In [T-3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) we asked this behind a ship, where echoes hardly disturb a line of microphones. Here is the place where they should matter.

**The judge is the whale itself.** A click is a row of pulses, because the sound runs to and fro in the head. The time between them differs from whale to whale ([T-2686](../../discoveries/who-clicks.md)). We read these pulses from the first 6.4 thousandths of a second (ms) and cut off everything after that. The fingerprint begins at 7.2 ms. So the judge cannot hear the witness.

**Before us.** @vezmenov asked near the Bahamas whether reflected paths tell two callers apart ([T02](../../theories/current/bahamas-echo.md)). There one late pulse fitted two whales at once, and no caller could be named. @rskvazh showed for hunting clicks that one microphone can tell whales apart by loudness and tone for some seconds, and much worse after 20 to 60 s ([T-2110](../../theories/current/s09-wideband-hear.md)). We found nobody who used the ground's echo of calls to name the caller.

## The sound, and who has seen it

NOAA, Pacific Islands Passive Acoustic Network at 200 kHz ([doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95), the recorders of [SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)), at Pearl and Hermes Reef. The calls are the list of [T-3086](https://github.com/DenisSergeevitch/whales2human/pull/3086), unchanged ([calls.csv](calls.csv)).

| | Recorders | Calls |
| --- | --- | ---: |
| **Known.** All rules and numbers below were chosen on them | phr_a_04 (2011), phr_b_13 (2019 to 2020) | 1,707 |
| **The test** | phr_a_01, phr_a_02, phr_b_08, phr_b_09, phr_b_12, phr_b_15, phr_b_16 (2010 to 2024) | 814 |
| A look at other places, without a vote | Kona, Kauai, Saipan, Cross Seamount, 12 recorders | 224 |

The list of T-3086 also has calls off American Samoa. We leave them unread for a later test.

[recordings.csv](recordings.csv) lists the 302 recordings behind the calls with size, MD5 as the archive gives it and SHA-256 of our own download, 90 GB in all.

**The recordings of the test are not new to us, the question is.** In #3086 we read the first 7 ms of these calls. In [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994) we measured their echo off the sea surface, and #3086 compared some next calls by it. In [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) we measured how much the ground sends back of hunting clicks at four of the seven, and in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) 14 pairs at two of them where the finder had listed one call twice. Nobody has compared what the ground makes of one call with what it makes of another. From the list alone we know that five calls at phr_b_15 and two at phr_b_16 begin while another is still going on.

## What is measured

[read.py](read.py) does it. The list gives the time of every click. The sound is thinned to 50,000 samples a second, up to 20.5 kHz. The main pulse is the loudest place within 1 ms of the listed time, 3 to 22 kHz. We keep 3 ms before it to 62 ms after it, but nothing later than 1 ms before the next click of the call. A call needs three clicks.

1. **The fingerprint, 7.2 to 40 ms.** What follows a click is the click once more, passed through the answer of the ground. We solve for that answer. *First* is the piece from .8 ms before the main pulse to 6.6 ms after it, *later* all that follows. For each frequency from 3.5 to 18 kHz, over the clicks of a call: sum(later × first*) / (sum(|first|²) + .3 of its smooth course + .03 of its top). The pulses of the whale are in both parts and drop out. **Likeness** of two fingerprints: their correlation, with its sign, at the best shift up to .06 ms.
   - **Alike:** .25 or more. **Not alike:** less than .15.
   - **Steady:** the fingerprint of the odd clicks and that of the even clicks of one call reach .3, shift up to .02 ms.
2. **The spacing of the whale's own pulses, 1.9 to 5 ms.** Each click, cut off at 6.4 ms, is compared with its own main pulse, the spectrum flattened between 3 and 20 kHz. We take the mean over the clicks. The spacing is the time with the highest hump. **Clear:** the hump is 3.5 times the usual scatter or more, and odd and even clicks agree within .06 ms. **One spacing:** two calls at most .1 ms apart. **Two spacings:** .15 ms apart or more. Pairs in between are not used.
3. **The row of pulses, 1.6 to 5 ms.** The same curve as a whole. The likeness of two rows is their correlation at the best shift up to .04 ms.

A call that starts less than .1 s after another one is its echo in the list and is left out. A pair is any two calls of one recorder where the second begins after the first has ended.

**Does the fingerprint carry the voice after all?** [plant.py](plant.py) sends the click of one real call through the ground of another. One place and two voices: alike in 99 and 94 of 100. One voice and two places: alike in 0 and 0 of 100 ([plant.txt](plant.txt)).

## Four rivals

| What else could make the numbers look good | What we do about it |
| --- | --- |
| **Time.** Calls seconds apart are often made by one whale, and the shorter the time, the less it has moved. An echo that only says "a short while ago" would look like a fingerprint | Rules 2 and 3 compare only pairs of equal age: .5 to 5, 5 to 10 and 10 to 20 s from start to start |
| **Faint calls.** A faint call has a poor fingerprint, and its spacing is easily misread. The two go together without any whale | *Evened out:* we divide each likeness by how steady the two calls are in themselves, √(first × second), at least .1, and ask again |
| **A judge that hears the place.** A hump can be an echo off the sea surface above a shallow whale or off the ground under a far one. At phr_b_13 the spacing of one group rose slowly from 3.0 to 4.1 ms in 50 minutes. No head grows that fast. Such a hump still belongs to that caller at that moment, but it is not its body | Pulses of a head repeat, echoes do not. So we ask again with spacings alone that show a second hump at twice the time (2 times the scatter or more, up to 10 ms, so for this we do look later) |
| **Loudness.** Two calls of one whale may just be equally loud | An ear that knows only the loudness goes through the same count |

## The rules

The seven recorders of the test are read once and counted together. *Told apart* means: how often a pair of the first kind has a higher value than a pair of the second kind. .50 is chance. The three ages are averaged with the weight n·m/(n+m). Every number has two 95% ranges, 2,000 draws each: whole encounters drawn by lot (a pause of 20 minutes ends one), and stretches of five minutes.

1. **There is a fingerprint.** 50 or more of 100 calls are steady, and at most 2 of 100 are alike with a call drawn by lot from another hour of the same recorder.
2. **It tells who, judged by the spacing.** Pairs up to 20 s apart, both spacings clear. Is a pair with one spacing more alike in its fingerprint than a pair with two, at equal age? **Held** if all of this is true: .65 or more, both ranges above .50. Evened out .60 or more. With a second hump .60 or more. *Undecided* with fewer than 40 pairs with one spacing, 10 with two or 6 encounters, or with fewer than 15 and 5 pairs with a second hump.
3. **It tells who, judged by the row.** Pairs of steady calls up to 20 s apart. Are the rows of a pair whose fingerprints are alike more alike than the rows of a pair whose fingerprints are not, at equal age? **Held** at .65 or more with both ranges above .50, and evened out .60 or more. *Undecided* with fewer than 40 pairs of either kind or 6 encounters.
4. **A quick next call comes from the same whale here.** Off Dominica it mostly comes from another one: after a silence of .6 to 2.5 s the same whale calls next in 31 of 100 cases (27 to 37), by labels that people gave ([T-1268](../../theories/current/shared-pause.md), counted so in #3086). For the Pacific recorders #3086 found 65 of 100 by the row of pulses. That was undecided, because that way of telling callers apart had not passed its check. Here the ground gets a vote. Take every call and the next one in the list, .6 to 2.5 s of silence between them. **Held** if both are true:
   - from the same place, that is alike, among pairs of steady calls: both lower ends above 50 of 100,
   - with one spacing, among pairs of clear spacings: both lower ends above 37 of 100.

   *Undecided* with fewer than 30 pairs of the first kind or 8 of the second. The calls of the test are among those of #3086, so for the second half we half know the answer. The first half is new.

**Rules 2 and 3 carry the question.** Rule 4 says something about whales only if they hold.

## What we saw on the known recorders

All numbers: [known.txt](known.txt).

- Rule 1: 84 of 100 calls are steady, .4 of 100 are alike by chance.
- Rule 2: .78 (.71 to .89; .70 to .87) from 190 pairs with one spacing and 68 with two, in 28 encounters. Evened out .78, with a second hump .73 from 100 and 27 pairs. An ear that knows only the loudness reaches .54, one that knows only how steady the calls are .59, one that knows only the time .52.
- Rule 3: .72 (.66 to .75; .66 to .77), evened out .67.
- Rule 4: from the same place 69 (62 to 83; 60 to 78) of 100, with one spacing 86 (71 to 93; 76 to 94) of 100.
- **What the fingerprint can say.** Pairs that are alike have one spacing in 123 of 139 cases, pairs that are not alike in 37 of 81. By chance it is 16 of 100. **So it can say "the same whale". It cannot say "another whale":** the caller moves on, and over rough ground its fingerprint changes within some ten seconds.
- **The reader of the spacing was chosen here, too.** Twelve settings give .68 to .81 under rule 2 ([settings.txt](settings.txt)). So on new sound we expect a little less than what we saw.
- **Two other readers.** The first works by other means throughout ([second.py](second.py)): whitening by prediction, sliding in time, the middle value of the clicks instead of the mean. It finds fewer calls steady (53 of 100) and says the same: .75 under rule 2, .74 under rule 3, 64 and 89 of 100 under rule 4 ([known-second.txt](known-second.txt)). The other one takes the spacing from the cepstrum, the common way in the literature. With five to nine clicks a call it is noisy, and rule 2 drops to .60 (.50 to .72; .51 to .70): **not held** ([known-cepstrum.txt](known-cepstrum.txt)). Both read the test as well, without a vote.

**What the test can see** ([power.txt](power.txt), [power.py](power.py)). 200 times we drew encounters of the known recorders by lot until they held 814 calls.

| | Rule 1 | Rule 2 | Rule 3 | Rule 4 |
| --- | ---: | ---: | ---: | ---: |
| As on the known recorders | 100 | 84 (12) | 96 | 83 |
| Every second fingerprint without meaning | 0 | 4 (2) | 53 (28) | 8 (78) |
| Fingerprints that know nothing of the caller | 100 | 4 (3) | 0 | 60 |

*Numbers: in how many of 100 tries the rule holds, in brackets undecided. Second row: in every second call the fingerprint means nothing. Third row: the fingerprints are dealt out anew among pairs of one encounter and one age, so that they know nothing of the caller. Rule 1 cannot notice that, and rule 4 only partly.*

## What goes on the page, whatever comes out

- Every pair behind rule 2 as a dot and as a line of a table, and for each pair that speaks against us a reason or an open "we do not know".
- The numbers without the encounter that weighs most, without each encounter in turn, for each recorder, for each age, and with the lines drawn elsewhere ([around.py](around.py)). How many recorders, encounters and days they come from.
- What the ears reach that know only time, steadiness or loudness.
- Calls that begin while another is still going on: two whales for sure. Are their fingerprints unlike, as they should be?
- The same rules counted by a second program written from the words of this plan ([recount.py](recount.py)), and read by the two other readers.
- The other places, without a vote: is there a fingerprint, too?
- What fails, and any fault that we find after the count, with both numbers.

## What it cannot show

- **Two whales side by side** in one spot have one fingerprint. Only their own pulses tell them apart.
- **Names for days.** The fingerprint belongs to a place, and the whale swims on.
- **Answers that we do not hear.** If the call of a second whale is too faint for our list, the next call in the list is again one of the first. So rule 4 is about the calls that one microphone hears.
- **Meaning.** Who called is not yet to whom, or why.
- **Other places.** Years of recordings, but two spots at one reef. In the Gulf of Mexico the ground is soft, and the echo often comes so early that it falls among the whale's own pulses.

## Run it

Python 3.12, NumPy, SciPy, Numba, soundfile. The sound comes in pieces out of NOAA's public bucket ([sound.py](sound.py), from T-2994). KEEP is a folder outside the repository.

```sh
python3 read.py cut KEEP phr_a_01 phr_a_02 phr_b_08 phr_b_09 phr_b_12 phr_b_15 phr_b_16
python3 read.py tables KEEP test-read.csv test-pairs.csv phr_a_01 phr_a_02 phr_b_08 phr_b_09 phr_b_12 phr_b_15 phr_b_16
python3 judge.py test-read.csv test-pairs.csv every-pair.csv > test.txt
```

## Notes after the count

**26 December 2026, 00:20 UTC. Nothing above this line was changed.** [The version that was public before the count](https://github.com/Tenischev/whales2human/blob/9dbfe8d29/experiments/echo-tells-who/plan.md).

- **When what happened.** The plan was seen online at 23:57:52 UTC on 25 December. The sound of the test was read from 23:57:53 to 23:59:10 and counted from 23:59:12 to 23:59:44 ([test.txt](test.txt)). Rules 1, 3 and 4 held, rule 2 did not.
- **A fault of this plan, found after the count.** The pulses of a head come again at twice and three times the spacing. If twice the spacing is later than 6.6 ms, the third pulse stands in the fingerprint and brings some of the voice with it. So "the judge cannot hear the witness" is true, but the witness could hear a little of what the judge hears. [plant.py](plant.py) could not notice, because the calls that it makes up end their voice at 6.6 ms. [after.py](after.py) counts the same rules with a fingerprint from 10.4 ms on: rule 2 fails as before (.48), rule 3 holds (.66), the first half of rule 4 no longer does (69 of 100, 48 to 88).
- **A fault of the list.** The calls come from our older finder, which added up energy in too few digits after a loud moment. @GusevV1987 found that in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069). #3086 read the sound again with the fault mended, and 29 of the calls were not found again ([fell-out.csv](fell-out.csv)), 2 of them in this test. Without them no verdict changes. The reader of this plan does not use that sum. The four calls that the mended finder adds at the recorders of the test were not read here.
- **Written after the count, without a vote.** after.py also asks why rule 2 failed. [explain.py](explain.py) gives every pair behind rule 2 a reason ([every-pair-explained.csv](every-pair-explained.csv)). [figure.py](figure.py) draws the pictures.

**26 December 2026, 09:06 UTC.** @alitsvin showed in [#3265](https://github.com/DenisSergeevitch/whales2human/pull/3265) that this plan lets a pair of one day stand against a pair of another. Within one recorder and one day, with every day counting the same, rule 3 is .64 and not .71, and rule 2 .43. [days.py](days.py) counts it again, written from the words there, and finds the same ([test-days.txt](test-days.txt), [known-days.txt](known-days.txt)). No verdict of this plan changes. The page and the details say it.

**26 December 2026, 09:33 UTC.** The ears that know less than the echo (loudness, age, steadiness) had been counted with the days mixed, as the plan does it. [days.py](days.py) now asks them within one day as well, so that echo and rival stand on the same pairs. The picture stays: in the test loudness .71 (.40 to .93) and the echo .43, on the known sound .58 and .83. No verdict changes.
