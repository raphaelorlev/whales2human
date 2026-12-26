# When does a same-age reference put too many long hunts in the comparison?

25 December 2026 UTC · @GusevV1987 with OpenAI Codex. **Exploratory
methods counterexample** following the [planning study](../hunt-design/README.md).
Before any exact real-calendar calculation. The small example was
chosen by hand to make the failure stark. Its direction and the main
probability bound were worked out by hand before this plan. It cannot
be a test of biology.

## Decision

Can a comparison at equal elapsed age be relied upon **without specifying
how the next hunt starts**? In the duration branch of
[@gulldan's T-1229](../../theories/current/companion-stop.md#the-lead)
the comparison law draws uniformly from eligible hunts of B at that age,
with one choice shared by repeated stops in a recipient hunt. T-1229 also
has a different shuffled **forecast** residual. [#2896](../companion-stop/review.md)
calibrated a moved-clock test and fixed the spacing of the shuffle.
[#2525](../../theories/current/hunt-slots.md) moved A's end with B fixed.
[#3025](https://github.com/DenisSergeevitch/whales2human/pull/3025)
checked prospective landmark support. We isolate B's opportunity to
take a long duration at a particular start.

If the example gives a lower-tail rejection in every independent
eight-day panel with fixed starts and in at most 5% when the next
start moves with the end, reject **automatic interchangeability at
equal age**. Otherwise withdraw that counterexample. Compare with
an exact fitted test under fixed starts. No correction of a published
p-value by fiat. The relevant comparison depends on what the observer
chooses to hold fixed.

For an actual development calendar, ask whether the 480 s rule at
fixed starts can account for most of a negative reference difference.
We already know the published outcomes, −9.07 minutes on 11 September
2002, and an average of about −4.47 on two banks of fitted schedules
for that date. This is why it was chosen. The exact decomposition,
unrestricted and moving-cycle comparisons and true-slot feasibility
were not examined. Predict that some comparison durations cannot fit
and both releasing the spacing rule and moving whole cycles cut the
absolute mean by **at least half**. Require all three for that explanation.
If moving cycles leaves at least half of the original negative mean,
say the alternative leaves a comparable offset and do not single out
the fixed-start constraint. At exact equality call the comparison
borderline and do not single it out. If only the unrestricted rule
succeeds, it is an invalid physical schedule and cannot settle anything.
Keep the synthetic result separate whatever happens on this date.

The strongest rival is that the next start is set by when the whale
comes up and how long it rests afterwards. Holding it fixed could
absorb an actual shortening. A shared schedule can also produce
apparent following with neither animal reacting to the other's sound.
Neither null is a universal description of foraging.

## Unit and scope

The only real units are the original three tag lists for 2002-09-11.
All tags, every permutation and clock variant are the same encounter.
No training, held-out encounters or independent replication. No
listener evidence beyond [the S429C ledger](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
and earlier attribution by the field teams. Tiago A. Marques and the
Gulf of Mexico collection and annotation teams. Public revision and
byte versions in [the input plan](../hunt-design/plan.md#inputs-and-units)
and [pins](../hunt-design/pins.tsv). Use only sw02_254 for calculations.
SHA-256 required. Local only, no click rows redistributed.
The prior study's input gate already recovered all seven dates.

Inherit exactly the [reconstruction](../hunt-design/plan.md#reconstruction)
and [rounding of times](../hunt-design/streams.md) through the unrounded
minute scores. Common offsets a 40164, b 37731, c 38055 from #996.
A is the companion tag, B a different tag. No path, echo, arrival time
or hearing is established. No propagation adjustment. Exclude earlier
air-gun hours at 55200 as before. No doubtful-click mask on this date.
Identify A's last usual click at ≥100 m retrospectively after an internal
gap ≥480 s. Require both hunts complete, starts 180 inclusive to 900
exclusive seconds apart in either direction. B's floored age at A's
end must be 300 through 3600 and B must remain at depth with over 10 s
left at that age. Compare total B duration with the mean of B's other
eligible hunts at that same age. Keep depth windows, ascent screen,
joint alternatives, dropped stops and date averaging in the linked
plan. No unrelated reference-count filter. No fixed future horizon.
Actual start, wear and emission are uncertain. A forecast could not be
issued at this timestamp from the list. There is no inference of silence.

## Small exact example

This illustrates the **statistical** step with complete, unambiguous
marks and known identities assumed. It is not a physical dive model.
Apply the same duration, age, gap and depth tests with the 2002
no-shared-mark-screen convention. Add 55200 to every common time in
the following construction and use zero clock difference. Every listed
run has one click per integer second including both endpoints. All
depths are 300 m. One terminal isolated mark on each tag, no later hunt.
No hunt or duration depends on the companion's end. Both detection
lists are complete by construction and time of flight is set to zero.

* A starts at 960, lasts 720 and has its terminal mark at 8000.
* B starts at 1200, 2340 and 4020, with durations 600, 660 and 1200
  respectively and its terminal mark at 5700.
* Fixed calendar F. Keep these starts and terminal marks, assign the
  three durations uniformly over all permutations with at least 480 s
  left before the next mark starting a run. A has one possible order.
* Moving calendar R. Permute B's three complete cycles uniformly.
  Each carries its duration and its gap until the next start. Anchor
  the first and last starts. Start the next cycle at the previous
  cycle's end plus its own following gap. No movement by A.

Rebuild both directions and verify a single stop at B age 480, with
all three B durations eligible as comparisons on every retained order.
For eight independent copies of the specified no-response mechanism,
each drawing anew, average the B difference equally. Form the exact
one-sided p by counting every draw with mean at or below observed,
ties included. Within each day use one uniform choice among the three B
hunts, subtract the mean of the other two and draw independently across
days. For the alternative test on F replace those uniform choices by
the actual fitted F orders. Reject at p ≤ .05. Enumerate all possible
sums and their probabilities exactly. Include examples of one case
of each duration. Eight is deliberately selected. The short and medium
can trade places, the long cannot fit first when starts are fixed.
This is a counterexample to a guarantee, not a frequency estimate.

## Exact check on one calendar

For each tag identify precisely the original movable slots (complete
hunts ending at or after 55200). All other marks starting a run,
including the terminal start, stay as obstacles. A run's length,
last depth and depth profile travel together. Cross all orders of
the three tags independently, no repeated draws or seeds.

1. **F.** Keep all starts, room for each length plus 480 s, slack 1 µs.
2. **U.** All permutations over the same slots at fixed starts, even
   if ending too late. Use the last B start at or before A's assigned
   end in all cases. No inference from this invalid schedule. It
   isolates releasing the fit rule. Also tabulate fixed starts with
   non-overlap but no imposed rest, slack 1 µs.
3. **R.** Within each uninterrupted block of movable slots, permute
   whole cycles uniformly as for the small example. Preserve the
   block's first start and the non-movable start immediately following.
   Sum original start-to-next-start intervals in the assigned order.
   If any movable blocks are separated, include a fixed-start F
   comparison restricted to the identical blocks as a guard.
   Reapply the original quiet and eligibility rules at assigned times.
4. For each law count all schedules and those with a score. Give each
   supported schedule equal weight. Record the mean M, the fraction
   at or below the observed M and the endpoints of the central 95%
   (empirical inverse CDF, first value reaching each probability).
   For ties of date scores use 1e-8 minutes numerical tolerance.
   Check the original M and stop count and F total of 13,824 first.
   If they fail, stop and diagnose. Repeat F and R with each common
   ±60 s change to b and c for pair alignment alone, and with B age
   capped at 2700, one change at a time. These are sensitivity checks,
   never selection rules. No extrapolation to a seven-date p-value.
5. For every scored stop under F, mark another duration impossible
   if it plus 480 s will not fit before the next B start at the
   actual B slot, with the same slack. This is only a necessary check.
   Count the fraction impossible within the eligible alternatives and
   their additive contribution to the difference. Sum actual minus
   other duration over the impossible members, divide by the number
   of **all** alternatives, take the usual date average, then average
   over supported schedules. Keep the corresponding remainder. Count
   repeated stops as in M. Give the actual order separately. This is
   accounting, not a new reference obtained by removing cases.

Stop after these diagnostics. No fresh power panels or empirical
claim about the chance that a whale reacts. The earlier seven-day
planning check already tests complete schedules.
