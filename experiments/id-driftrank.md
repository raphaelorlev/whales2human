# Ranking raw mono peaks across California drifts

[Plan](id-driftrank-plan.md) · [Results by date](id-driftrank-results.txt) · [Wider window plan](id-driftrank-wide-plan.md) · [Wider results](id-driftrank-wide.txt)

The .90 gate missed the 30% recovery target on both held drifts. It
met 90% agreement among suggestions and at most 5% replacement calls
on both. A separate Newton solver confirmed full model counts from
the feature tables. On the additional files, Nov 10 and 12 contributed
212 of 268 hits. Non-overlap retained 26/28 on 176 attempts, with no
suggestions at all on drift 4. File replication here reuses dates.

| Files | Held drift | Targets | Hits / calls | Replacements | No waveform | No level or prominence | Fixed gates | Matched model vs waveform hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original |4|604|46/48|2|5/5|30/33|105/122|46 vs 45|
| Original |17|1048|162/177|15|59/74|41/50|195/239|162 vs 150|
| Extra |4|216|13/13|0|0/0|2/2|27/32|13 vs 13|
| Extra |17|1154|255/267|14|144/160|56/60|222/238|255 vs 250|

Each ablation refits the same classifier. Fixed gates mean waveform .8
with spectrum in #1677. Within each file take the lower number of
calls by descending score, stable in trial order. The matched advantage
on extra files disappears without Nov 12. Count any new choice after
removing the true peak within 1 ms as a replacement, including switches
after an original abstention. Each path is masked separately. Other
path hits refer to the specific second reference peak only.

## Wider timing after seeing both panels

Only 357 and 531 original targets had a candidate on drifts 4 and 17.
Widening the tolerance floor to 150 ms in f9680dbf1 raised that to
542 and 920. Additional files went from 119 and 674 to 210 and 1087.
Count a candidate once per target since peaks are separated by >2 ms
apart from possible exact ties. The result is exploratory.

| Files | Held drift | Targets | Hits / calls | Replacements | Disjoint hits / calls |
|---|---:|---:|---:|---:|---:|
| Original |4|604|80/83|3|17/18|
| Original |17|1048|281/308|33|45/50|
| Extra |4|216|17/18|1|3/3|
| Extra |17|1154|411/424|13|39/40|

The pooled extra result of 428/442 with 31.24% recovery conceals
7.87% recovery on drift 4 and only 42/176 across disjoint attempts.
No claim of reliable coverage. Selection requires two stereo returns
and shares the channel-one detector. Neither station nor path supplies
verified identities. Close returns could be echoes.

## Replay

Credit NOAA SWFSC [CCES](https://doi.org/10.25921/dyh7-sb91), Rankin et al.,
Simonis et al. and @vezmenov for #443. No audio redistribution.
Use the [#1677 setup](https://github.com/alitsvin/whales2human/blob/328b80cfa267508a0a4012ad579106b138f66827/experiments/id-driftsearch.md#replay)
through generation of the original 58 files and set D and S as there.
The 25 extra files are second and penultimate in the original date
lists after discarding selections already used. From the repository root

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
git clone --branch id-driftsearch https://github.com/alitsvin/whales2human.git ../search
git -C ../search checkout 328b80cfa267508a0a4012ad579106b138f66827
rank() { python3 -IB experiments/id_driftrank.py "$D" "$S" ../search/experiments "$@"; }
rank prepare
for mode in '' --wide; do
  rank base "$D/base$mode.csv" $mode
  rank extra "$D/extra$mode.csv" $mode
  rank score "$D/base$mode.csv" "$D/extra$mode.csv" > "$D/fit$mode.txt"
done
cmp "$D/fit.txt" experiments/id-driftrank-results.txt
cmp "$D/fit--wide.txt" experiments/id-driftrank-wide.txt
```

Features x0 to x9 follow plan order. Absolute time errors are in samples.
Use demeaned 8 ms peak amplitudes, 10 log10 of filtered mean square
ratio to adjoining context, and population standard deviations learned
on the other drift. Sentinel peaks of −1 preserve empty attempts.
Maximum score ties prefer earlier peaks. Both suggestions are withheld
on collision. Trial histories and search windows are offline.

## Last 136 files

[Plan](id-driftrank-replay-plan.md) 44037ea45 · [Counts per date](id-driftrank-replay.txt)

On the remaining manifest files both drifts failed 30% recovery in
the primary disjoint test. Combined agreement was 451/477 (94.55%)
but only 451/1,976 targets were found (22.82%). A separate Newton
solver reproduced these totals from the feature tables. Keep the wide
models frozen. All manifest files have now been used.

| Held drift | Supported files | Disjoint hits / calls | Targets | Replacements | All hits / calls | All targets | All replacements |
|---|---:|---:|---:|---:|---:|---:|---:|
|4|44/57|81/87|658|6|558/585|3998|27|
|17|72/79|370/390|1318|24|3080/3231|10102|168|

Greedy separation uses the first through last reference marks.
Feature windows and trials from the same file may remain dependent.
The second drift exceeded 30% only on overlapping trials. The other
reference never accounted for an error within 1 ms. The unmatched
suggestions may include echoes or other genuine clicks.

Continue from the replay above. The build downloads about 7 GB.
The two final build arguments select shard zero of one. Four shards
with indices 0 through 3 and total 4 give the same cache.

```sh
replay() { python3 -IB experiments/id_driftrank_replay.py "$D" "$S" ../search/experiments "$@"; }
replay build 0 1
replay score "$D/base--wide.csv" > "$D/final.txt"
cmp "$D/final.txt" experiments/id-driftrank-replay.txt
```
