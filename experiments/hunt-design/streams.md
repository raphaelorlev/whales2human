# Implementation choices fixed before scoring

25 December 2026 UTC · Supplement to [the plan](plan.md). This note makes
two independent readers able to reproduce even the **same** random draws.
Keep the one microsecond tolerance for fitting only. Otherwise IEEE binary64.
Form end on A as start + assigned duration, then add (offset A − offset B),
then subtract B start, in that order. Form absolute start gap as
abs((B start − A start) − (offset A − offset B)). Flag doubtful times in
common time, convert the listed flagged marks back to tag seconds by
subtracting the same offset for end and moment screens. Use original end
times for end flags. Use assigned end for span and quiet eligibility. Apply
clock perturbations only to the difference in offsets for the pair. Keep all
controls separate from M in the intersection and use every qualifying
non-M stop on the date, including other stops on B. Arithmetic mean in
seconds for the comparison alternatives, divide the difference by sixty.
For every retained stop use its group's common difference. One date gets
one vote, not one vote per tag or per diving direction.

## Orders

NumPy default_rng with sequence [1229480,0,bank,date,tag]. Bank A=0 or
B=1. Date is the zero-based plan row (0 to 6), tag its zero-based rank
among the distinct tags on that day in alphabetical order. Generate
random((32768,m)) with m movable hunts in this tag. Rows are independent.
For each step j in descending duration order (ties earlier start first)
list unused eligible slots in ascending start order. Choose the floor of
column j's variate times the list size, zero based. All slots including
immovable obstacles remain in the original time order. Use the same orders
for all four variants. Retain surviving rows in generation order. No
reassignment solely to pass a case count.

## Experiments

NumPy default_rng([1229480,1,variant,design,omit,reverse]) with variant
0 original, 1 through 2700 s, 2 positive clock, 3 negative clock. Design
0 M or 1 M minus C. Omit 0 none, otherwise 1 to 7 for the deleted date.
Reverse 0 uses A for comparisons, B for testing. Reverse 1 swaps these.
Change one thing at a time. All primary sizes share prefixes of the same
8192 simulated 70-date panels. All sensitivities share prefixes within
each separate run of 4096 simulated 35-date panels. Check 10 and 35 for
the second law at primary and in all sensitivities.

With P panels draw in **date-major** order. For each position draw
random(P) selecting the retained date type via floor(u × type count)
from the surviving chronological list. Then random((P,200)). Columns
0 to 198 index independent comparison scores by floor(u × number of
usable orders for this type in the comparison bank). Column 199 does
the same for the test bank and also selects the tilted scores by the
first normalized cumulative weight strictly exceeding u, in surviving
row order, cumulative sum divided by its last value. Use a separate tilt
for each target. Bisection on unrounded mean, use the final midpoint.
Sum integer thousandths with int64 or wider. Shift thresholds require
strict inequality. For the rank quantile use sorted difference number
ceil(.8P), numbering from 1, then the least nonnegative shift in
thousandths passing strictly. Wilson intervals use 1.959963984540054.

This curve describes the actual 199-comparison rule. The day mix is
random, budgets use the same simulated prefixes and ties count against
detecting a shortening. A successful M test alone cannot establish
band specificity. A directional M minus C test is a second design
comparison, with its own usable-day condition. We do not count the
two tests together as one joint 80% event.
