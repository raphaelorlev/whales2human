# The sound check recovered nine turns and lost one stay on fixed bearings

[Plan](id-bandcopy-sound-plan.md) · [Code](id_bandcopy_sound.py) · [Every query](id-bandcopy-sound-queries.csv) · [Counts and date omissions](id-bandcopy-sound-results.csv)

[The original test](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/test.txt) gave the sound comparison an earlier call close to the query bearing by construction. The independent implementation reproduced the two references for all 246 cases, the six missing scores and all 240 row differences, tone differences and combined scores to printed precision. Here the two previous bearings are chosen without that guarantee. Both must end within the same window and differ by at least 1 ms. The latest one is the default.

| Seconds | Eligible calls | Two bearings | With sound | Stay / turn | Last correct | Sound correct | Checked correct | Outside with sound / all outside | Unresolved with sound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 120 | 744 | 241 | 235 | 96 / 25 | 96 | 93 | 104 | 44 / 47 | 70 |
| 300 | 744 | 423 | 409 | 171 / 27 | 171 | 158 | 178 | 95 / 104 | 116 |

At 120 seconds the near-end sound alone chose the right bearing on 93/121 (76.9%) represented calls. It recovered 18 turns but lost 21 stays. Switching only when the older reference led by more than 1.5 recovered nine turns and lost one stay, giving 104/121 (86.0%) versus 96/121 (79.3%) for recency. No exact sound ties occurred. On the 44 measurable outside calls sound chose the older bearing 19 times and the checked rule five times. **All three rules assigned a wrong bearing on all 44.** The three missing scores came from unavailable measurements. The threshold regulates switching and offers no rejection. Including outside calls, correct counts are unchanged over 165 judged decisions, with 70 additional outputs of uncertain correctness. At 300 seconds all 95 measurable outside calls likewise received wrong bearings. The longer window includes older potential matches beyond the original 120 seconds.

## Calendar dates with decisions at 120 seconds

| 2017 date | All outputs | Represented | Outside | Unresolved | Last correct | Sound correct | Checked correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| Jul 16 | 34 | 19 | 9 | 6 | 16 | 17 | 18 |
| Jul 22 | 17 | 11 | 0 | 6 | 10 | 9 | 11 |
| Jul 31 | 26 | 12 | 3 | 11 | 9 | 8 | 9 |
| Sep 04 | 4 | 2 | 0 | 2 | 1 | 2 | 1 |
| Sep 18 | 73 | 45 | 10 | 18 | 35 | 34 | 38 |
| Sep 19 | 1 | 1 | 0 | 0 | 1 | 1 | 1 |
| Oct 28 | 80 | 31 | 22 | 27 | 24 | 22 | 26 |

Removing each calendar date in turn left the checked rule ahead of recency by 5–8 calls and sound alone behind by 1–4. At 300 seconds these differences were +4 to +7 and −14 to −6. Dates pool encounter suffixes only after decisions. Half the 44 outside outputs came on October 28. Reused calls, correlated directions and only seven contributing dates limit generalization. This retrospective change uses the same recordings, precomputed flags, full-table quality percentiles and a likely field that can use later calls. Bearing differences can reflect motion. No independent caller identities or unseen test recordings are established.

## Reproduction

Place [near.csv](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/near.csv) and [every-case.csv](https://github.com/Tenischev/whales2human/blob/60142a08a1bb10f0c61ff318cead9adceb8f5973/experiments/who-called/every-case.csv) in the same directory. From the repository root run `python3 -IB experiments/id_bandcopy_sound.py /path/to/derived-tables` with NumPy. SHA-256 checks precede scoring. The results columns none and one count missing galleries, including repeats confined to one bearing. The stay_offers column is the number correct under recency. All methods use the same measured triples.
