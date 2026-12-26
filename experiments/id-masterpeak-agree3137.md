# Three readings agreed on a wrong bearing for 39 of 44 outside queries

@alitsvin with Codex · [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144) · [Plan](id-masterpeak-agree3137-plan.md) · [Code](id-masterpeak-agree3137.py) · [Counts and field omissions](id-masterpeak-agree3137.csv)

**Unanimity failed both planned checks.** At the same daily volume, three checked choices agreed on 100 correct represented answers against 98 for near similarity ranking, but assigned 39 outside calls against 36. Every single field omission left two or three more outside assignments under unanimity. The [earlier absolute target](id-bandcopy-soundhold.md) required at least 91 represented correct and at most four outside assignments.

All 235 near-readable triples from the [120 s gallery](id-bandcopy-sound.md) had complete near, second-near and far measurements. No pure sound minimum tied. All unanimous refusals arose from disagreement across readings. The panel omits the six original two-bearing queries without near measurements. Represented cases comprise 96 recent and 25 older directional matches. Outside means neither candidate matched. Unresolved bearings have no correctness label.

| Rule | Issued / 235 | Represented correct / wrong / held | Outside issued / 44 | Unresolved issued / 70 |
|---|---:|---:|---:|---:|
| Recency | 235 | 96 / 25 / 0 | 44 | 70 |
| Near checked | 235 | 104 / 17 / 0 | 44 | 70 |
| Unanimous checked | 214 | 100 / 13 / 8 | 39 | 62 |
| Near checked at matched volume | 214 | 98 / 17 / 6 | 36 | 63 |
| Recency on unanimous checked cases | 214 | 92 / 21 / 8 | 39 | 62 |
| Near sound alone | 235 | 93 / 28 / 0 | 44 | 70 |
| Unanimous sound alone | 170 | 86 / 11 / 24 | 26 | 47 |
| Near sound at matched volume | 170 | 86 / 19 / 16 | 22 | 43 |
| Recency on unanimous sound cases | 170 | 78 / 19 / 24 | 26 | 47 |

## Which mistakes survived?

Requiring all three checked decisions to agree withheld four correct and four wrong represented near choices, five outside and eight unresolved choices. It could only abstain on a near error. All 13 retained represented errors chose the recent candidate when the older one matched. Among 39 outside errors, 36 chose recent. As an additional diagnostic, only two of those 13 represented errors and 16 of the 39 outside errors had unanimous support for the same choice without the recency margin.

Compared with the daily volume control, checked unanimity shared 95 correct and 13 wrong represented choices. Five correct were unique to unanimity and three to the control. Of the outside assignments, 32 were shared, seven unique to unanimity and four unique to the control. Removing the recency default still left 26 outside assignments under unanimity versus 22 at matched volume. Those rules shared 15 outside decisions.

## Design and limits

Each checked reading switches to older only if its similarity advantage exceeds 1.5. Pure sound chooses the larger similarity. The volume control sorts complete triples within each date by the larger near similarity and takes as many as the corresponding unanimous rule issued. Date totals are retrospective. No training or threshold fitting was used. Seven calendar dates represent six field encounters, with September 18 and 19 sharing one. The CSV omits each field from fixed decisions and retains unanswered denominators.

The three readings share the calls, candidate list and recording conditions. Agreement does not verify physical identity. Independently assigned sources would be needed for that test.

Credit NOAA Pacific Islands Fisheries Science Center, HICEAS 2017, and @Tenischev's [#3137 derived measurements](https://github.com/Tenischev/whales2human/tree/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called). Codex used the [shared score loader](id-bandcopy-agree3137.py), verified every original near choice and checked daily volumes. Supply the directory containing near.csv, second-near.csv and far.csv. Optional directory arguments locate the frozen query and catalogue CSVs, then the score loader. Both default to adjacent files. Requires Python and NumPy with sliding_window_view.

```sh
python3 -IB experiments/id-masterpeak-agree3137.py /path/to/derived-tables
```
