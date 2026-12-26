# Does expanding the two-track shortlist recover older sources safely?

After #1570, before scoring. A support audit showed 8897 of the 9482
outside-pair targets had an eligible older history. Unlike #1435
streaming, condition on supplied reference histories and marks. Unlike
#1570, resolve older tracks explicitly. Use the exact same target rows
and date floor. Eligible means the last two marks are both 50–2500 ms
old. Order tracks by latest occurrence, reset per file. No current
source used for candidates. Use frozen extraction and direct .95
baseline from alitsvin/whales2human a6401000bf8cc03cb01f99bbc75ff7ce69e6edec.

Train a shared linear utility per candidate using means and absolute
differences of the two 20-feature comparisons, standardized on training
candidates, intercept and L2 penalty 0.5 times squared slopes. Softmax
over all candidates and fixed zero for absent. Give equal weight to
each date, average query weight one. Fit only opposite site on original
dates. Score the additional #1152 BLE dates separately with original
SAV fit. Issue only if best track probability >= .95. Compare timing
and level only, and the original #1570 direct model on identical rows.

Primary success on original dates requires at least five percentage
points more correct issues per total query than direct, precision >=95%
and <=2% false issues on targets without any eligible history, pooled
and by held site. Require positive hit gain dropping each day. Apply
same pooled criteria separately to additional BLE. Report older hits,
wrong assignments, previously correct losses and paired results at
the smaller issued count per date ranked by best candidate probability.
Report a disjoint sensitivity reserving all candidate marks and target
greedily in time order. Inferred labels are not identified whales.

## After the failed rejection test

Unchanged targets, date weighting, feature scaling, penalty, .95
cutoff and success criteria. Add a second loss term for each training
query with an eligible answer and K >= 3. Remove its true candidate
and train the remaining list against absent. Weight each such term
the same as its original. Compare with a control that instead adds
the same total weight spread uniformly over naturally absent training
targets within each training site, proportional to their original
weights. Keep evaluation unmodified. Report direct versus both fits,
including older hits and absent errors on both sites and the repeat.
This is a post-score intervention on reused dates.

## Five-step feedback after both fits

Freeze Weight and compare direct on identical five-mark targets.
Seed all eligible histories at each #1570 block start, keeping only
blocks whose entire expanded seed plus queries share no marks with
previous retained blocks. Keep seed IDs fixed. Direct uses the latest
two seed IDs in fixed order as before. Weight can use all seeded IDs.
Update only issued tracks. At each step pass only histories whose
newest two marks are still in bounds. Withhold if fewer than two
remain, never add new tracks. Report full block scores against the
same expanded seed truth (correct assignment for any seed, abstain for
nonseed), issues and nonseed errors by site, date and step. Compare
against an oracle that refreshes eligible or stale seeds with actual
labels after every prediction. Require higher exact share and hit
share than direct, precision >=95%, nonseed false issues <=2% pooled
and by held site and in the repeat. Check omission of each day.
No threshold changes or interpretation as verified identity.
