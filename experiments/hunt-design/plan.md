# How much timing difference could a new set of paired dates detect?

25 December 2026 UTC · @GusevV1987 with OpenAI Codex. Exploratory **design check** of
[T-1229](../../theories/current/companion-stop.md#what-would-settle-it), requested in the
[movement guide](../../theories/current/listener-summary.md#what-would-settle-it) after
[@gulldan's correction](../companion-stop/review.md). Private plan before new scores or
simulation. The old estimate was about 10 new dates at the selected effect, 35 at half of
it. We have seen all published scores, including the [seven date means](../../theories/current/hunt-slots.md)
from @Shalimov04 and the [three later pairs](../../theories/current/three-more-pairs.md)
from @Danikanik. We inspected file size, column names and tag boundaries to limit reads.
No new recordings or withheld observations. No replication or change to translation progress.

## Decision first

Use the recommended difference in **durations** from the same listener's other hunts,
then compare with complete schedules the detector could return. A separate contrast
subtracts the difference outside the selected band. The corrected −3.40 minutes on 13
stops uses a forecast residual, while −5.74 on 12 stops uses durations with a different
null. Neither published tail probability measures power here. We found no exact recipe
for the old budget in the plan, code or review. This will be a specified replacement.

Can 10 or 35 *usable independent days* detect an extra 2.60 minutes of shortening,
or 1.30, four times in five at a one-sided 5% level? The scale comes from the later
five cases, which used different rules, weighted cases and did not need the partner's
exact end. It is a scenario, not their effect under our null. Do not use the selected
−5.74 as an assumed true effect. Expect 10 to fall short at 2.60. Report minimum
detectable shifts at both budgets. Require success under a second law that moves only
among admissible schedules, and report sensitivity to omitting each source date.
If decisions disagree, give no single recommendation. Even agreement concerns these
assumptions alone. Do not convert usable days into field days.

The main rival is two whales sharing an ascent schedule or feeding conditions. A
shorter hunt is possible even if neither heard the other. A test of the middle band
alone also rewards indiscriminate shortening. Keep the other starts as a control and
report the cost. They do not identify hearing. Reaction, active listening, a rule
that can be issued live and a gain beyond observed shared conditions all remain untested.

## Inputs and units

[T. A. Marques and the original field and annotation teams' S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
including Dominica, Gulf of Mexico and the other tag programmes. Public supplement
f35af43d1978877a95bf832dc5c2b2725512b377, clall.txt link at line 69. No separate
licence identified. Local calculation only, no row redistribution. The reference
SHA-256 of the full file is 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2.
We will instead verify contiguous slices bracketing exactly the following tags, with
status 206, total size 417146705, exact range length, adjacent tag names, consecutive
line numbers, one version and new hashes recorded before scoring. No full rehash.

Use all ordered pairs in each clock group below. Add these seconds to tag elapsed
time. Same clocks, definitions and affiliations as [T-1229](../companion-stop/plan.md#exact-definitions)
and [its review](../companion-stop/review.md#inherited-rules-clarified-after-scoring)
at cf5c2b21d36fefb6618ef4467c2c222b2ef24158, derived from #429, #996 and S300Z.

| One development date | Group(s) |
| --- | --- |
| 2002-09-11 sw02_254 | a 40164, b 37731, c 38055 |
| 2014-04-29 sw14_119 | a 0, b 1870.17 |
| 2015-03-02 sw15_061 | b 0, c 3833.84 |
| 2015-03-19 sw15_078 | a 0, b 1224.22, c 2466.84 plus a second group c 2466.84, d 3053.39 |
| 2015-04-01 sw15_091 | a 0, b 2011.47 |
| 2018-05-20 sw18_140 | a 0, b 2093.46 |
| 2021-08-03 sw21_215 | a 0, b 13570.05 |

No March 31 (one original case before the band rule), nominal clocks, Norway, or
new pairs. These seven dates were selected, all positive in opportunity. Keep whole
dates and all their variants together. No training. Monte Carlo draws from a date
are not new evidence. Future dates would have to exclude every recording here and
related encounters, all views of the same animals in an encounter, ambiguous links,
and re-use across development and test. The design assumes independent dates.
There is no estimate here of the frequency of unusable dates or repeated groups.

A is the tag listing a last usual click and B a different tag on the same group clock.
Wearers are provisional field assignments, unverified at each stop. We have lists of
detections, no independent audio or guaranteed continuous coverage. A's last click at
depth is knowable retrospectively only after the next mark shows an internal gap.
No audio arrival or propagation correction. A direct path to B, travel time, hearing,
identity and even that clicking stopped are unverified. The endpoint is B's last
usual click in the current run, with no fixed future horizon. We compare total
durations at equal age, requiring over ten seconds left at the floored age. It is too
late for a live forecast. The clock sensitivity below is a scheduling check only.

## Reconstruction

1. Read in file order. Within tag retain first depth at each time, sort times.
   Keep clicks with **both** adjacent gaps above 0.2 seconds (outer gaps 9 s).
   Split these usual clicks at gaps at least 480 s. Start and end are first and last
   retained times. A hunt has length at least 600 s and median depth at least 200 m.
   A seen start is not first or occurs at least 480 s from tag origin. A seen end
   is not last. Use hunts with both. Keep all other starts as obstacles.
2. Outside 2002, within each original clock group mark doubtful usual clicks.
   For each five-click run compare the other list's first time at or after its
   first click and up to nine indices either side. Mark all five when starts differ
   by less than 2.5 s and all four corresponding intervals by less than 0.002 s.
   Union over companions. Within strictly 60 s of any such mark, flag end and
   listener moment separately. An end flag travels with the hunt and excludes that
   hunt for both roles, in either group if flagged in either. A moment flag stays
   at its time in its own group. No imputation. No screen for doubtful starts.
3. sw15_078c before the clock break must end at or before 16316 local elapsed s.
   In the second group it must start at or after 16376. Other spans start at zero
   with no upper bound. For 2002 only, require a companion end and B comparison
   moment at or after 55200 on the common clock to exclude earlier air-gun exposure.
   Reapply these span, time and moment rules at assigned slots.
4. Require A's assigned last depth at least 100 m. For each B take its last start
   at or before A's aligned end. Floor seconds since B start to age a. Accept
   300 to 3600 inclusive. Band M uses absolute aligned start difference in [180,900)
   seconds. C pools all others with both starts known. For B and each candidate
   other hunt on B at that same age, require assigned duration strictly above a+10,
   no blocked moment or end and the span rule. Require at least three usual marks in
   each inclusive window [a−20,a] and [a−80,a−60] of that hunt relative to its own
   start. Now median depth at least 200 m and no more than 30 m shallower than before.
   Move depth profiles with the run. Use sorted depths including missing values last
   for windows, ordinary median over the whole hunt (missing fails). Require
   actual B eligible in that group. Others for 078c may qualify in either.
   **Change** from the reference code. No minimum of ten unrelated whales' dives
   at that age. Durations need no fitted reference. Check ages through 2700 s
   separately, as support is printed to 45 min, without assuming support continuously.
5. Within each band drop stops with no other eligible B hunt, then group by B tag
   and actual B hunt on that date. Intersect eligible alternatives over the remaining
   stops in that group. Drop the group if empty. Use actual minutes less mean other
   minutes from the intersection at each stop. Average stops within band and date.
   Weight dates equally. No cross-date substitution for a comparison.
6. Before new simulations require the M stop counts 3,1,1,2,2,1,2, eleven distinct
   B hunts total, date means rounding to −9.07, −18.62, −6.50, −0.87, −0.66, −5.53,
   +1.06 minutes respectively, 13 stops before needing a comparison and −5.74
   overall. If any differ preserve the run, diagnose and stop or amend explicitly
   before simulations. A successful replay does not validate synthetic labels.

## Future test and simulations

Keep all starts fixed. Follow the [fitted shuffle](../companion-stop/review.md)
independently per tag. Permute only complete hunts whose original ends meet the
quiet limit, retaining one order for c on March 19. In descending duration, ties
in original order, assign uniformly to an empty movable slot when that duration
fits at least 480 s before the next start (one microsecond slack). No other slots
move. Shorter runs fit every slot available to longer ones, hence this is uniform
over allowed permutations. Reapply case rules. This mechanical gap is necessary
but cannot certify that an actual detector would label an invented session so.
No response is inserted into raw records.

Primary design uses the date mean M when present. The **specificity check** uses
M minus C on dates with both. For each design independently, simulate N usable
dates by drawing one of the seven templates with equal probability and replacement
for each date. Within each keep a uniformly shuffled date conditional on the required
scores existing. This target gives each type equal weight *among usable dates*.
Compare the sum across dates with 199 independent shuffled sums on exactly those
templates and the same conditioning. Call it shorter if (1 + count at or below
the test sum)/200 ≤ .05, hence strictly below the tenth smallest comparison.
Keep ties conservative. Sum integer scores rounded once per date to nearest 0.001
minutes (ties to even) after forming M or M minus C. This is an explicitly
specified randomization test, not a proposed cutoff on a published p-value.
For actual future data draw new orders independently, without assuming any old
templates. Mixing templates belongs only to this planning exercise.

Use two independent banks, A for comparison draws and B for testing. Per bank,
date and variant use 32768 unconditional orders. Retain all usable rows. Report
support per bank. If either has under 1024 usable rows for any required date,
or no variation at all across every template, stop that scenario as unsupported.
With NumPy 1.26.4 PCG64 use seed 1229480 with integers appended to separate
streams in the order described in the implementation note to be locked before
simulation. No peeking, rerunning seeds for success or adding dates.

1. **Sensitivity to a location shift.** For each N in 5,10,15,20,25,30,35,40,50,70
   generate 8192 independent panels. For each retain the B test sum minus the tenth
   comparison, divided by N. A uniform per-date improvement must strictly exceed this
   difference. Report the least multiple of 0.001 minutes giving ≥80% successes,
   and power at 0, 1.30 and 2.60 minutes. This shift is on a statistic. It may
   exceed feasible individual effects. It gives neither an unconditional lower
   bound nor a biological response model. In M minus C a shift in M alone counts,
   an equal additive shift in both cancels.
2. **Rival on realisable schedules.** Keep the same rosters, comparison sums and
   timing rules at N=10,35. On the retained test orders draw proportional to
   exp(−b M), using M in minutes *before rounding*, independently within each
   type. Select b ≥ 0 for a reduction in the equally weighted average of the
   seven expected M values by 1.30 or 2.60 relative to their own uniform means.
   Refit for the subset eligible under each design, including for M minus C.
   Seek the first bracket by doubling from 1 through 1024, then 60 bisections.
   Subtract each type's minimum before exponentiating. If no bracket, flag
   impossible in this bank. If any type's reciprocal sum of squared normalized
   row probabilities is below 100, flag unstable and give no recommendation.
   Record achieved means of M and C. These are alternative joint timings with
   the same constraints, selected to fit a scenario. No identified mechanism.
   C can change too. A failure on M minus C is compatible with shared timing.
3. At N=10,35 repeat both models after omitting each one of the seven dates.
   Also reverse the two banks on the full roster. Separately shorten the age
   limit to 2700 s inclusive. For two other checks shift all non-reference
   clocks within group together by +2 or −2 s (2002 instead ±60 s on b,c).
   Hold end flags, moment masks, calendar limits and the original free set
   fixed, changing just the aligned pair times. All keep the same scheduled
   permutations. Do not demand the same observed count under sensitivities.
   Use 4096 panels per sensitivity. Do not count variants as new dates.
4. Give Wilson 95% Monte Carlo intervals conditional on the two banks. A null
   frequency outside .03 to .07 suspends a budget for that scenario. At 1.30
   and 2.60 each budget clears individually only if the lower endpoint is
   ≥.80, misses if the upper endpoint is <.80, otherwise unresolved. Report
   M and M minus C separately. A planning number robust for the controlled
   comparison requires both to clear both models including omissions, checks
   and calibration. Any unsupported, conflicting or uncertain case blocks
   that recommendation. A decision on a particular simulation does not imply
   this frequency in nature. No new source would be collected on this basis.

Report all runs, including disagreements, nominal hours and dates only in
aggregate as permitted, plus a separate blind reconstruction. Check that the
anonymous assigned orders meet all spacing rules and keep each hunt once. A
second computation measures repeatability only.
