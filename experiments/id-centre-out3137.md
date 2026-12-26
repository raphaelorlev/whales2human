# Mixed assignments of the 70 unresolved bearings can reverse the sound gain

[#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · @alitsvin with Codex · [Plan](id-centre-out3137-plan.md) · [Code](id-centre-out3137.py) · [Every count and field](id-centre-out3137.csv)

On the 165 resolved queries, adding sound lowered held-field mean log loss from 0.5910 to 0.5113, a gain of **0.0796 nats per query**. The all-completions robustness check failed. On all 235 queries, if any number from **8 through 64** of the unresolved cases are outside, some assignments favor sound and others favor context alone. Sound wins under every assignment only for 0–7 or 65–70 additional outside labels.

Assigning all unresolved cases the same label misses the reversal. Both extremes favor sound. The worst assignment gives a gain of −0.0614 at 36 additional outside labels. The best gives +0.1548 at 34.

| Additional outside | Minimum gain | Maximum gain |
|---:|---:|---:|
| 0 | +0.05683 | +0.05683 |
| 7 | +0.00314 | +0.10219 |
| 8 | −0.00222 | +0.10728 |
| 35 | −0.06140 | +0.15483 |
| 64 | −0.00356 | +0.08487 |
| 65 | +0.00197 | +0.07915 |
| 70 | +0.03660 | +0.03660 |

## Support by field encounter

The last column ranges over all counts and all assignments within each field. All six gains are positive on the resolved subset. None remains strictly positive across every completion. Two fields have no resolved outside observations.

| Field | Represented | Outside | Unresolved | Resolved gain | Full-field range |
|---|---:|---:|---:|---:|---:|
| 1705-264 | 31 | 22 | 27 | +0.0078 | −0.0480 to +0.1568 |
| 1705-97 | 2 | 0 | 2 | +0.0176 | −0.3359 to +0.1172 |
| 1706-121 | 12 | 3 | 11 | +0.0625 | −0.1208 to +0.1330 |
| 1706-285 | 46 | 10 | 18 | +0.1438 | −0.0330 to +0.1738 |
| 1706-41 | 19 | 9 | 6 | +0.1014 | −0.0092 to +0.1164 |
| 1706-77 | 11 | 0 | 6 | +0.0785 | −0.1973 to +0.1827 |

## Fixed predictions and exact bounds

Use [the shared held-field fits](id-bandcopy-out3137.md) once, checking unique predictions, no unresolved training cases and separation of fields, dates and listed files. Freeze both probabilities before changing any evaluation label. Context includes ages, recording matches, level differences and reference direction separation. The expanded model adds best near-channel similarity and score gap.

For each query the gain is context loss minus augmented loss using natural logs. Start with all unresolved cases represented. For each, compute the change in gain if it becomes outside. At fixed count k add the k smallest changes for the lower bound and the k largest for the upper bound. Normalize by all queries in scope. A separate recurrence takes each unresolved row as either label, tracking the minimum and maximum sum for each count. It reproduces all 147 pooled and field-specific bounds within numerical tolerance.

These are sharp bounds under arbitrary binary assignments to frozen predictions. Physical constraints could exclude particular assignments. The endpoints have no assigned probability. Direction-informed selection, repeated calls and possible later training dates preclude field accuracy or identity claims. Independent resolution of ambiguous bearings would narrow the bounds.

## Replay

Run `python3 -IB experiments/id-centre-out3137.py` with NumPy and SciPy in the integrated checkout. Optional arguments are the experiments directory containing the pinned derived tables and the full path to id-bandcopy-out3137.py, defaulting to sibling files. The helper uses @Tenischev's [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) similarities and NOAA Pacific Islands Fisheries Science Center [HICEAS 2017 data](https://doi.org/10.25921/e12p-gj65) via @yesetsissenov's [data card](hawaii-codas-card.md). No audio is required.
