# The longer history adds two switches from one encounter

Both additional turns on the fixed 300 s panel are exact repeats of scored rule 4 triples in #3137. September 18 and 19 share field encounter 1706-285 and a nuisance exclusion fold. The only other query absent from the primary panel is a July 16 stay previously used as a rule 4 reference. **No new query survives exclusion of calls seen in either role across both original tables.** The [minimum](id-bandnull-horizon-plan.md) of three distinct dates and encounters with new turns fails even against just the primary panel. No model transfer or performance comparison was run.

| References ending over 120 s earlier | Scored stays | Scored turns | Missing scores | Same primary triple among scored | Changed gallery | Absent primary query |
|---|---:|---:|---:|---:|---:|---:|
| Neither |96|25|2|115|6|0|
| Older only |74|0|2|66|8|0|
| Both |1|2|0|0|0|3|

All 120 s two-reference decisions retain their gallery and labels at 300 s. Of 77 extra scored cases, 74 retain the latest direction with only the older reference beyond 120 s. Original primary selection required a matching direction within 120 s, so only a stay can reproduce an original exact triple in this stratum. With both references older the original constraint disappears, but the three cases cannot establish a contribution from sound beyond timing, file and level. Directions can change with movement.

[Code](id_bandnull_horizon.py) · [Coverage by date and encounter](id-bandnull-horizon.csv). Exact keys use encounter and catalogue start. Age uses unrounded catalogue end times. The primary column compares scored triples, new_query excludes even unscored primary queries, rule4 checks both references without regard to order, and new_any_role excludes all appearances in both tables. Only labelled stay and turn cases enter the counts.

Place [every-case.csv and clock-every-case.csv](https://github.com/Tenischev/whales2human/tree/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called) together. The catalogue, encounters and [fixed queries](id-bandcopy-sound-queries.csv) are included. Run from the repository root.

```sh
python3 -IB experiments/id_bandnull_horizon.py /path/to/derived-tables
git diff --exit-code -- experiments/id-bandnull-horizon.csv
```
