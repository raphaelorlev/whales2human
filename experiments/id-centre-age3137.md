# The same-age sound advantage depends on which disjoint calls are kept

[#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · @alitsvin with Codex · [Plan](id-centre-age3137-plan.md) · [Code](id-centre-age3137.py) · [Counts and date omissions](id-centre-age3137.csv)

**Only 41 of 116 triples can be kept without reusing any call.** Across all largest sets the sound score can trail recency by five correct choices or lead it by twelve. Both signs remain possible after omitting any one date. The planned robustness criterion failed. A fixed chronological scan, which never sees the scores, kept 38 triples and favored sound by four (25 versus 21). Its advantage was two to four after each date omission.

## What repeats?

The [same-age panel from @Tenischev, #3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) gives 73 sound hits versus 58 choices of the younger reference in agreement with the direction label. I reproduced both counts and 63 ordered reference pairs. The panel compares references no older than 300 s with age ratio at most 1.5. Its references are already selected using the query's direction. This audit leaves every triple unchanged.

Across 348 call slots there are 192 distinct encounter and start-time keys. Of these, 64 occur more than once, one up to eight times. Twenty-one query calls also appear as references. Weighting each reference pair once still allows different pairs to share a call. Here 224 pairs of triples overlap in at least one role.

## Exact selection bounds

| Encounter | Original triples | Maximum kept | Largest sets | Sound hits | Recent hits | Paired sound minus recent | Chronological sound / recent / kept |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 16 | 21 | 7 | 162 | 2–4 | 1–3 | 0 to 2 | 2 / 2 / 6 |
| July 22 | 13 | 3 | 21 | 2–3 | 3 | −1 to 0 | 2 / 1 / 2 |
| July 31 | 18 | 6 | 72 | 3–5 | 3 | 0 to 2 | 3 / 3 / 6 |
| September 18 | 19 | 10 | 80 | 5–7 | 4–6 | −1 to 3 | 6 / 6 / 10 |
| September 19 | 3 | 1 | 3 | 0–1 | 0 | 0 to 1 | 1 / 0 / 1 |
| October 28 | 42 | 14 | 9,504 | 7–11 | 6–10 | −3 to 4 | 11 / 9 / 13 |
| All | 116 | 41 | 558,707,466,240 | 19–31 | 17–25 | −5 to 12 | 25 / 21 / 38 |

The paired difference uses the same selected triples for both methods. Its extrema cannot be obtained by subtracting the separate marginal bounds. The October 28 omission alone leaves a range of −2 to +8 on 27 triples. These bounds describe achievable extremes, without estimating their frequency or treating alternative subsets as independent samples. Adjacent calls can share recording conditions, encounter and direction even with unique keys. No independent caller identification follows.

## Checks and replay

Use the released right flag before any rounding of the displayed score. Compare own_s strictly below other_s for recency. No printed age ties occur. The greedy rule accepts the earliest unused query whose three keys are unused, in stable query-time order. Exact enumeration works within 27 connected overlap components. It prunes only by size. A second recursion branches on the most reused call, allowing no incident triple or exactly one, and verifies maximum size, count and every extremum. Component maxima and bounds add, and counts multiply.

Run `python3 -IB experiments/id-centre-age3137.py INPUTS` with the [pinned same-age.csv](https://github.com/DenisSergeevitch/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/same-age.csv) in INPUTS. Standard library only, SHA-256 verified. No audio or upstream scoring code is needed.

Source recordings credited via the [#1539 data card](hawaii-codas-card.md). NOAA Pacific Islands Fisheries Science Center. 2022. Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data. Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [DOI 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65).
