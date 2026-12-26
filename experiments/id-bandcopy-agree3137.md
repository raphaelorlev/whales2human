# The minimum across three readings loses nine correct choices

On #3144's fixed 120 s panel, the minimum retained **60/121** correct represented choices and accepted **6/44** outside directions. Both miss the [planned targets](id-bandcopy-agree3137-plan.md) of at least 91 and at most four. The near baseline retained 69 with the same outside count. All 235 triples had all three measurements. No rows were replaced.

| Reading | Accepted /235 | Correct /121 | Wrong represented | Held represented | Outside /44 | Unresolved accepted /70 |
|---|---:|---:|---:|---:|---:|---:|
| Near |102|69|7|45|6|20|
| Far |73|53|3|65|4|13|
| Second near |105|70|7|44|6|22|
| Minimum |86|60|5|56|6|15|

The minimum takes each candidate's lowest signed similarity before comparing candidates. Different readings may set the two minima. Each gate has its own held-date cutoff. This procedure does not require three identical choices. Second near reprocesses near audio, so the three readings use only two receiver positions.

The [fold and omission table](id-bandcopy-agree3137.csv) reports the minimum's six outside acceptances on July 16 (1/9), July 31 (1/3) and September 18 (4/10). October 28 supplied 22 outside queries and none passed. September 18 and 19 share field context, reflected in the 34 training examples for September 19 despite no outside cases on that date. After removing September 18 from both testing and calibration, 2/34 outside passed, with 34/76 correct. Removing any one date leaves the represented fraction below 60%.

## Replay and limits

Use Python with NumPy. Supply the [#3137 directory](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called) and the experiments directory containing [#3144 decisions](id-bandcopy-sound-hold-queries.csv), hawaii-codas-encounters.csv and hawaii-codas-minutes.csv. These are NOAA Pacific Islands Fisheries Science Center HICEAS 2017 derivatives. The [script](id-bandcopy-agree3137.py) checks six hashes and reproduces all near decisions and gates. Its scores field supplies the pair of similarities for each reading. Original sound, score and gap fields remain near diagnostics.

```sh
python3 -IB experiments/id-bandcopy-agree3137.py experiments/who-called experiments
```

These reused queries compare alternatives defined by direction. Related calls, delay-informed far extraction and calibration using other dates including future dates limit interpretation. Outside acceptance is a decision against the directional proxy. Neither the actual source nor the error rate among unresolved choices is known.
