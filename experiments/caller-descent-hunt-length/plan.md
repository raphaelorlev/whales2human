# Plan: does a whale's own coda on the way down tell how long its hunt will last?

25 December 2026. Owner [@aklto](https://github.com/aklto). Question, rules and programs by Claude Code (Opus 5.5). Committed before any hunt length was computed.

## Question

A sperm whale leaves the surface in silence, sometimes makes a coda on the way down, then switches on its regular (search) clicks and hunts until its last regular click, after which it climbs. [T-2152](../../theories/failed/coda-then-hunt.md) asked whether the wearer's own descent coda tells **when the hunt starts**. This study asks about the other end:

**When the tag wearer makes its own coda on the way down, before its first regular click, does that coda forecast how long the hunt then lasts (seconds from the first to the last regular click of the dive), beyond what the whale's own state at the first click already tells?**

Caller: the tag wearer (S19A `Focal` = 1). Behaviour: the wearer's own regular clicking stops (last click of the dive). Prediction time: the first regular click of the dive. Horizon: the end of that dive. Unit: one hunt = one dive of one tag. No listener is involved.

**Expected direction.** None assumed. The sign is taken from the development fit and must repeat on the later dates.

**Strongest rival.** The coda marks a social departure, not a state of the caller: two whales leave together, call, then part (T-2152, [T-1384](../../theories/current/left-before-click.md)). If so, a coda **heard** on the descent (`Focal` = 0) should do as well as an own coda. A second rival is annotation coverage: descents counted as silent may hold codas nobody marked.

## Progress check this study aims at, and why it cannot pass it

- Stage 3 **Caller**, check **held** (now 1 of 4).
- The result that would pass it: a rule fixed on the development dates (sign and coefficients below) improving the forecast of hunt length on recordings not used to choose it, by all criteria in [Verdict](#verdict).
- **This sample cannot pass held.** The only collection with the wearer's own codas, its regular clicks and its depth is Dominica 2014 to 2016. By [the date rules](../README.md#which-recordings-count) the dates from 2015-04-01 on "have already been scored ... cannot provide another unseen test". The one independent set with own coda marks and the same click table, the seven 2010 Azores tags of Oliveira's Figure III.2 ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), could not be downloaded on 25 December 2026: `repositorio.uac.pt` refused connections and the CORE copy (`core.ac.uk/download/61445435.pdf`) answered 403 or a bot check. So the later-date score below is a **sensitivity check**. A pass would leave the bar where it is and name the Azores tags as the held test. A failure retires the rule at this size.

## Data (outside the repository, checksums verified by the program)

| Source | File | SHA-256 | Use |
| --- | --- | --- | --- |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | `retag.csv` (= `dswp-2014-2016-retagged-maor-2025.csv`) | `17b37605…069856` | `Tag`, `Date` (last two characters = year), `TsTo` (s of the tag), `Focal` |
| [S06](../../SOURCES.md#s06-depth-and-posture) | `swYY_DDDxprh10.mat` / `prh13.mat` | as in [inputs.sha256](../inputs.sha256) | `p` (depth, m) and `fs` only |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) | `clall.txt` | `26606776…808eb2` | `sss` (s of the tag), `tag`, `z` |

No pitch, roll or heading is used, so the compass and posture repairs ([compass-repair](../../discoveries/compass-repair.md), [drifting-posture](../../discoveries/drifting-posture.md)) do not apply. **Depth repair:** [tools/s06.py](../../tools/s06.py) `loadmat` with `S06_REPAIR=faults,end` (pressure faults bridged, record cut where the tag came off).

## Rules (every constant)

1. **Tags.** Every tag with at least one S19A row. Key `swYY_DDDx` from `Date` year and `Tag` (as in [coda-then-hunt/dominica.py](../coda-then-hunt/dominica.py)). The S429C name is the same key, **except** `sw16_134a`, whose S429C name is `sw16_134ad` (the S429C row `sw16_134a` is a Norway male, `ListOfTagsUsed.txt` line 89).
2. **Depth at whole second s** = median of the repaired `p` samples with indices `round(s·fs)−4 … round(s·fs)` (trailing five samples, the W02 rule of [dive.md](../../discoveries/dive.md)). Values above 2,000 m are set missing.
3. **Clock faults.** `sw15_091a`: only seconds before 6,420 s are used (its depth record skips 11.23 s at about 6,432 s). `sw15_078c`: cut at 16,346 s (same rule as coda-then-hunt).
4. **Depth check** (coda-then-hunt rule): a tag is left out if the median |S06 depth − S429C `z`| over its clicks exceeds 20 m.
5. **Dive.** A maximal run of whole seconds with depth > 10 m whose maximum depth is ≥ 300 m, preceded and followed by a second at ≤ 10 m inside the usable record. Dive start D0 = first second of the run, dive end D1 = last.
6. **Hunt start F.** Among S429C clicks of the tag with D0 ≤ t ≤ D1, the first click of the first run of 21 clicks whose 20 gaps are all ≤ 2 s and whose median gap is ≥ 0.4 s (the onset rule of [descents.py](../coda-then-hunt/descents.py), here as a time). **Hunt end L** = the last S429C click with t ≤ D1. Hunt kept if F exists and L − F ≥ 60 s. **Outcome** y = ln(L − F) (seconds).
7. **Cue.** `own` = 1 if at least one `Focal` = 1 coda has D0 ≤ `TsTo` < F. `heard` = 1 likewise for `Focal` = 0 (secondary only).
8. **Rival predictors at F** (all known at the first click):
   - zF = depth at second floor(F);
   - vF = (depth(floor(F)−1) − depth(floor(F)−31)) / 30, m/s, positive down;
   - E = ln(F − D0), elapsed dive time;
   - P = y of the same tag's previous kept hunt if that hunt's L lies within 7,200 s before D0, else missing (flag m = 1, P set to the training mean);
   - G = ln(min(D0 − last S429C click of the tag before D0, 7,200)), time since the whale last clicked (recent clicking); with no earlier click G = ln 7,200.
9. **Models.** R: ordinary least squares y ~ 1 + zF + vF + E + P + m + G. C: R + own. Secondary: R + heard, R + own + heard.
10. **Split.** Development dates (the seven of [the date rules](../README.md#which-recordings-count)): tags of 2014-04-16 (106), 2014-04-24 (114), 2014-04-29 (119), 2015-03-02 (061), 2015-03-19 (078), 2015-03-26 (085), 2015-03-31 (090). Later dates: every other tag (2015-04-01 onward, including sw16_103a, sw16_115b, sw16_133a, sw16_134a). All tags of one date stay in one part.
11. **Fit** R and C on development hunts only. Training means for P come from development hunts.

## Scores

- **Development (exploratory):** coefficient b of `own` in C, with a 95% interval from 2,000 date-cluster bootstrap resamples (seed 1).
- **Later dates (sensitivity check, scored once):** ΔMSE = MSE(R) − MSE(C) with the frozen development coefficients. Uncertainty: 2,000 date-cluster bootstrap resamples of later hunts (seed 2). Null: `own` labels shuffled among the later hunts **of the same tag**, 9,999 times (seed 3), one-sided p = share of shuffles with ΔMSE ≥ observed (with +1 correction).
- Leave-one-later-date-out ΔMSE; per-date counts of hunts and cued hunts.
- **Secondary, not deciding:** ΔMSE for R + heard and for R + own + heard against R; the same score restricted to dives with at least one annotated coda (own or heard) anywhere in the dive (coverage control); b refitted on later dates alone (descriptive).

## Verdict

- **Nothing to hold:** the development interval for b includes 0. The later score is still printed.
- **Rule repeats (sensitivity pass):** development interval excludes 0, and on the later dates ΔMSE > 0, shuffle p ≤ .05, bootstrap lower bound > 0, at least 8 cued hunts on at least 3 later dates, and ΔMSE > 0 with each later date left out.
- **Rule fails:** development interval excludes 0 and any later criterion misses.
- Neither outcome moves the progress bar (see above).

## Units and limits known in advance

- Hunts of one tag, and of two tags of one date that dive together, are not independent. The bootstrap resamples dates; the shuffle stays within tag.
- S19A is a partial annotation; a "silent" descent may hold an unmarked coda (biases toward no effect). The coverage control addresses part of this.
- S429C wearer clicks were assigned by the S429C team; clicks of a close companion credited to the wearer would shift F or L.

## Closest work (open PRs searched in `open-prs.tsv` for hunt end, hunt length, descent coda, own coda, sonar onset, Azores figure)

- [#2893](https://github.com/DenisSergeevitch/whales2human/pull/2893): the whale's own clock (time on the hunt, depth, climb) forecasts the end of its hunt ten minutes ahead; no coda cue. Here the forecast is made at the first click and the question is what a coda adds.
- [#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945): another source's sonar onset and the end of a feeding bout (listener, not caller).
- [#3040](https://github.com/DenisSergeevitch/whales2human/pull/3040): search-train restarts after sonar (listener, pause-age baseline).
- [#2978](https://github.com/DenisSergeevitch/whales2human/pull/2978): depth where clicking starts and stops; no coda.
- Merged: [T-2152](../../theories/failed/coda-then-hunt.md) (own descent coda and the hunt **start**, same Dominica tags, rule seen; Azores not held), [W02](../../discoveries/dive.md) (fast opening and dive length), [w02-every-coda](../../theories/failed/w02-every-coda.md), [coda-then-slower](../../theories/failed/coda-then-slower.md).

## Data already examined

Before this plan I ran blind cue counts (no hunt length, no click after a coda except inside the coda's own span): of 657 own codas at ≥ 50 m on 22 tags, 22 had a regular click in the 20 s before, and only 6 S429C clicks fell inside own coda spans; 175 own codas at ≥ 20 m came after a regular click in the same dive, almost all while rising minutes after the last click. These counts made me drop a question about codas inside click trains. T-2152 had already read the hunt starts of these descents; nobody I found has read hunt length against a descent coda.
