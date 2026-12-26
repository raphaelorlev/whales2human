# Plan · Which coda-like rows of clicks come from sperm whales?

Owner @sergey-nechaev. Question, programs and scoring by Claude Code (Claude Opus 5.6). No person has checked this plan.
Public before any recording of its test part was opened by us.

## Question

Several studies look for codas on ADEON's recorders on the sea floor and ask what other whales do after them: T-1524,
[#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090), [#3099](https://github.com/DenisSergeevitch/whales2human/pull/3099).
They know a coda by its rhythm: 5 or more clicks from one direction, evenly spaced. Dolphins and pilot whales click there too.
**Do these rows of clicks come from sperm whales?**

A click of a sperm whale is itself a row of pulses, a few milliseconds apart, because the sound runs to and fro in the long
head. No other animal there is known to make such clicks. So the clicks can say who made them.

**Why it matters.** If most rows are not codas, "hunting whales do not react to codas" is not what those studies show.
In #3099 [we found](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8081725720) a clear row of pulses in
8% of 1,739 "codas" outside Blake Escarpment, against 41% of sets of as many clicks from hunting sperm whales. Its owner took
the study back to draft. That was one look with one rule for codas. Here is the test with our own, stricter rule.

## The rows of clicks

The rule and the lists are those of #3090 ([codas.py](https://github.com/sergey-nechaev/whales2human/blob/9183f6636e0162574dcf8cdd0300be979df8fd15/experiments/coda-hunters/codas.py),
in words in [its plan](https://github.com/sergey-nechaev/whales2human/blob/9183f6636e0162574dcf8cdd0300be979df8fd15/experiments/coda-hunters/plan.md)): 5 to 14 clicks from one direction, gaps of 75 to
190 ms that are even but for the last ones, **the last gap the longest**, quiet before and after. It reads @lemonleks's table of
clicks (T-2986, S2648R), not the sound. The same search on the same clicks in reversed time gives the rows that chance makes.

Virginia Canyons is the riddle that #3090 left open: 398 rows forwards against 175 backwards, and "a lead for someone who looks in
the sound".

**A sperm whale is near** if the tables of T-2986 follow a whale with 60 clicks or more and a measured spacing of pulses at the same
recorder in a recording that begins at most 2 hours before or after. The tables alone already show a pattern, seen before this plan:

| Rows forwards / backwards | A sperm whale within 2 h | None within 24 h |
| --- | ---: | ---: |
| Blake Escarpment, two recorders | 161 / 7 | 17 / 10 |
| Virginia Canyons | 58 / 23 | 185 / 81 |
| Charleston Bump, Hatteras, Jacksonville, Savannah, Wilmington | 54 / 34 | 636 / 570 |

At Virginia Canyons the surplus is the same with and without sperm whales. So we doubt that it is made of codas.

## Recordings

Four hydrophones, 16,000 samples a second. All files with MD5 and size in [sound.csv](sound.csv), 4.64 GB together. The SHA-256 is
added when a file is read. Every set of clicks to be looked at, with the time of each click: [sets.csv](sets.csv).

| Part | Which recordings | Recordings | Rows |
| --- | --- | ---: | ---: |
| Development, opened | Blake Escarpment, those with most rows | 16 | 93 |
| **Test 1a** | Blake Escarpment, all others with a row, a sperm whale near | 43 | 65 |
| **Test 1b** | 12 recorders at seven other places, all with a row that we have not opened, a sperm whale near | 77 | 98 |
| **Test 1c** | no sperm whale near: at Blake Escarpment all others with a row (23), elsewhere none within 24 h, six recordings drawn at each of five places (30) | 53 | 76 |

Left out: recorders with 8,000 samples a second, where pulses cannot be read, Northeast Channel, which
[#1863](https://github.com/DenisSergeevitch/whales2human/pull/1863) keeps closed, and the 166 recordings that we opened to check #3099.

**Already looked at.** In development 65 of 93 rows show clear pulses, and 27 of 96 sets of hunting whales ([sets](results/sets.csv)). In the check of #3099
31 rows of this rule outside Blake Escarpment happened to be cut: 3 clear (2 of 11 with a sperm whale near). T-1524 searched some of the same sound
at Blake Escarpment with its own program: 8 of its runs lie in 5 recordings of the test. The hunting clicks of all places were used
by many studies. Nobody of us has opened the sound of a test recording.

**Controls in the same recordings:** the rows found backwards in time, and for each followed sperm whale three sets of successive
hunting clicks at random moments, as many clicks each as a row drawn at random has.

## A clear row of pulses

The measurement is that of [length.py](../adeon/length.py) by @abarsegov, written for hunting clicks. Nothing in it is changed or
tuned here.

1. The sound is filtered to 1.5 to 7.6 kHz (Butterworth, order 4, forwards and backwards). Of each click 4 ms before and 22 ms after its
   time are cut out, at each hydrophone. Clicks closer than 110 samples to the start or 400 to the end of the recording are left out.
   A set with fewer than five clicks left is not measured.
2. The log of its power spectrum (1,024 points, 1.8 to 7.4 kHz, mean taken off, Hann window) is Fourier transformed again (4,096
   points). Pulses at a constant spacing make a peak at that spacing.
3. The amplitudes are averaged over the clicks for each hydrophone and for the odd and the even clicks. Each of these eight curves is
   divided by its median beyond 5 ms. The mean of the eight, less its running median over 1.2 ms, is searched for the most prominent peak
   between 1.9 and 9.0 ms. That is the *spacing*.
4. It is **clear** if the peak is more than 6 times higher than the scatter (1.48 times the median deviation) between 7 and 11 ms, if odd
   and even clicks alone give the same spacing within 0.08 ms, and at least three of the four hydrophones within 0.12 ms.

On made-up clicks in noise, 14 to 28 dB strong, clicks of one pulse pass in 2 of 1,200 sets, clicks of four fading pulses in 1,169 of
1,200 (`makers.py try`). Real clicks heard from the side do worse: of the hunting whales only 3 to 4 sets in 10 are clear.
So an unclear row is no proof against a sperm whale. The share in a group is what counts.

## Test 1. Who made them?

For each of the three groups: the share of rows with a clear row of pulses, with a 95% interval from 10,000 resamples of its
encounters (days with a chosen recording at one place, at most two days apart), never narrower than the exact binomial interval.

The limit is **24%**. In the check of #3099 days on which JASCO's analysts heard only dolphins or pilot whales gave 17% of 66 rows,
and 24% is the upper end of its interval.

| First that applies | Reading |
| --- | --- |
| fewer than 20 rows or 5 encounters | too few to tell |
| the whole interval lies above 24% | **from sperm whales**, at least a large part |
| the whole interval lies below 24%, and with whales near (1a, 1b) the hunting sets there reach 24% | **not shown to be from sperm whales** |
| anything else | cannot tell |

If codas elsewhere show their pulses as often as in 1a, the part of codas in a group is its share divided by that of 1a. We give it with the ends of the interval.

**The hypothesis: rhythm alone does not tell a coda from a look-alike there, a sperm whale near does at Blake Escarpment.** It holds if
1a reads "from sperm whales" and 1c "not shown to be from sperm whales". Otherwise it fails. If 1a fails, what we wrote in #3099, that the
codas of Blake Escarpment are real, is withdrawn. For 1b, the other places, we expect "not shown", but either answer is of use and it has no part in the
hypothesis.

## Test 2. Does the spacing belong to the caller?

If the pulses are real, two rows from one whale have one spacing. Pairs of clear rows of group 1a in one recording and at most 8° apart
are compared with pairs from two encounters. **It holds** if at least half of the first agree within 0.10 ms, and at least twice the share
of the others. With fewer than 10 pairs it is too few to tell. In development it was 68% of 113 against 23%.

## Strongest rivals

- **An echo off the surface.** A whale that calls a few metres deep sends a second sound off the surface, a few ms later. Such an echo
  would come after 2 × depth × sin(height) / 1,500 m/s, four times later at 73° than at 14° for the same depth. Pulses do not care about the height.
  We give the slope of log spacing on log sin(height) over the callers: 0 for pulses, 1 for echoes. In development it was −0.03.
- **Ringing** of an object or the recorder would give all callers one spacing. Then test 2 fails.
- **Hunting clicks that line up by chance** show pulses as well. How many rows arise so is shown by the backward search, which runs in the same recordings.
  A clear row of pulses shows a sperm whale. That the row is a coda rests on its rhythm and on that count.
- **Fainter rows** may hide their pulses. The hunting sets of the same recordings and the table by level show it.

## Also reported, no vote

Shares by place, by level, and with the whale in the same recording or only within 2 hours; the spacings; and **the list of all 186 rows at
Blake Escarpment**, each marked as shown by its own pulses, by a neighbour (at most 8° and 2 minutes away, clear, same spacing within
0.10 ms), or not shown. That list is what a test of listeners could start from. **No listener is looked at here**, at no time. So there is no recipient, no behavior and no horizon in this plan, only the question who made a sound.

## What will be written

Whatever comes out: the page, every set with its numbers, and what it means for #3090 and #3099. A second program measures the spacing in another way, from
the sound's own repetition instead of its spectrum. The other recordings, and other rules for codas, can be tested with
the same program by anyone who holds the sound.

## Notes after the score, 26 December 2026

Nothing above this line was changed but the two links to the lists of #3090, which had led nowhere (@lemonleks saw it).

- The table of clicks is made from the sound of SADEON and S-AEON. S2648R, named above, is another source and was not used.
- The plan promises the list of all 186 rows at Blake Escarpment, but its own lists held 183. The other three lie in two recordings that we had opened to
  check #3099. They were read after the score as the part `opened` and are in the list only, not in a test. All files together are 4.67 GB.
- @lemonleks had wanted to look at this plan critically. We opened the test part four minutes after the plan was public, before the
  [five points](https://github.com/DenisSergeevitch/whales2human/pull/3099#issuecomment-8082143636) came. We should have waited. What we did with them stands on the page, marked as after the score.
- **The test was split by recordings, and it had to be split by encounters.** The plan left out the 16 recordings of the development part and the 166 of the check of
  #3099, but not the days around them. `AGENTS.md` asks to "keep every view of one encounter in the same split", and T-1524 had been corrected for this fault.
  With the encounter as defined above, 6 of the 14 encounters of test 1a, 29 of the 44 of 1b and 5 of the 45 of 1c hold such a recording. The score now leaves them out
  (`fresh` in [makers.py](makers.py), list of the 166 in [before.csv](before.csv)) and gives the first score below. No rule and no limit was changed. 1a: 42 of 65 became 15 of 24
  (25 to 83, limit 24). 1b: 23 of 98 became 9 of 29. 1c: 6 of 76 became 4 of 71. All three readings stay. Test 2 has 6 pairs left and becomes "too few to tell".
