# Ordinary time proximity often reproduced the concentration of overrides

[Plan](id-bandcopy-soundphase-plan.md) · [Code](id_bandcopy_soundphase.py) · [Clocks](id-bandcopy-sound-phase-clocks.csv) · [Support](id-bandcopy-sound-phase-support.csv) · [All phases](id-bandcopy-sound-phase-grid.csv) · [Summary](id-bandcopy-sound-phase-summary.csv)

All eight recovered turns from the [clean panels](id-bandcopy-soundreuse.md) survived the clock and edge checks. The panels share those same eight observations. **32 of 60 integer phases** placed all eight in the same minute as at least one reference. **52 of 60** placed at least six in the same minute as both references, matching or exceeding the six at the actual boundaries. These descriptive counts include phase zero. Proximity in time can reproduce the pattern without requiring the original boundaries. The test leaves any acoustic effects of recording conditions unresolved.

## What the catalogue supports

Across eight encounters there are 1,170 listed files, four explicitly short. Of 1,162 consecutive start differences in filename clocks, 1,039 were exactly 60 s, 119 differed by 1 ms and four differed by more. The [builder](hawaii_codas.py) treats durations above 59.9 s as 60 and exports rounded seconds. [The segmentation code](array_codas.py) allows timing deviations under 2 s. Exact frame counts and sample continuity cannot be inferred. The analysis uses only nominally continuous catalogue stretches. Both filename and catalogue clocks must advance by exactly 60 s, and all files must be listed at full duration.

Short files, split stretches and unpadded edges removed 9, 20 and 35 original triples respectively, and 3, 6 and 20 fixed triples. The extra minute required on each side ensures every artificial bin fits. Phase zero reproduced physical file membership on all retained starts.

| Date in 2017 | Original kept / clean | Fixed kept / clean | Original wins / losses | Fixed wins / losses |
|---|---:|---:|---:|---:|
| Jul 16 | 29 / 29 | 18 / 18 | 1 / 0 | 1 / 0 |
| Jul 22 | 17 / 17 | 10 / 10 | 1 / 1 | 1 / 0 |
| Jul 31 | 11 / 42 | 5 / 12 | 0 / 0 | 0 / 0 |
| Sep 04 | 2 / 2 | 2 / 2 | 0 / 0 | 0 / 0 |
| Sep 18 | 44 / 62 | 30 / 44 | 4 / 1 | 4 / 1 |
| Sep 19 | 3 / 3 | 1 / 1 | 0 / 0 | 0 / 0 |
| Oct 28 | 65 / 80 | 23 / 31 | 2 / 2 | 2 / 0 |
| Total | 171 / 235 | 89 / 118 | 8 / 4 | 8 / 1 |

## Signed contribution to the change in correctness

Shift each grid by the same 0 to 59 seconds, leaving start times, scores and the 1.5 override fixed. Weight retained triples equally within each existing overlap component, components equally within date and dates equally. There were 49 original and 37 fixed components. A triple contributes its weighted win or loss if its query shares a bin with the stated references, zero otherwise. The denominator stays fixed. The table gives percentage points over the whole retained panel.

| Panel and references | Shared at zero | Actual | Phase mean | Phase range | At least actual |
|---|---:|---:|---:|---:|---:|
| Original, any | 135 | 1.25 | 1.43 | 0.41–2.14 | 40/60 |
| Original, both | 53 | 1.84 | 1.82 | 1.12–2.14 | 35/60 |
| Fixed, any | 78 | 4.69 | 4.36 | 3.26–4.69 | 32/60 |
| Fixed, both | 49 | 4.25 | 3.92 | 2.92–4.64 | 29/60 |

Including harmful switches, all changes shared a bin with at least one reference in 16 original and 32 fixed phases. The phases overlap heavily and are neither independent trials nor a significance test. Only four dates had any switch. No sound was re-extracted.

Run `python3 -IB experiments/id_bandcopy_soundphase.py "$TABLES"` with the [reuse inputs](id-bandcopy-soundreuse.md). In the grid, references 1 means at least one and 2 means both. Contributions are stored as proportions.
