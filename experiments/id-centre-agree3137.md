# Even field-specific oracle cutoffs cannot reach 91 correct at four outside acceptances

[#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · @alitsvin with Codex · [Plan](id-centre-agree3137-plan.md) · [Code](id-centre-agree3137.py) · [Full frontiers](id-centre-agree3137.csv)

On the [235 prior-only triples](id-bandcopy-soundhold.md), a single near-channel cutoff can retain at most **66 correct represented choices** while accepting at most four outside bearings. Taking the minimum across three readings for each reference lowers this maximum to 52. Allowing a different cutoff in each of six field encounters with complete access to test labels raises these bounds to 78 and 67. Neither reaches 91 of 121.

## At the shared four-outside budget

| Score and scope | Correct | Wrong represented | Held represented | Outside accepted | Unresolved accepted / 70 |
|---|---:|---:|---:|---:|---:|
| Near, global | 66 | 6 | 49 | 4 | 19 |
| Three-reading minimum, global | 52 | 4 | 65 | 4 | 14 |
| Near, per field | 78 | 6–10 | 33–37 | 4 | 22–29 |
| Three-reading minimum, per field | 67 | 4–5 | 49–50 | 4 | 15–20 |

Ranges cover all maximizers of the correct count. Endpoints in different columns need not occur together. Unresolved bearings have no correctness label.

## What would 91 require?

| Score and scope | Maximum correct at zero outside | Minimum outside for ≥91 | Correct at that budget |
|---|---:|---:|---:|
| Near, global | 45 | 21/44 | 93 |
| Three-reading minimum, global | 41 | 17/44 | 93 |
| Near, per field | 59 | 16/44 | 92 |
| Three-reading minimum, per field | 49 | 13/44 | 91 |

The ranking that retains more correct choices at four outside acceptances needs a larger budget to reach 91. The conclusion depends on the operating point. Each row is a retrospective feasibility bound. No selected cutoff is proposed for deployment.

## Why these bounds are exact

Reproduce the [checked choices and confidence](id-bandcopy-agree3137.md). All 235 cases are readable. Compare each reference to the query within the same reading. Use near alone or the minimum signed similarity across near, second-near and far for each reference separately. Choose the older reference only when it leads by more than 1.5. Confidence is the larger of the two similarities, even when the checked rule selects the other reference. The helper's held-date acceptance flags play no role here.

Enumerate every possible upper tail, including empty and full. A strict cutoff keeps tied scores together. All 235 confidence values happened to be distinct within each method. Direct threshold comparisons check every attainable set of counts. For field-specific bounds, group by NOAA field encounter, combining September 18 and 19. Only four fields contain outside cases. The oracle can accept freely in the other two. Dynamic programming maximizes correct count for each exact outside expenditure and retains every tied secondary outcome. Then take the best at or below each budget. A separate reverse-order calculation minimizes expenditure for each exact correct count and checks all 180 frontier entries.

This upper bound applies to the two fixed rankings and checked choices. Reused calls, direction-based selection and alignment of the far reading limit interpretation. New scoring rules or independently labeled encounters require their own evaluation.

## Replay

Run `python3 -IB experiments/id-centre-agree3137.py INPUTS` with NumPy and @Tenischev's [pinned #3137 tables](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called) near.csv, second-near.csv and far.csv under INPUTS. The optional second argument locates the archived #3144 panel and metadata, defaulting to the script directory. The optional third argument supplies the pinned id-bandcopy-agree3137.py path, defaulting to that helper directory. Input digests are checked.

Source via @yesetsissenov's [data card](hawaii-codas-card.md). NOAA Pacific Islands Fisheries Science Center. 2022. Hawaiian Islands Cetacean and Ecosystem Assessment Survey (HICEAS) towed array data. Edited and annotated for the 9th International Workshop on Detection, Classification, Localization, and Density Estimation of Marine Mammals Using Passive Acoustics (DCLDE 2022). NOAA National Centers for Environmental Information. [DOI 10.25921/e12p-gj65](https://doi.org/10.25921/e12p-gj65).
