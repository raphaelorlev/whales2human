# Does the forecast recover a known effect if we move the clicks?

**Only the strongest effect under ideal coverage met our sensitivity rule.** Even on artificial, uninterrupted trains we did not reliably recover a 10 ms beat after independent loss of 5% of marks. We never recovered 2.2 ms by the full rule. This is a test of [the forecast](../../theories/current/frozen-directions.md), not a bound on animal responses.

[Plan before moving marks](https://github.com/raphaelorlev/whales2human/blob/fcce5dfa5a043b737f46779b3d885b1db1539d89/experiments/frozen-directions/moved-plan.md) · [Separate positive control](https://github.com/raphaelorlev/whales2human/blob/049e872d7f4f3a36bccf27ce7cee84469cc0ba9a/experiments/frozen-directions/moved-plan.md#26-december--positive-control-after-the-first-survey) · [Every condition](recovery.txt)

## Two trains from different weeks

Take two recorded click trains from the same recorder in different weeks. Give each ideal direction separation. After each B click, change its next interval using only A's earlier clicks. For example, when θ is zero and A is halfway through the estimated cycle, a 10 ms effect shortens B's gap by 10 ms. The next decision now occurs 10 ms earlier. Recalculate the phase there. A missing or irregular history can switch the effect off.

From 3,659 recordings, each of 64 draws made 1,815 to 1,819 pairs, using a recording only once per draw. **Every draw missed the minimum of 1,000 forecasts.** In the 10 ms moving condition the maximum was 555. The large number of recordings hides how rarely two individually selected trains from different weeks remain regular together. These clips are a different sample from the field pairs.

| Simulated 10 ms effect | Mean saving, ms² | Trials saving ≥1 | Full passes |
| --- | ---: | ---: | ---: |
| Add to bounded outcomes, histories fixed | +15.72 | 55/64 | 0 |
| Move clicks and recompute histories | +6.39 | 42/64 | 0 |
| Move clicks with a changing extra delay | +0.32 | 29/64 | 0 |
| Move clicks and lose close B marks | +6.34 | 40/64 | 0 |
| No effect, no added losses | −1.24 | 28/64 | 0 |

Keeping the clock fixed gave a larger gain than moving it in 59 of 64 paired draws at 10 ms. The average difference was 9.33 ms². The two approaches differed by only 0.05 ms² on average at 2.2 ms. Gains above 1 alone were common even at zero effect. With the count requirement never met, zero full passes tell us little about false alarms.

## Positive control with uninterrupted synthetic trains

After seeing low counts in the first surveys we [specified](moved-plan.md) a separate check on 125 long artificial pairs in 25 synthetic weeks. Every condition shares the same underlying gaps within a trial. Drop marks independently **after** simulating the response. The decision requires at least 52 passes for a 10 ms shift and at most three at zero.

| Loss probability | Median decisions at 10 ms | Full passes at 10 ms | 95% Wilson interval | Passes at 2.2 ms | Passes at zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0% | 4,803 | 64/64 | 94.3–100% | 0/64 | 0/64 |
| 5% | 2,603 | 46/64 | 59.9–81.4% | 0/64 | 0/64 |
| 10% | 1,228 | 23/64 | 25.3–48.2% | 0/64 | 0/64 |
| 20% | 34 | 0/64 | 0–5.7% | 0/64 | 0/64 |

At both 5% and 10% loss all 64 trials at 10 ms met the count and sensitivity requirements and saved at least 1 ms² against the recent-trend forecast. Checking the failed criteria afterwards, the phase forecast did not beat B's own median in 18 and 40 trials respectively. At 20% loss all trials lacked support. A decision needs five completed intervals in **each** train. A single missed mark can break several later histories.

The intervals describe variation across these constructed trials. These loss rates are scenarios. No actual microphone sensitivity was estimated. We gave the sources perfect direction separation, omitted interference apart from the named masking check, and used regular artificial trains for the positive control. A detector can lose clicks systematically when they overlap. Test that on controlled mixtures of separate recordings.

## Replay

Use the [same versions, inputs and credits](README.md). The first command needs the 19 original Parquet files. The second needs no recordings. Place both CSVs outside the checkout. The last command uses just the standard library. No failed numerical trial remained. An initial test of the runner stopped before reporting scores because the synthetic rows lacked the date field used by the summary. We supplied B's date and restarted.

```sh
E=experiments/frozen-directions
python3 -I "$E/move.py" "$D" > "$D/runs.csv"
python3 -I "$E/positive.py" > "$D/controls.csv"
python3 -I "$E/recovery.py" "$D/runs.csv" "$D/controls.csv"
```

In [recovery.txt](recovery.txt), weeks are medians. Gain averages the equal-week savings over all 64 trials. Known adds the actual simulated increment to the baseline, information unavailable in field data. It is not guaranteed optimal. Support includes the signal check. Wilson intervals use all 64 draws. [check.py](check.py) compares shifted clocks against a scalar calculation and changes future marks.

A second implementation independently reproduced seed 357400, all 1,818 pairs and all 492,534 moved timestamps across the three nonzero moving clocks. It also reproduced the counts, gains and pass decisions for all 256 artificial trials at 10 ms. The original field output remained identical.
