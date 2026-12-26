# Does the rest of either conversation require more groups?

Post hoc scope check · 26 December 2026. The original question
about the two selected four-call windows also motivates an audit
of their complete annotated bouts. The initial scores, timing
alignment, two neighboring linked rows on either side and the
different fits of ABAB and ABCB in quartet two are known. This
extension cannot rescue an identity claim.

Use all S19A rows in each of the two pairs of (tag, REC, Bout)
containing the targets. Show total starts, label counts, time
spans and maximum concurrent series on each recorder (strict
overlap, a point alone contributes no span). Show linked and
unlinked counts separately. In the joint comparison use every
#3074 link within that pair of blocks that has unique incidence
at each end across the two tags on this date. Restrict the clock
to each recorder's own times. Keep original quartet positions
as references. Check that all four are included.

Build an undirected graph on the joint calls, with an edge if
two calls overlap on both tags or satisfy the replicated signed
IPI difference over 0.10 ms in the original plan. Repeat for overlap
alone and spacing alone. Find the exact minimum number of groups
permitting all edges to cross between groups, by exhaustive coloring
with symmetry removed. Give a largest clique (all pairs separated)
as a check. If more than two colors are needed, report the fewest
vertices whose removal admits two if a single deletion suffices,
otherwise say at least two. Count two-group possibilities on the
four focal calls that extend to the block using two groups.

Repeat on the mutually timed marks from follow.md at both collision
radii, then with the additional exclusion of IPI <= 2.72 ms at
1 ms radius. Missing medians supply no spacing edge. Empty or
one-click series cannot supply an overlap edge. Give missing counts.
For each vertex of the reported clique include locators and both
medians. These are conditional constraints, as one pulse outlier
or echo can introduce a spurious edge. No caller labels as evidence.
No upper bound on all animals present from these marks.
