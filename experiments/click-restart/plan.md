# Can a gap in pooled clicks substitute for a marked coda start?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory measurement audit, before scoring

Closest is [#1807](../../theories/failed/recent-starts.md) on exactly the same 14 Dominica dates listed below, where a recent other-role start gained 0.053138 nats per wearer return, and if that score mostly needs a **resumption of marked clicks**, a one-bit rule blind to which recent clicks begin codas should retain at least 90% of the gain. A materially greater score for marked starts would favor keeping the boundaries. We can measure the cost of discarding these labels in this feature on these files. No new encounters, detection claim, reaction test or progress check. See the [joining guide](../../theories/current/joining-summary.md#next-test) and [stop rule](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).

Read the parent scores, plans and code, guides, source ledger and log, checked open PRs including #3074 on duplicate views and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062), verified hashes and inspected the header and tag-date mapping. No comparison with this pooled rule seen. Existing drafts of this owner address different questions. No new data request.

## Replay and split

Use [the two pinned CSVs](../wearer-join.sha256). [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, original Dominica Sperm Whale Project recordings. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., dates only. As in [#1807's plan](../recent-starts/plan.md), map codaNUM2018 to Date (last S01 row wins), then assign each Tag the modal available date, first seen on ties. Stop on missing tag dates. Leave each whole date out in turn, train on the others. All tags together even if clocks differ. No S06, further reannotations or excerpts as extra observations. All dates spent, including the seven development dates through March 2015. Repeated individuals and units possible.

- 2014-04-16, 04-24, 04-29
- 2015-03-02, 03-19, 03-26, 03-31, 04-01, 04-07, 04-10
- 2016-04-12, 04-24, 05-12, 05-13

Reproduce the [#737](../wearer_join.py), [#1336](../off-beat/score.py) and [#1807](../recent-starts/audit.py) comparison. Within Tag sort TsTo then CSV line (header 1). B = Focal 1.0, A pools 0.0, others enter clusters and duplicate flags only. Recover each row's clicks from TsTo then the first min(nClicks−1,40) ICI values in order up to the first nonpositive value, excluding it. Reach is last recovered click. Complete requires all clicks and nClicks ≤40. Join starts within 30 s of running maximum reach. Flag both rows for any equal-count pair on different tags that date with at least one B and all stored gaps through that cap within 2 ms inclusive, irrespective of clocks. Incomplete A blocks [reach, reach+7 s).

From each complete B end E exclude if flagged, any flagged span (start through reach) touches [E−60,E], next B onset ≤E or E blocked. End follow-up at earliest of E+60, cluster reach, later block start or later flag start. Require positive duration. Stop at the next B start if in cluster and by this limit, strictly before any later flag. That is one event. Compare with every retained interval on the tag still at risk at that elapsed time (duration at least elapsed minus 1 ns, including itself). Use parent floating seconds for interval selection and B beat. For each member evaluate just before t = its E plus the event's elapsed time in exact decimal seconds. Reproduce 457 flagged rows, 1,002 intervals, 959 events, 100,565 members and P gain within 0.000001 of the published value or investigate before interpreting.

## What the forecast gets

Predict which interval ends in a marked B start now, conditional on one doing so. The parent baseline has five terms from prior marks on that tag.

- B due within ±0.5 s of its origin onset plus spacing from the previous B onset in the same cluster if spacing in [1.5,8] s, plus a missing-spacing bit.
- log(1+count) of B starts in [t−60,t) and separately A starts in [t−60,t−1).
- Any projected A beat within ±0.5 s. Project p and 2p after the later of successive onsets of each local Whale label within A, p their spacing in [1.5,8] s, projection length ≤12 s. Thus even the earliest contributing projection uses no onset later than t−1.

Compare three single additions. Each is log(2) times a bit in [t−1,t).

- P, any A row starts (parent).
- R, any pooled A click with **no** A click in the preceding second [click−1,click). Sort all recovered A clicks on that tag without boundaries or individual labels, coalescing ties. The first ever qualifies. One second reuses the parent's horizon as a memory length without tuning.
- C, any pooled A click, even a continuation. This checks whether the gap matters.

Also fit R+C and R+C+P to measure what the labels add given those two bits. As a control rotate P forward one position cyclically within each risk set and each (R,C) cell ordered by B origin time then line, holding all else fixed. Fit R+C+rotated P. Count mobile entries. This preserves activity and time since B, breaks only some links and is a diagnostic without a randomization p-value.

For each fit maximize summed log conditional probability of the observed interval (linear score minus log sum of exponentials over its set) minus half squared coefficient norm, no intercept. Report held-date log probability differences in nats per event, pooled and equal date, signs, ties within 1e−10 and losses. Primary test R−base ≥0.90 × (P−base) with P−base positive, both pooled and after dropping 2015-03-02 completely and refitting. A tenth costs about .0053 nat or half a percent in geometric mean probability, our practical price for simplifying one feature. If both fail with P positive, reject substitution here. A split decision or nonpositive parent is inconclusive. Report range refitting after deleting each date. This decides a finite score comparison only, with no absence or population inference.

## Try to break it

Count P/R disagreements by date at events and across members. Keep P's fitted weights fixed and replace P by R at test time. Split the change into observed linear score and competing denominator contributions. Locate examples by line. Check features after truncating at t and adding a click exactly at t. Shift A times in P/R/C by ±1 ms (edge sensitivity, not a measured clock bound), then separately remove from those bits every A row with any recovered click within 1 ms inclusive of any B click on that tag. Keep cohort and base fixed. Refit P and R for each challenge and show reversals. This last screen uses later marks and can remove real overlaps.

TsTo measures annotations at one recorder. Physical first arrivals, sample rate, offset, drift, filtering delay, attachment, missed peaks, echoes, masking, surface coverage and recipients are unresolved. No inter-tag propagation order or caller claim. A and B are retrospective labels. A gap means only no listed click. B's previous calling is controlled, motion and shared surroundings are not. Future marks determine censoring and the cohort. This comparison cannot run a live detector or establish that a whale heard or responded to anything.

Run from root with Python, NumPy and SciPy, D containing both manifest paths. Recount independently from CSV times and check model scores by a second optimizer.

    python3 -I experiments/click-restart/score.py "$D"
    python3 -I experiments/click-restart/check.py "$D"

### Inventory before scoring

Inspected the tag/date key counts (normalize slash and hyphen as day/month/year). The date groups above in order have tags sw106a/b, sw114a/b, sw119a/b, sw061b, sw078a/b/c, sw085a, sw090a/b, sw091a/b, sw097a, sw100a/b, sw103a, sw115b, sw133a/b and sw134a. No conflicting parsed dates within tag. Keep rows without a key match in their tag's group. Report annotation bounds, not inferred coverage.

### 26 December · after the primary score

R retained 102.1% pooled and 100.5% after removing March 2. Only nine actual B events differed. Before examining their click histories, add a descriptive check of why the rules agreed. On all recovered A rows, count within-row gaps above one second, A starts with a preceding pooled click in [start−1,start), first-ever clicks on a tag and their occurrence at events. For the 1,555 P-only comparisons count unique recent A lines and list the nine target lines, their recent A lines and the immediately preceding pooled click's line and delay before the earliest of those starts. Count recent A lines with previous clicks assigned to the same vs a different local role (ties choose lowest line, blank abstains). Also count events with any click but neither P nor R. No new forecast or change to the verdict.
