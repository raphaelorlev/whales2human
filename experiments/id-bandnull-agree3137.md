# The combined gate trades four correct choices for one fewer outside acceptance

The [planned comparison](id-bandnull-agree3137-plan.md) fails. Holding the choice fixed, the row gate retained 64 correct represented choices against 60 for the combined gate. The combined gate accepted six outside directions against seven for row. None reached either pooled target of at least 91 correct and at most four outside acceptances.

| Gate | Correct /121 | Wrong represented | Held represented | Outside accepted /44 | Unresolved accepted /70 |
|---|---:|---:|---:|---:|---:|
| Row |64|5|52|7|16|
| Tone |49|6|66|8|18|
| Combined |60|5|56|6|15|

For each reference the combined gate takes the minimum **after** adding scaled row and tone within each reading. All three gates use that combined choice and the same 1.5 switching margin. Only the acceptance score and corresponding training cutoff change. All 235 cases were measurable.

The combined gate beat both components on correct count with no extra outside acceptances in only one of seven recalibrated omissions. Without July 31, combined retained 64, row 62 and tone 38, all accepting 6/41 outside. Without September 18, combined retained 34/76 against 38 and 35. These are overlapping checks. The [table](id-bandnull-agree3137.csv) reports each date, pooled results and omissions. Cutoffs are rounded for display only.

## Replay

Use NOAA PIFSC HICEAS 2017 via @yesetsissenov, @Tenischev's [#3137 summaries](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called), and [#3144's fixed panel](id-bandcopy-sound-hold-queries.csv) alongside hawaii-codas-encounters.csv and hawaii-codas-minutes.csv. The [standalone script](id-bandnull-agree3137.py) checks six hashes. Defaults are the sibling who-called folder and the script directory.

```sh
python3 -IB experiments/id-bandnull-agree3137.py experiments/who-called experiments
```

This separate NumPy calculation reproduces all 15 combined count rows and seven displayed thresholds from the [three-reading comparison](id-bandcopy-agree3137.md). That result was known before this implementation. The repeated calls, near reprocessing and delay-informed far extraction share evidence. Other-date calibration can include future dates. Agreement with a directional proxy provides no independent evidence of caller identity.
