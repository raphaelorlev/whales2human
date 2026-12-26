# The first failure was usually abstention with both histories available

[Plan](id-firstfail-plan.md) · [Code](id_firstfail.py) · [Counts by date and omission](id-firstfail-summary.csv) · @alitsvin with Codex

**The eligibility explanation failed.** Of 757 failed five-mark blocks
on the original dates, 657 first failed because Weight withheld an
assignment with both histories available. On the additional BLE dates
this happened in 1,173 of 1,409 failed blocks. Only two of the seven
false assignments to unseeded marks on those dates were first errors.

## Count the first discrepancy once

Use only the two-seed blocks from the [masked replay](id-seedmask.md).
Both arms have identical decisions here. Each seeded target needs its
own track and each unseeded target needs abstention. Each track needs
two marks aged 0.05 to 2.50 seconds. If either track is unavailable,
the rule cannot issue. If both are available, the [frozen rule](id_many.py)
requires a maximum track probability of at least 0.95. We infer failure
to clear that threshold from the recorded abstention. We cannot tell
from this log whether a forced choice would have been right.

| Sample | Blocks | Exact | Target unavailable | Rival alone unavailable | Both eligible, held | Wrong seed | False on unseeded |
|---|---:|---:|---:|---:|---:|---:|---:|
| BLE | 501 | 77 | 20 | 63 | 340 | 1 | 0 |
| SAV | 339 | 6 | 7 | 9 | 317 | 0 | 0 |
| Original combined | 840 | 83 | 27 | 72 | 657 | 1 | 0 |
| Additional BLE | 1,452 | 43 | 164 | 65 | 1,173 | 5 | 2 |

When both histories failed the age test, the target took priority.
Of the 99 original eligibility failures, the decisive history was too
recent in 80 and stale in 19. Of 229 repeat failures of eligibility,
220 were too recent and nine stale. None of those decisive histories
violated both limits. At step one both histories must qualify by
construction. That step accounted for 408 original and 888 repeat
first errors, so the overall contrast partly reflects how blocks start.

The eligibility share of failed blocks stayed below half on every
individual date and after every single test-date omission. The omission
ranges were 15.81–22.19% for BLE, 3.07–6.40% for SAV, 10.11–14.69%
combined and 12.17–22.47% for additional BLE. These ranges measure
sensitivity to recording dates with fixed decisions. They do not
measure uncertainty across independent deployments.

## Which unseeded assignments came later?

| Additional BLE date | Unseeded marks | First error | After an earlier error |
|---|---:|---:|---:|
| 2019-05-17 | 0 | 0 | 0 |
| 2019-10-28 | 1 | 0 | 0 |
| 2020-01-26 | 60 | 1 | 3 |
| 2020-07-06 | 76 | 1 | 2 |
| Total | 137 | 2 | 5 |

The one original false assignment in these blocks also followed an
earlier error. The repeat denominator is 137 here. The other 37 of
174 unseeded repeat marks had more than two initial seeds and no false
assignments. These are counts of events in recorded order. Earlier
errors need not have caused later ones. First-error counts divided by
all unseeded marks would not estimate a corrected policy's error rate.

These reused recordings have inferred directions from offline processing
that includes the tested receiver. No source identity or listener
behavior follows. The [rank check](id-firstaudit.md) reconstructs the scores on these
abstentions. The [perfect-score bound](id-firstoracle.md) tests whether
a later age constraint would still prevent completion.

## Replay

Credit the University of New Hampshire, JASCO Applied Sciences, the
ADEON team and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [SAON](../SOURCES.md#saon-adeon-onsets). Start with the
[seed-mask replay](id-seedmask.md#replay) and its local block file.
The script verifies the file digest, reads only the original query
indices, times and labels from the two local cache directories
(`adeonline-data` and `ble-rep`), and checks counts against the
[earlier aggregates](id-seedmask-summary.csv). No model fitting,
new audio decoding or block-level export is needed.

```sh
python3 -IB experiments/id_firstfail.py ../inputs
python3 -IB experiments/id_firstfail_verify.py ../inputs ../inputs/seedmask-blocks.csv
git diff --exit-code -- experiments/id-firstfail-summary.csv
```
