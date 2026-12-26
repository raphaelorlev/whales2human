# The Gulf pages read again, with the click finder mended

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3248](https://github.com/DenisSergeevitch/whales2human/pull/3248) · [Replay](#replay)

**No verdict changes. A few numbers do, all by little.** The program that finds the clicks for our three pages on the Gulf of Mexico misread the noise after very loud sounds. @GusevV1987 found the fault in the review of [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975). We mended it, read the sound behind the three pages again and counted everything anew. The largest changes: in the first round of T-2871 one of 71 fast callers goes down, where it was none, and in T-2886 25 whales leave the surface after a call, not 26. One more thing came up: the listeners of T-2886 are lines of echoes, and one whale can give two lines. [With near lines left out](#near-lines-left-out), as a conservative check, no verdict changes either. How many single whales listen stays open.

## What was wrong

The program has to know how loud the sea is, or it cannot tell a click from noise. So it adds up the energy of the sound as it goes along, and takes the old energy off again. That sum was kept with about seven digits. **Think of a till that shows only seven digits.** Once a sale of a million is on it, it no longer sees the pennies. In the same way a very loud sound left a small error in the sum, and the error stayed until the end of the piece, four minutes at most. In a quiet sea the error is as large as the noise itself. Then the noise seemed too low or too high, and faint clicks came in or dropped out.

We measured the fault in the 1,081 stretches of up to four minutes in which the first reading had found a call, 75 hours in all ([stretches.csv](stretches.csv)). In 43 of them the noise was off by more than 1 dB at some time, together for 0.7% of the 75 hours. At the worst the noise came out as nothing at all.

The sum now has sixteen digits ([mended.py](mended.py)). Nothing else changed: no rule, no limit, no choice of recordings.

## What changes

**How to read the table.** "Published" is the number on the page. "Read again" is the same count, by the same programs, from the same recordings, with the sum mended. The last column says what the rule of the plan makes of it. For the whales that hunt, T-2886 counts lines of echoes and not animals.

| Page | What was counted | Published | Read again | By the rule of the plan |
| --- | --- | ---: | ---: | --- |
| [T-2871](../../theories/failed/gulf-fast-start.md) | calls in all | 4,202 | 4,200 | |
| | first round: callers seen going down | 0 of 71 fast ones, 1 of 60 slower ones | **1 of 71** fast ones, **2 of 60** slower ones | undecided, as before |
| | second round: deep callers going down | 5 of 45 fast ones, 2 of 15 slower ones | **4 of 46** fast ones, 2 of 15 slower ones | does not carry over, as before |
| | second round, one vote per encounter by lot: fast callers that go down, at most | 52% (the bar is 67%) | 57% | the same |
| | found afterwards: callers at least 75 m deep that go up or down | 16 of 19 | 19 of 20 | no vote, a lead |
| [T-2886](../../theories/failed/after-a-call.md) | whales that hunt: lines of echoes followed up to a call | 298 at 190 calls | 301 at 192 calls | |
| | strength of these lines in the 30 s after a call, less that at quiet moments | −0.07 (−0.18 to +0.04) | −0.06 (−0.16 to +0.05) | no answer seen, as before |
| | the same: do they turn, ms/s | −0.002 (−0.021 to +0.014) | +0.001 (−0.020 to +0.019) | no answer seen |
| | the same: do they come up, ms/s | −0.011 (−0.042 to +0.020) | −0.018 (−0.049 to +0.014) | no answer seen |
| | the same: do they end their hunt, share | 0.00 (−0.09 to +0.08) | 0.00 (−0.08 to +0.09) | no answer seen |
| | strength of the echo after a call, less that in the two minutes before it | −0.25 (p = .041) | −0.20 (p = .16) | no vote |
| | whales that leave the surface in the quarter hour after a call | 26, forecast 12.6 | **25, forecast 12.5** | no vote, still a lead |
| | of them beyond the first of each encounter | 7, forecast 1.9 (p = .032, .027 and .009) | **6, forecast 1.9** (p = .05, .029 and .023) | not held, as before: the rule asked for .01 in all three |
| | of them 6 to 12 minutes after the call | 16, elsewhere 5.4 on average and 12 at most | 15, elsewhere 5.2 and 12 | no vote |
| [T-2891](../../discoveries/echo-and-waves.md) | tail of the echo and the wind, the test | +0.66 (0.46 to 0.80) | +0.65 (0.45 to 0.79) | held, as before (p = .00001) |
| | tail of the echo and the height of the waves | +0.78 (0.66 to 0.87) | +0.79 (0.67 to 0.87) | no vote |
| | the sea gets twice as steep: the tail grows | 2.05 times (1.66 to 2.57) | 2.02 times (1.64 to 2.53) | no vote |
| | noise 6 dB louder laid over quiet days: the tail of the echo becomes | 0.95 times as long (0.80 to 1.11), 17 encounters | 0.86 times (0.73 to 0.98), 18 encounters | no vote. Noise makes tails shorter, so it cannot make the finding |

*p is the chance of a result like this if nothing is there. In brackets stand 95% limits.*

Every output is here twice, as published in its own folder and read again in this one: [gulf-fast-start](gulf-fast-start), [after-a-call](after-a-call), [echo-and-waves](echo-and-waves).

**The whale that is gone** left in encounter 60, about nine minutes after the call `20190822_110138` at recorder dep03_s1. The program follows the echo of a whale for four minutes. It asks for 6 over the whole time and for 5 in the third and in the fourth minute. This one had 9.2 and 5.3 in the third minute. It now has 9.0 and 4.95. So the whale is as good as before, and the rule just misses it.

**The calls.** Of the 4,202 calls of T-2871, 16 drop out and 14 come in, most of them faint ones close to the limit of loudness. Three more are read with one click more or less ([changed.csv](changed.csv)). That makes 4,200.

**The fast caller that now goes down** has the vote of encounter 42 (call `20190214_025611` at recorder dep02_s9_2, second 3458). The program fits a line to the echoes of the caller and believes it from a strength of 6 on. This line had 5.4 and now has 6.0. The slower caller of encounter 48 went the same way, from 5.7 to 6.5. In all, 14 of 142 callers with an echo got another word in the first round and 6 of 97 in the second. In 13 of these 20 the strength crosses the limit of 6. None turned from down to up or from up to down.

**Is it the sum and nothing else?** We ran the program as published once more on these 20 callers. It gave the published lines, digit by digit.

**The votes of the first round** come from the same calls as before, but for encounter 57. There the sea had been read much too quiet. The fast call is the same with one click more at its front. The slower vote went to the next call of the same minute, because that one is now the cleaner of the two.

## Near lines left out

When we checked [#3117](https://github.com/DenisSergeevitch/whales2human/pull/3117#issuecomment-8077337670) and [#3122](https://github.com/DenisSergeevitch/whales2human/pull/3122#issuecomment-8077326693), which build on our list of listening whales, we found a weakness of our own. The list holds lines of echoes, and we had taken each line for one whale. But one whale can give two lines: its echo off the surface, and a copy of that echo off the ground up to 13 ms later.

The clicks can tell this. **Two lines of one whale stand behind the same clicks, the lines of two whales behind different ones.** Of the 146 pairs of lines at our calls, 105 are clearly two whales, 4 are clearly one, and 37 stay open ([pairs.csv](pairs.csv), [pairs.txt](pairs.txt)). *Clearly* means by two standard errors or more. Two of the four lie 12 ms apart, as a copy off the ground does. The other two lie 146 and 241 ms apart, and we cannot explain them.

**So to be near is a poor sign of being one whale.** Nine pairs lie within 14 ms of each other. By their clicks 5 of them are two whales, 2 are one, and 2 stay open.

We still counted once more with near lines left out, to see whether doubles could have hidden an answer. Of any two lines within 14 ms of each other only the clearer one stays, and of the two far pairs with the same clicks one line each. At calls that takes away 11 of 301 lines, 9 for being near and 2 for their clicks. At quiet moments it takes away 63 of 1,764, all for being near, because there we did not compare the clicks ([once.py](once.py)).

**This is a conservative check with lines removed, and no count of animals.** It leaves out too much: by our own measure 5 of the 9 near lines belong to another whale than the line that stays. And it may leave doubles in, because 35 pairs further apart stay open. **How many single whales stand behind these lines we do not know.**

With these lines out **still no answer is seen:** the echo of a line changes by −0.07 (−0.17 to +0.05), its turning by +0.001 ms/s (−0.020 to +0.019), its way up by −0.017 ms/s (−0.048 to +0.015), and hunts end as often as at quiet moments (−0.01, −0.09 to +0.07) ([once.txt](once.txt)).

The whales that leave the surface are not touched by this. There two count as two only if they leave more than 90 seconds apart, and a copy off the ground comes together with its line.

## What was not read again

- **The first search.** Every hour of every recording was first searched in four short pieces, and that search chose the stretches. It keeps the old sum. So a call may be missing from the sample because the search missed it. That changes which calls we have, not what they say.
- **What had set the rules:** the practice recorder, the 35 training encounters of T-2886, the weights and the yardsticks made from them.
- **The words of the blind looks.** They stand as published. Five calls had no word yet, so the agent looked at them now: four are calls and one is not. This time it knew which calls they were, so this look was not blind.
- **What had no vote in T-2871:** its second programs, the lines "beyond doubt" and the pauses between calls.
- **The pictures on the three pages.** They show the numbers of the first reading.

## For whoever uses these tables

Four pages by others start from our published tables: [T-2916](../../theories/failed/gulf-gap-listener.md) with its [check of the clock](../../theories/failed/gulf-gap-clock.md) (#3122), [T-2923](../../theories/failed/gulf-listener-convergence.md) and [T-3117](../../theories/failed/gulf-echo-slope-agreement.md). We did not run them again. The tables in this folder have the same names and columns, so they can be put in the place of the old ones.

New work with this finder should run it with the mended sum: `python3 mended.py YOUR_PROGRAM.py`, started from `experiments/gulf-mended/`. The old `whale.py` stays as it is, with a note at the place, because the published tables come from it.

## Replay

The counts need no sound, only the tables here, Python 3.10 or later, NumPy, SciPy and Numba. Less than a minute.

```sh
D=$(mktemp -d); cp -r experiments/gulf-fast-start experiments/after-a-call experiments/echo-and-waves experiments/gulf-mended "$D"; cd "$D"
for f in gulf-fast-start after-a-call echo-and-waves; do cp gulf-mended/$f/*.csv $f/; done                # the tables read again, over the published ones
(cd after-a-call; python3 listeners.py > listeners.txt; python3 when.py > when.txt; python3 ../gulf-fast-start/after.py count after.csv surface > surface.txt)
(cd echo-and-waves; python3 compare.py waves.csv noise.csv weather.csv > compare.txt; python3 afterwards.py > afterwards.txt; python3 courses.py > courses.txt)
(cd gulf-fast-start; python3 score.py > score.txt; python3 second.py > second.txt; python3 on_the_move.py > on_the_move.txt)
(cd gulf-mended; python3 pairs.py count > pairs.now; python3 once.py after-a-call/listeners.csv once.csv > once.now; cmp pairs.now pairs.txt; cmp once.now once.txt)
for f in gulf-fast-start/{score,second,on_the_move}.txt after-a-call/{listeners,when,surface}.txt echo-and-waves/{compare,afterwards,courses}.txt; do cmp $f gulf-mended/$f && echo "$f is the same"; done
```

**From the sound** the commands are those of the three pages in [experiments/README.md](../README.md), each `python3 X.py …` run as `python3 ../gulf-mended/mended.py X.py …`. The calls come from `python3 calls.py FOLDER`, with a copy of `gulf-fast-start` as FOLDER. All of it reads several hundred hours of sound from NOAA's public bucket, 1.2 GB an hour ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). The recordings are the same as before, pinned by SHA-256 in [recordings.csv](../gulf-fast-start/recordings.csv).
