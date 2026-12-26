# How many perfect blocks could any two-seed scorer achieve?

Exploratory audit by @alitsvin with Codex. Reuse exactly the original
BLE and SAV dates and extra BLE dates in the [known replay](id-seedmask.md).
The [#1584 oracle](id-many.md#five-step-feedback) corrected histories
but retained fitted scores. The [seed recount](id_seedmask_recount.py)
checked older targets hidden from the shortlist. Here only initial
two-seed blocks qualify. Can the age gate alone make a majority of
observed incomplete blocks impossible even with perfect scores?
Check original pooled and extra BLE separately. A share at or below
half in either panel defeats this explanation across panels.

Read local five-decision blocks and pinned [#3168 caches](id-bandcopy-adeondays-cache.csv).
At block start use each of the two supplied tracks' last two marks in
newest-track order. On the still-perfect prefix, test both ages per
track inclusively at 0.05–2.50 seconds. An unseeded target always permits
correct abstention (forced with fewer than two eligible, otherwise
chosen). Never refresh on abstention. A seeded target requires both
tracks eligible. Grant any correct eligible assignment a score above
.95, replacing that track's older mark with the current one. Stop on
first impossible assignment, attributing it to the target if ineligible,
otherwise the rival. Do not stop at an earlier observed model error.
Record whether that error precedes the structural barrier.

Count feasible blocks, observed perfect blocks, correct abstention
opportunities on feasible prefixes, and reachable blocks containing
only abstentions. Report each date, held sites, pooled original and
repeat, then apply both [test exclusions](id-seedaudit.md) without
refitting. Show leave-one-date-out sensitivity after exclusions. No
speaker or listener inference, no acoustic fit, and no new encounters.
