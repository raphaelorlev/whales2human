# Where does the first error occur with two seeds?

Exploratory follow-up by @alitsvin with Codex on the same
[#1584 marks](id-many.md#five-step-feedback) and [seed mask](id-seedmask.md).
All seven unseeded repeat assignments occurred with two initial seeds.
[#1570](id-adeonline.md) compared feedback with true updates and
noted that they agree through the first error. Neither that comparison
nor masking older histories counts first failures by eligibility of
each track. Test whether unavailable histories dominate failures rather
than the scoring rule when both tracks are still available.

Use all 840 original and 1,452 additional BLE blocks starting with
exactly two seeds in the [original replay](id_seedmask.py), with the
same [dates and splits](id-seedmask-plan.md). The arms must coincide.
Read the local block decisions and the corresponding #1570 cached
times and query indices. The four history indices in the query at
block start give the two most recent marks of each seed in seed order.
Never refit or recompute scores. For each of five consecutive marks
check eligibility before updating only the assigned track, newest
mark first. Both ages must lie in [0.05, 2.50] seconds inclusive.
No issue is possible with fewer than two eligible candidates.

Stop classification at the first discrepancy from the full seed truth.
An issue on an unseeded target is false. For a seeded target count
its own ineligibility first even if both tracks fail, then the other
track's ineligibility, then abstention with two eligible (maximum
track probability below 0.95), then a wrong issue. Separate ages below
the lower limit, above the upper limit and both for the responsible
track. Count error-free blocks separately. Continue the recorded
trajectory to count unseeded issues after a previous error separately
from first failures. No claim that prior errors caused later ones.

Count blocks once. Compare the first two eligibility categories
combined against the three scoring categories combined. Require
strictly more eligibility failures in each original site and repeat,
including after each single held-date omission without refitting.
Report pooled original, each date, omission and first step counts.
No ratio for empty support. No new data, caller identity, recipient
behavior or independent replication.
