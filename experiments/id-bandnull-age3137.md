# Earlier triples account for 11 of the 15 extra sound hits

[#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · @alitsvin with Codex · [Plan](id-bandnull-age3137-plan.md) · [Code](id-bandnull-age3137.py) · [Counts, dates and omissions](id-bandnull-age3137.csv)

**The planned robustness check failed.** Of 116 similar-age comparisons in [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137), 22 already appeared in at least one of the two scored panels. Sound beat recency 17 to 6 on those triples. On 94 changed comparisons sound still led 56 to 52, but omitting July 16 reversed the comparison to 44 to 46. No similar-age triple was entirely free of earlier calls.

## Reuse against the union

| Relationship to earlier comparisons | Queries | Sound hits | Recent hits |
|---|---:|---:|---:|
| Identical triple | 22 | 17 | 6 |
| Both references seen for this query in separate triples only | 0 | 0 | 0 |
| One reference seen for this query | 61 | 38 | 30 |
| Same query without either reference | 29 | 15 | 18 |
| New query in this role | 4 | 3 | 4 |
| All | 116 | 73 | 58 |

Against the first 240 scored rows alone, nine triples were identical and four shared no call in any role. Against the 123 scored clock rows alone, 15 were identical and seven shared no call. Two identical triples appear in both older panels. All 24 row comparisons preserved reference roles, published acoustic scores and verdicts. Including the six and five previously unscored rows as overlap opportunities left all group counts and outcomes unchanged, including date omissions. Their missing verdicts never receive credit.

## Changed triples by 2017 date

| Date | Changed | Sound | Recent | Sound minus recent after omitting date |
|---|---:|---:|---:|---:|
| July 16 | 19 | 12 | 6 | −2 |
| July 22 | 12 | 9 | 11 | +6 |
| July 31 | 14 | 7 | 9 | +6 |
| September 18 | 12 | 6 | 7 | +5 |
| September 19 | 3 | 2 | 0 | +2 |
| October 28 | 34 | 20 | 19 | +3 |

Sound remained above half after every omission. The failure concerns the comparison with recency. Changing the references preserves the query in 90 of 94 cases. The new-query count alone cannot establish independence because query calls can already be references. These observations reuse recordings and direction labels helped select the references. Independent source labels remain necessary.

## Replay

Run `python3 -IB experiments/id-bandnull-age3137.py INPUTS` with @Tenischev's [pinned tables](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called) same-age.csv, every-case.csv and clock-every-case.csv under INPUTS. Standard library only, SHA-256 verified. Match encounter plus exact call-start string, testing both reference orders. Use published right and compare the two ages since reference end, with half credit for equal ages. There were no ties. The CSV's changed and disjoint groups are additional summaries. The criterion column checks sound above half and above recency, leaving empty support blank.

Source via @yesetsissenov's [data card](hawaii-codas-card.md). NOAA Pacific Islands Fisheries Science Center. 2022. Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data. Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [DOI 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65).
