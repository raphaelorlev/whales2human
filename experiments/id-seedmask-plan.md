# Does adding older seeds help the same weighted fit complete five marks?

Exploratory follow-up by @alitsvin with Codex. [#1584](id-many.md#five-step-feedback)
already showed fewer perfect blocks for Weight than Direct. Changing both
fit and list confounded that result. Test whether older seeds recover
otherwise unreachable marks at the cost of competing for the same clicks.
This compares retrieval of inferred directional tracks on supplied marks,
with no named caller, listener or behavioral prediction.

## Freeze before the masked replay

Reuse every [#1584 block](id_many_roll.py), including its dates in
[id-many-roll.txt](id-many-roll.txt). Use the same seven original SAV
dates for testing the fit from nine original BLE dates, and the same
SAV fit for original BLE and the four repeat BLE dates (2019-05-17,
2019-10-28, 2020-01-26 and 2020-07-06). No independent validation.
Reproduce [Weight](id_many.py) once per training site from all original
training queries. Use means and absolute differences of two 20-feature
pairs per candidate, standardized across training candidates, a shared
linear logit with intercept, fixed zero outside and half squared slope
penalty. Equal date weights with mean one over training queries. Add
the total weight of represented queries with at least three candidates
to naturally absent queries in proportion to their original weights.

Follow the [original plan](id-many-plan.md) and #1570 file boundaries.
In file order reserve each original five-mark span whose initial two
histories and first target start beyond the last reserved span. Order
all tracks with two previous marks aged 50–2500 ms inclusive by newest
occurrence. Reject a block if any expanded seed mark or any of the
five targets already occurs in a retained block. Neither policy changes
this selection. The masked arm can only use the first two IDs fixed
at block start, full can use every initial seed. At each target score
only tracks with both latest marks still in bounds. Withhold with fewer
than two candidates or maximum track softmax below 0.95. Update only
the issued track with that target, separately per arm. Never reseed.
Score both against all original seeds, including older ones hidden from
the masked arm. Only an unseeded target requires abstention.

## Decision and checks

Compare exact five-mark blocks, full-only and masked-only successes,
hits, issues and false issues among unseeded marks by site and date,
original pooled and repeat separately. Show two-seed invariance and
larger lists. Require more exact blocks with full than masked in each
held site, original pooled and repeat, with at most 2% unseeded errors
in each. Report each test date omission without refitting and no rate
for zero support. Check full counts against #1584 before interpreting.
Retain file and block keys locally for the separate #3168 sensitivity,
publish aggregates only. The reference includes the test receiver and
offline inference. Success cannot establish physical source identity.
