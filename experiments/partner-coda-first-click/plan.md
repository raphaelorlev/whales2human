# Plan · Does the partner's coda switch on the listener's search clicks?

2026-12-25 · owner unassigned (the contributor's GitHub handle goes here at submission) · Claude Code (Claude Opus 5.5) chose the question, wrote this plan, the programs and the text. **Exploratory**: every date used here has been used before (see "Data already seen").

## Stage and check

**Stage 4, Listener, check "found"** (currently 0 of 4). The study passes "found" only if all six conditions in "Verdict" hold: the partner's coda adds held-out log-likelihood to a forecast of the listener's behaviour beyond the listener's own state, the partner's state and the time of day, beats a time-shift null and a future-coda placebo, and does so in at least two of three encounter groups. Anything less leaves the bar where it is. A pass would be an exploratory pattern on reused dates, not "held".

## Why this cue and this outcome

A sperm whale leaves the surface silent and switches on its search (echolocation) clicks somewhere on the way down. [T-2152](../../theories/failed/coda-then-hunt.md) found that off Dominica the **caller's own** first search click came right below its own coda in 24 of 128 descents against 7.9 expected; on Azores tags 13 against 8.5 (p .074, not held). Its page names the rival: "two whales leave together, chat and part for the hunt", so the coda marks the last moment together and switches nothing on. A one-tag drawing cannot separate this. Two tags can: if the coda is a signal to start hunting (or a cue that the company is breaking up), the **co-tagged partner's** coda should advance the **listener's** first search click, beyond what the listener's own depth, speed, elapsed time and own calling, and the partner's own depth, speed and clicking, already forecast. If the tie is only the caller's own routine, the partner's coda adds nothing once the partner's state is known.

- **Acoustic distinction:** a coda credited to the partner on the partner's own tag (S19A `Focal = 1`), versus no such coda.
- **Caller:** the other wearer of a clock-aligned two-tag pair. **Recipient:** the wearer of the other tag.
- **Behaviour:** the listener's first search click of a deep dive (S429C wearer click list, rule below).
- **Prediction time:** the start of each 5-s bin of the listener's descent; only information before the bin start is used.
- **Horizon:** the next 5 s (discrete-time hazard), cue window the 30 s before the bin.
- **Unit of comparison:** the 5-s risk bin for fitting; the listener descent and the encounter group for counting and uncertainty.
- **Expected direction:** a partner coda in the last 30 s **raises** the hazard of the listener's first click (shorter wait).

## Closest work and what differs

- [T-2152](../../theories/failed/coda-then-hunt.md) (merged): the caller's own coda and its own first click, depth grid, one tag at a time. Its [Dominica program output](../coda-then-hunt/dominica.txt) has a pooled row "coda heard, none of its own" (any non-wearer coda, single tag, depth grid): 4 starts against 2.90 expected. **I have seen that row**; it pools all heard codas over 21 tags and does not use the partner's tag, the partner's state or time. This study uses only the partner's own-tag credit, time in seconds and a rival model.
- [T-2069](../../theories/failed/start-stop.md) (merged): the partner **starting or stopping clicks** as the cue; here the cue is a coda.
- [T-1362](../../theories/current/first-click-cue.md) (merged): the partner's first click as a cue for the listener leaving the surface; here the outcome is the listener's first click after it has left.
- [T-1351](../../theories/current/hunt-together.md): companions start hunting in the same minutes; this shared timing is the rival the partner-state covariates must absorb.
- Open PRs searched (`open-prs.tsv`, terms: first click, search click, hunt start, coda-then-hunt, 2152, descent, listener, partner, companion): none tests this cue with this outcome. Closest: **#2695** (proposed test of a quiet listener's restart rate after a verified coda: restarts after pauses in deep hunting, no score) — different phase (restart after a hunting pause, not the first click of a dive); **#2437 / #2440** (a silent listener's next move and effort after a companion coda: departure and stroking, not clicking); **#1634** (slow descents with a listed coda and returns by 30 m: the caller's descent, no listener click); **#2886** (Gulf of Mexico, listeners' hunting after a whale begins to call: different site, listener already hunting). Earlier unpublished runs of this contributor on the same pairs (`unanswered-own-coda-turn`, `identity-coda-turn`) used heading change, not clicking.
- Encounters shared: all five pair dates are in the [phase availability audit](../../theories/current/dive-intention.md), T-2152's Dominica count, T-1229, T-2501 and many more. Distinguishing observation: the partner-coda term must beat the partner's own clicking and depth and the listener's own calling, and must beat a coda that comes **after** the bin.

## Data

All files are checked by SHA-256 before use. Nothing is copied into the repository.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged coda table, `retag.csv`, SHA-256 `17b37605…7460c`: `Tag`, `TsTo`, `Duration`, `Focal`, `nClicks`, `ICI1`–`ICI40`, `REC`, `TagOnTime`.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt`, SHA-256 `26606776…7eb2`: click times of each wearer (focal detections).
- [S06](../../SOURCES.md#s06-depth-and-posture) v2 prh files of the ten tags below (pins in `experiments/inputs.sha256`): `p`, `fs` only.

**Depth repair.** Read through [`tools/s06.py`](../../tools/s06.py) with its default repair (bridged depth faults of #1927, records cut where the tag came off). Only depth is used; no pitch, roll or heading, so the compass and posture repairs ([compass-repair](../../discoveries/compass-repair.md), [drifting-posture](../../discoveries/drifting-posture.md)) do not apply. Depth is taken once a second at the sample nearest each whole second. `sw15_078c` is cut at 16,346 s (record skip of 9–17 s, unrepaired). `sw15_091a`: its sensor record skips 11.23 s at 6,432 s; depth from 6,372 to 6,503 s is set missing; its S429C click times after 6,443.23 s have 11.23 s subtracted to put them on the sensor/coda clock ([next-click](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off)).

**Pairs and clocks.** First clock = second clock + offset: 119a/119b +1870.17 s, 061b/061c +3833.84 s, 078a/078c +2466.84 s, 090a/090b +1449.72 s (listed in [SOURCES.md S566C](../../SOURCES.md#s566c-regular-clicks), from #429), 091a/091b +2000.24 s (coda/sensor clock, [next-click](../../theories/failed/next-click.md)). Before writing this plan I checked them with codas logged on both tags (same click count, every ICI within 5 ms): medians 1870.161 (80 codas), 2466.838 (10), 1449.714 (215), 2000.202 (64); `offsets.py` prints this. 061c has no S19A codas, so it cannot be a caller; 061c can be a listener. The clock offsets come from codas, not from clicks or depth, so they do not involve the outcome. Sound travel between whales (a few seconds at most) is ignored; bins are 5 s.

Directions: 119a→119b, 119b→119a, 078a→078c, 078c→078a, 090a→090b, 090b→090a, 091a→091b, 091b→091a, 061b→061c (caller→listener). 061c→061b is impossible (no codas on 061c).

**Encounter groups** (connected by possible shared wearers, [T-2863 table](../../theories/current/dive-risk.md)): A = 2014-04-29 (119) and 2015-04-01 (091); B = 2015-03-19 (078) and 2015-03-31 (090); C = 2015-03-02 (061).

## Rules

1. **Deep dive of the listener.** On the listener's 1-Hz depth: an excursion is a run of seconds deeper than 10 m between two seconds at or above 10 m. It is a deep dive if its maximum is at least 200 m. The leaving time `s0` is the last second at or above 10 m before the run. Skip a dive if depth is missing anywhere in `[s0 − 60, s0 + 600]` (counted).
2. **First search click `t1`.** The first S429C click of the listener at or after `s0 − 60` and before the end of the excursion that begins a train: the next 9 clicks all follow within 20 s of it and every gap among these 10 clicks lies between 0.2 and 2.0 s. If `t1 < s0 + 5` the whale was already clicking when it left 10 m: the dive has no risk window and is excluded (counted).
3. **Copied train.** If the first 8 gaps of that train match (every gap within 3 ms) 8 consecutive gaps of the partner's S429C list whose first click lies within ±5 s of `t1` on the listener clock, the start may be the partner's clicks credited to both tags (T-2152 `twins` rule, narrowed to ±5 s). The dive abstains (counted; sensitivity s6 keeps it).
4. **Risk bins.** Bins `[s0 + 5k, s0 + 5k + 5)`, k = 0, 1, …, while the bin start `b` is before `t1` and before `s0 + 600`. Event = `t1` falls in the bin. A dive with no `t1` before `s0 + 600` is censored there. A bin is dropped (counted) if the partner's depth at `b`, `b − 10` or the partner time is outside the partner's depth record or its S429C span (first to last listed click), or listener depth at `b − 10` is missing.
5. **Cue `C30`.** 1 if a partner `Focal = 1` coda **ends** (TsTo + Duration, mapped to the listener clock) in `[b − 30, b)`, else 0.
6. **Rival covariates at `b`** (all from before `b`):
   - listener depth `z_L(b)`; listener vertical speed `(z_L(b) − z_L(b − 10)) / 10`;
   - `log(1 + b − s0)`;
   - listener own coda ending in `[b − 30, b)` (0/1); `log(1 + n)` of listener own codas ending in `[b − 300, b)`;
   - heard third-voice codas: listener `Focal = 0` codas ending in `[b − 30, b)` that do not match a partner `Focal = 1` coda (same click count, all ICIs within 5 ms, start within 3 s after clock mapping) (0/1);
   - partner depth and vertical speed (same definitions, at the mapped time);
   - `log(1 + n)` of partner S429C clicks in `[b − 30, b)`; partner clicking at all in that window (0/1);
   - `log(1 + n)` of partner `Focal = 1` codas ending in `[b − 300, b − 30)` (a chatty phase);
   - local time of day: `sin` and `cos` of `2π h / 24`, `h` = `TagOnTime` of the first tag of the pair (S19A) + time on that tag's clock / 3600.
7. **Models.** Logistic regression of the event on the rival covariates (rival) and on the rival covariates plus `C30` (full). Covariates are standardised on the training fold. Ridge penalty λ = 1 on the sum of squared coefficients (not the intercept), fitted by Newton iterations to convergence (1e-10).
8. **Score.** Leave-one-group-out: fit on two groups, score the third; sum of log-likelihood differences (full − rival) in bits over all held-out bins. Also report it per held-out group.
9. **Time-shift null.** For each partner tag draw one shift `u` uniform in ±[120, 1200] s and move all of its `Focal = 1` coda times by `u` (codas moved outside the record are lost); recompute `C30`, the partner chatty-phase covariate and the third-voice matching, refit, rescore. 999 draws, seed 20261225. p = (1 + number of draws with gain ≥ observed) / 1000.
10. **Future placebo.** Replace `C30` by `F30` = 1 if a partner `Focal = 1` coda **starts** in `[b + 5, b + 35)`; same score.

## Verdict

**"Found" passes** only if all hold:

- (a) leave-one-group-out gain > 0 bits;
- (b) time-shift null p ≤ 0.05;
- (c) the `C30` coefficient fitted on all bins is positive (hazard raised);
- (d) the real gain exceeds the placebo `F30` gain;
- (e) the gain is positive in at least 2 of the 3 held-out groups;
- (f) exposure: at least 10 listener dives contain a bin with `C30 = 1`, from at least 2 groups.

If (f) fails the result is **inconclusive** and no check passes. If (f) holds and any of (a)–(e) fails, the forecast **fails**. A failure goes to `theories/failed/`.

## Reported, not deciding

Counts at each stage (dives, exclusions, censored, bins, events, cue bins). Number of first clicks in a bin with `C30 = 1` against the held-out rival's summed probability for those bins. Sensitivities: (s1) only bins with no listener own coda in the last 60 s; (s2) only bins within 60 s of an annotated excerpt of the partner (first to last coda of each `REC`); (s3) each group left out of the pooled fit; (s4) `C30` split by whether the partner had clicked in the last 30 s; (s5) 10-s bins; (s6) copied-train dives kept. Individual dives with a cue and a first click within 30 s are listed.

## Strongest rival and what the comparison cannot exclude

The two whales leave together, call together and start hunting together (T-1351, T-2152). The partner's clicking and depth, the listener's own calling and the future-coda placebo are meant to absorb this. They cannot exclude a shared trigger that the tags do not record (prey layer, a third whale's sound, boat), nor that the listener heard nothing (a recorder hearing a coda does not show the whale heard it). The S19A table lists codas found in excerpts of the tag audio; the main analysis treats a bin with no listed coda as having no coda, which is an assumption (sensitivity s2 restricts to annotated excerpts). Partner-to-partner distance is unknown.

## Data already seen

T-2152's `dominica.txt` (pooled heard-coda row: 4 vs 2.90), the S19A coda counts per tag and focal flag, the annotated excerpt spans and the clock offsets above (printed by `offsets.py` before this plan). An earlier scratch run of this contributor counted partner codas by listener depth state on these pairs, without click outcomes. I have not looked at listener first-click times on these tags.

## Commands

```sh
python3 -I experiments/partner-coda-first-click/offsets.py RETAG.csv
python3 -I experiments/partner-coda-first-click/score.py RETAG.csv CLALL.txt S06_FOLDER > experiments/partner-coda-first-click/score.txt
python3 -I experiments/partner-coda-first-click/recount.py RETAG.csv CLALL.txt S06_FOLDER > experiments/partner-coda-first-click/recount.txt
```

`recount.py` will be written separately from the plan text and recompute the counts, gain and placebo.

*Note of 26 December 2026, after the score; nothing above is changed.* The short checksums under "Data" end wrongly. The files used are `retag.csv` `17b37605…069856` and `clall.txt` `26606776…808eb2`, as pinned in full in `lib.py`, which the programs check.
