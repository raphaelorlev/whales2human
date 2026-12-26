# Older seeds helped complete blocks but left all seven repeat false assignments

[Plan](id-seedmask-plan.md) · [Code](id_seedmask.py) · [Counts and omissions](id-seedmask-summary.csv) · @alitsvin with Codex

**Failed the repeat rejection requirement.** With the same fitted
model, access to older histories raised perfect five-mark blocks from
89 to 131 on the original dates and 46 to 63 on repeat dates. Both
versions assigned 7 of 174 unseeded repeat marks (4.02%, limit 2%).
All seven occurred in blocks with only two seeds, where the policies
were identical.

## What changed

[#1584](id-many.md#five-step-feedback) changed both the scorer and the
candidate list. Direct completed 154 original and 68 repeat blocks.
Here both arms use the same frozen Weight fit from the other site.
The masked arm starts with just the two most recent eligible seed IDs.
The full arm has up to six. Both update their own issued tracks and
keep the 0.95 threshold. Both must identify any original seed, even a
hidden one, and abstain for any track outside the original list. Thus
an error on a hidden seed counts against exact recovery but never
enlarges the unseeded denominator. An exact block requires all five
decisions correct, including abstentions.

| Held sample | Blocks | Exact masked | Exact full | Both exact | Full only | Masked only | False on unseeded, masked / full | Unseeded |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BLE | 1,230 | 80 | 102 | 79 | 23 | 1 | 2 / 1 | 200 |
| SAV | 534 | 9 | 29 | 9 | 20 | 0 | 0 / 0 | 105 |
| Original combined | 1,764 | 89 | 131 | 88 | 43 | 1 | 2 / 1 | 305 |
| Additional BLE | 1,756 | 46 | 63 | 45 | 18 | 1 | 7 / 7 | 174 |

Correct assignments per issued mark were 2,848/2,872 masked versus
3,455/3,461 full originally and 2,804/2,836 versus 2,967/2,995 on
repeat dates. Two-seed predictions agreed at every step in 840 original
and 1,452 repeat blocks. On repeat, both arms made 7/137 false
assignments with two seeds and 0/37 with more. That small latter
denominator cannot establish a 2% bound.

## Date sensitivity

Leaving out each test date without refitting put the exact advantage
at +1.38 to +2.67 percentage points originally, +0.83 to +2.12 at
BLE and 0 to +5.25 at SAV. All 20 SAV gains came from 2019-04-17.
On repeat the range was 0 to +1.52 points. On 2020-01-26 the two
arms each completed four blocks with one gain and one loss. All 17
net gains came from 2020-07-06. Omitting that date left 13 perfect
blocks each out of 1,337. Repeat unseeded error rates remained above
2% after each omission (2.97% to 5.41%). The 2019-05-17 subset had
no unseeded marks, so its rate is undefined.

## Post-result explanation

After scoring, we split the blocks with more than two seeds by whether
any target actually needed an older seed. The masked arm necessarily
failed every such block. Full completed 42/844 originally and 17/271
on repeat. This accounts for the entire net gain. When older seeds were
available but never required, both arms completed 6/80 originally and
3/33 on repeat, with one gain and one loss in each comparison. This
uses target labels retrospectively and cannot guide candidate selection.

These are reused, clustered recordings. The four-channel reference
includes the tested receiver and offline processing. Track labels do
not establish animal identity. The [first-error replay](id-firstfail.md) separates unavailable histories,
low confidence and wrong assignments before subsequent updates.

## Replay

Credit the University of New Hampshire, JASCO Applied Sciences,
the ADEON team and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [SAON](../SOURCES.md#saon-adeon-onsets). Use the [#1584 replay](id-many.md#replay)
to prepare the original files and caches, including the expanded
training inputs. The [#1570 helpers](https://github.com/alitsvin/whales2human/tree/a6401000bf8cc03cb01f99bbc75ff7ce69e6edec/experiments)
supply features and file manifests. The program checks audio hashes
and matches all 44 full-arm step-zero rows in [the earlier log](id-many-roll.txt).
A separate backward history scan with the same learner and feature
extractors matched all 3,520 block decisions and 164 historical Weight
rows. Keep the filename-keyed block output outside the repository.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -IB experiments/id_seedmask.py ../research-id-adeonline/experiments ../inputs ../inputs/seedmask-blocks.csv
python3 -IB experiments/id_seedmask_verify.py ../inputs ../inputs/seedmask-blocks.csv
python3 -IB experiments/id_seedmask_recount.py ../inputs/seedmask-blocks.csv
python3 -IB experiments/id_seedaudit.py ../inputs/seedmask-blocks.csv
git diff --exit-code -- experiments/id-seedmask-summary.csv experiments/id-seedaudit.csv
```

The [verification](id_seedmask_verify.py) uses a separate scalar replay.
The [post-result recount](id_seedmask_recount.py) uses the full reference
to identify blocks that cannot be completed without an older seed.
The [evaluation exclusions](id-seedaudit.md) remove the only SAV date
with any exact successes. They leave the trained model unchanged.
