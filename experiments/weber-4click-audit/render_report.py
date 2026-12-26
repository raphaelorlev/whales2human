#!/usr/bin/env python3
"""Programmatically render theories/current/weber-4click-audit.md from results.json.

Standard-library only (Python 3.11+).
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES_PATH = Path(__file__).with_name("results.json")
OUT_PATH = ROOT / "theories" / "current" / "weber-4click-audit.md"

LABELS = [
    ("S02_NC4_ALL", "**`S02_NC4_ALL`** (primary, all 7 clans)"),
    ("S02_NC4_NON_REG", "**`S02_NC4_NON_REG`** (6 non-`REG` clans)"),
    ("S02_NC4_MIN8", "`S02_NC4_MIN8` (`n >= 8`, `T-1843` cutoff)"),
    ("S02_NC4_UNEVEN", "`S02_NC4_UNEVEN` (`ratio >= 1.3`)"),
    ("S02_NC4_EVEN", "`S02_NC4_EVEN` (`ratio < 1.3`)"),
    ("S02_NC4_REG", "`S02_NC4_REG` (Regular)"),
    ("S02_NC4_FP", "`S02_NC4_FP` (Four-Plus)"),
    ("S02_NC4_PALI", "`S02_NC4_PALI` (Palindrome)"),
    ("S02_NC4_PO", "`S02_NC4_PO` (Plus-One)"),
    ("S02_NC4_RI", "`S02_NC4_RI` (Rapid Increasing)"),
    ("S02_NC4_SH", "`S02_NC4_SH` (Short)"),
    ("S02_NC4_SI", "`S02_NC4_SI` (Slow Increasing)"),
    ("S19A_FOCAL_NC4", "`S19A_FOCAL_NC4` (`Focal == 1`, 4-click, `< 5` dates)"),
    ("S19A_FOCAL_NC5_10", "`S19A_FOCAL_NC5_10` (`Focal == 1`, 5–10 clicks)"),
    ("S19A_FOCAL_ALL_4_10", "`S19A_FOCAL_ALL_4_10` (`Focal == 1`, 4–10 clicks)"),
    ("S19A_FOCAL_NC4_DROPBOTH", "`S19A_FOCAL_NC4_DROPBOTH` (drop-both sensitivity)"),
    ("S19A_FOCAL_NC5_10_DROPBOTH", "`S19A_FOCAL_NC5_10_DROPBOTH` (drop-both sensitivity)"),
    ("S19A_FOCAL_ALL_4_10_DROPBOTH", "`S19A_FOCAL_ALL_4_10_DROPBOTH` (drop-both sensitivity)"),
]


def fmt_ci(v: dict) -> str:
    if v["ci95"] is None:
        return f"`{v['delta_nll']:+.5f}` *(underpowered, `< 5` dates)*"
    return f"`{v['delta_nll']:+.5f} [{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}]`"


def fmt_row(key: str, label: str, v: dict | None, bold_delta: bool = False) -> str:
    if v is None:
        return f"| {label} | — | — | — | — | — | — | — | — | — | — | — | — |"
    d_str = fmt_ci(v)
    if bold_delta:
        d_str = f"**{d_str}**"
    pb = f"`{v['pos_beta_uneven']:+.4f}`" if v["pos_beta_uneven"] is not None else "—"
    return (
        f"| {label} | {v['n_dates']} | {v['n_groups']} | {v['n_calls']:,} | {v['n_gaps']:,} | "
        f"{v['nll_ms']:.5f} | {v['nll_pct']:.5f} | {v['nll_fit']:.5f} | {d_str} | "
        f"`{v['eq_date_delta_nll']:+.5f}` (`{v['dates_fav_ms']}/{v['n_dates']}`) | "
        f"`{v['median_beta_fit']:+.4f}` | `{v['median_rms_ms']:.2f} / {v['median_mad_ms']:.2f} ms` | {pb} |"
    )


def main() -> int:
    data = json.loads(RES_PATH.read_text(encoding="utf-8"))
    subs = data["subsets"]
    st_s02 = data["load_stats"]["S02_NC4"]
    st_s19 = data["load_stats"]["S19A_FOCAL"]
    st_s19_db = data["load_stats"]["S19A_FOCAL_DROPBOTH"]

    s_all = subs["S02_NC4_ALL"]
    s_nr = subs["S02_NC4_NON_REG"]
    s_m8 = subs["S02_NC4_MIN8"]
    s_ev = subs["S02_NC4_EVEN"]
    s_un = subs["S02_NC4_UNEVEN"]
    s_pali = subs["S02_NC4_PALI"]
    s_reg = subs["S02_NC4_REG"]
    d4 = subs["S19A_FOCAL_NC4"]
    d5 = subs["S19A_FOCAL_NC5_10"]
    dall = subs["S19A_FOCAL_ALL_4_10"]
    d5_db = subs["S19A_FOCAL_NC5_10_DROPBOTH"]
    dall_db = subs["S19A_FOCAL_ALL_4_10_DROPBOTH"]

    table_lines = [
        "| Subset | Dates | Groups | Calls | Gaps | `NLL(M_ms)` | `NLL(M_pct)` | `NLL(M_fit)` | `delta_nll` (`pct - ms`) [95% CI] | Equal-date `delta_nll` (dates `> 0`) | LODO `beta_fit` | Median RMS / MAD | Uneven `pos_beta` |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |",
    ]
    for key, label in LABELS:
        table_lines.append(fmt_row(key, label, subs[key], bold_delta=key in ("S02_NC4_ALL", "S02_NC4_NON_REG")))

    grid = data["timing_grid_sensitivity"]
    cols = [("As planned", {"ALL": s_all, "NON_REG": s_nr, "UNEVEN": s_un, "EVEN": s_ev})]
    cols += [(t, grid[k]["subsets"]) for k, t in (("WITHOUT_COARSE_ROWS", "Without coarse rows"), ("WITHOUT_JUN1992_APR1993", "Without June 1992–April 1993"))]
    g_ev = grid["WITHOUT_COARSE_ROWS"]["subsets"]["EVEN"]
    g_st = grid["WITHOUT_COARSE_ROWS"]["load_stats"]
    m_st = grid["WITHOUT_JUN1992_APR1993"]["load_stats"]
    grid_lines = [
        "| `delta_nll` [95% CI], calls / dates | " + " | ".join(t for t, _ in cols) + " |",
        "| --- | --- | --- | --- |",
    ]
    for key, label in (("ALL", "All 7 clans"), ("NON_REG", "Without Regular"), ("UNEVEN", "Uneven"), ("EVEN", "Even")):
        grid_lines.append(f"| {label} | " + " | ".join(f"{fmt_ci(s[key])}, {s[key]['n_calls']:,} / {s[key]['n_dates']}" for _, s in cols) + " |")

    md = f"""# Pacific 4-click codas replicate the Mediterranean fixed-ms advantage, carried by uneven 4-click rhythms (`T-2124` follow-up)

- **Status:** Pre-registered exploratory follow-up to [T-1427](weber.md), [T-1843](../failed/weber-all-clans.md), and [T-2124](weber-mediterranean.md) on untouched `S02` 4-click Pacific codas ([S02](../../SOURCES.md#s02-pacific-codas)) and `S19A` Dominica DTAG codas carrying the `Focal == 1` tag label ([S19A](../../SOURCES.md#s19a-retagged-deployment)). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Plan:** Pre-registered and frozen in [plan.md](../../experiments/weber-4click-audit/plan.md) (`{data['plan_commit']}`) before scoring.
- **Verdict:** **`{data['verdict']}`** (meets all pre-registered replication criteria on `S02` 4-click codas, with important rhythm-evenness and per-clan caveats detailed below).
- **Owner:** @lebedevilya with Antigravity · 2026-12-25.

## Question

In the Mediterranean catalogue (`S782M`, [T-2124](weber-mediterranean.md)), as-marked timing scatter favoured fixed milliseconds (`M_ms`) over fixed percentage (`M_pct`) on 4-click codas (`+0.34815 [+0.21694, +0.53688]`, `beta_fit = +0.3560`, or `+0.27097 [+0.19287, +0.35249]` without `2006-08-09`), whereas 5–10-click codas reversed to `-0.05795 [-0.13464, +0.02274]` (`beta_fit = +0.6019`). Because [T-1843](../failed/weber-all-clans.md) scored Pacific `S02` strictly on 5–10-click codas, all **4-click** `S02` codas across the 7 Pacific clans remained untouched. Here we test whether `T-2124`'s 4-click fixed-ms advantage (`delta_nll > +0.02`, 95% CI `> 0`, lower `beta_fit` than 5–10 clicks) replicates in `S02` 4-click codas and examine 4-click vs 5–10-click scaling in `S19A` Dominica codas labelled `Focal == 1` under the exact `T-2124` LODO Gaussian NLL framework.

## Result (`{data['verdict']}`)

1. **Untouched `S02` 4-click codas replicate `T-2124`'s fixed-ms advantage and lower `beta_fit`:**
   - Across all 7 Pacific clans (`S02_NC4_ALL`: `{s_all['n_dates']}` dates, `{s_all['n_groups']}` groups, `{s_all['n_calls']:,}` calls, `{s_all['n_gaps']:,}` gaps), fixed-ms beats fixed-% by **`delta_nll = {s_all['delta_nll']:+.5f} [{s_all['ci95'][0]:+.5f}, {s_all['ci95'][1]:+.5f}]`** (`{s_all['dates_fav_ms']}/{s_all['n_dates']}` dates, equal-date `{s_all['eq_date_delta_nll']:+.5f}`, LODO `beta_fit = {s_all['median_beta_fit']:+.4f}` vs `T-1843`'s 5–10-click `+0.422`).
   - Excluding Regular (`S02_NC4_NON_REG`: `{s_nr['n_dates']}` dates, `{s_nr['n_groups']}` groups, `{s_nr['n_calls']:,}` calls), fixed-ms still beats fixed-% by **`delta_nll = {s_nr['delta_nll']:+.5f} [{s_nr['ci95'][0]:+.5f}, {s_nr['ci95'][1]:+.5f}]`** (`{s_nr['dates_fav_ms']}/{s_nr['n_dates']}` dates) with **`beta_fit = {s_nr['median_beta_fit']:+.4f}`** — sharply below `T-1843`'s 5–10-click non-`REG` result (`delta_nll = +0.00201 [-0.09302, +0.10622]`, `beta_fit = +0.489`). Tightening the group threshold to `T-1843`'s `n >= 8` (`S02_NC4_MIN8`, `{s_m8['n_calls']:,}` calls) strengthens the advantage to `{s_m8['delta_nll']:+.5f} [{s_m8['ci95'][0]:+.5f}, {s_m8['ci95'][1]:+.5f}]` (`beta_fit = {s_m8['median_beta_fit']:+.4f}`).
2. **Crucial mechanistic caveat — uneven vs even 4-click split and within-clan heterogeneity:**
   - The Pacific 4-click fixed-ms advantage is carried by **uneven 4-click rhythms** (`S02_NC4_UNEVEN`, `ratio >= 1.3`, `{s_un['n_calls']:,}` calls: `{s_un['delta_nll']:+.5f} [{s_un['ci95'][0]:+.5f}, {s_un['ci95'][1]:+.5f}]`, `{s_un['dates_fav_ms']}/{s_un['n_dates']}` dates, `beta_fit = {s_un['median_beta_fit']:+.4f}`, uneven `pos_beta = {s_un['pos_beta_uneven']:+.4f}`).
   - **Even 4-click codas lean the other way, but this is not settled:** `S02_NC4_EVEN` (`ratio < 1.3`, `{s_ev['n_dates']}` dates, `{s_ev['n_groups']}` groups, `{s_ev['n_calls']:,}` calls) gives **`{s_ev['delta_nll']:+.5f} [{s_ev['ci95'][0]:+.5f}, {s_ev['ci95'][1]:+.5f}]`** (`{s_ev['dates_fav_ms']}/{s_ev['n_dates']}` dates, `beta_fit = {s_ev['median_beta_fit']:+.4f}`) as planned. That interval ends just below zero, and it crosses zero once the coarsely timed 1992–93 calls are left out: `{g_ev['delta_nll']:+.5f} [{g_ev['ci95'][0]:+.5f}, {g_ev['ci95'][1]:+.5f}]` ([timing-grid sensitivity](#timing-grid-sensitivity-added-after-scoring)).
   - **Within individual clans**, `S02_NC4_PALI` is the only non-`REG` clan whose 95% CI clears zero (`{s_pali['delta_nll']:+.5f} [{s_pali['ci95'][0]:+.5f}, {s_pali['ci95'][1]:+.5f}]`, `{s_pali['dates_fav_ms']}/{s_pali['n_dates']}` dates, `beta_fit = {s_pali['median_beta_fit']:+.4f}`); `REG` leans strongly fixed-ms (`{s_reg['delta_nll']:+.5f} [{s_reg['ci95'][0]:+.5f}, {s_reg['ci95'][1]:+.5f}]`, `{s_reg['dates_fav_ms']}/{s_reg['n_dates']}` dates) while `FP`, `SH`, `SI`, `RI`, and `PO` all span zero individually. The pooled `S02_NC4_NON_REG` gain (`{s_nr['delta_nll']:+.5f}`) exceeds every individual non-`REG` clan because pooling wide-ratio uneven 4-click rhythms across clans widens the predicted-gap dynamic range, where `M_pct` heavily penalizes residuals on short gaps (mirroring Mediterranean `3+1` codas in `T-2124`).
3. **Dominica DTAG codas labelled `Focal == 1` (`S19A`):**
   - `Focal` is a label in the tag table. The flag alone cannot establish that one whale made every call: `{st_s19_db['drop_cross_tag_both']}` flagged rows match a flagged row on another tag within 2 ms. The frozen plan calls these rows single-caller.
   - `S19A_FOCAL_NC4` is underpowered (`{d4['n_dates']}` dates, `{d4['n_groups']}` groups, `{d4['n_calls']}` calls; descriptive point estimate `{d4['delta_nll']:+.5f}`, `{d4['dates_fav_ms']}/{d4['n_dates']}` dates, `beta_fit = {d4['median_beta_fit']:+.4f}`, identical under `DROPBOTH`), so `S19A` cannot independently confirm or refute a 4-click vs 5–10-click contrast.
   - Powered `S19A_FOCAL_NC5_10` (`{d5['n_dates']}` dates, `{d5['n_groups']}` groups, `{d5['n_calls']:,}` calls) shows a modest, non-significant fixed-ms lean (`{d5['delta_nll']:+.5f} [{d5['ci95'][0]:+.5f}, {d5['ci95'][1]:+.5f}]`, `{d5['dates_fav_ms']}/{d5['n_dates']}` dates, `beta_fit = {d5['median_beta_fit']:+.4f}`, median RMS `{d5['median_rms_ms']:.2f} ms`, MAD `{d5['median_mad_ms']:.2f} ms`, uneven `pos_beta = {d5['pos_beta_uneven']:+.4f}`), consistent with `S19A_FOCAL_ALL_4_10` (`{dall['delta_nll']:+.5f} [{dall['ci95'][0]:+.5f}, {dall['ci95'][1]:+.5f}]`) and virtually unchanged when dropping both rows of all cross-tag `<= 2 ms` duplicate pairs (`S19A_FOCAL_NC5_10_DROPBOTH`: `{d5_db['delta_nll']:+.5f} [{d5_db['ci95'][0]:+.5f}, {d5_db['ci95'][1]:+.5f}]`; `S19A_FOCAL_ALL_4_10_DROPBOTH`: `{dall_db['delta_nll']:+.5f} [{dall_db['ci95'][0]:+.5f}, {dall_db['ci95'][1]:+.5f}]`).

{chr(10).join(table_lines)}

## Timing-grid sensitivity (added after scoring)

On dates from June 1992 to April 1993, `{g_st['drop_timing_grid']:,}` `S02` rows have gaps in steps of 12.5 ms rounded to 5 ms, `{g_st['drop_timing_grid_nc4']}` of them 4-click. @sergey-nechaev found this (draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)), and the maintainer asked for the check in review. The same scorer runs on the table without:

- **Coarse rows:** dated 1 June 1992 to 30 April 1993, with every positive gap within 0.051 ms of a multiple of 5 ms.
- **All rows of those months:** `{m_st['drop_timing_grid']:,}` rows, `{m_st['drop_timing_grid_nc4']}` of them 4-click.

Rows are removed before the other filters. Duplicates, groups and the even/uneven split are then worked out again.

{chr(10).join(grid_lines)}

The planned verdict does not depend on these rows: both exclusions keep the fixed-ms advantage overall, without Regular and in uneven calls. The even result is a lean toward fixed-% whose interval crosses zero under both.

## Limits & Interpretation

- **Row hygiene:**
  - `S02` 4-click: `{st_s02['total_rows']:,}` total rows → `{st_s02['eligible_calls']:,}` eligible 4-click calls (`{st_s02['drop_not_nc4']:,}` non-4-click, `{st_s02['drop_bad_type']}` missing type, `{st_s02['drop_bad_clan']}` missing clan, `{st_s02['drop_dup']}` `<= 2 ms` duplicates, `{st_s02['drop_bad_date']}` bad date, `{st_s02['drop_bad_gap']}` short/bad gap) → `{st_s02['kept_calls']:,}` calls in `{st_s02['kept_groups']}` groups of `>= 5` calls (`{st_s02['small_group_calls']}` calls in smaller groups).
  - `S19A` (`Focal == 1` label, primary tag-day dedup): `{st_s19['total_rows']:,}` total rows → `{st_s19['eligible_calls']:,}` eligible calls (`{st_s19['drop_non_focal']:,}` non-focal, `{st_s19['drop_dup']}` tag-day `<= 2 ms` duplicates, `{st_s19['drop_nc_range']}` outside 4–10 clicks, `{st_s19['drop_bad_gap']}` short/bad gap) → `{st_s19['kept_calls']:,}` calls in `{st_s19['kept_groups']}` groups (`{st_s19['small_group_calls']}` in smaller groups). Under `DROPBOTH` sensitivity, `{st_s19_db['drop_cross_tag_both']}` cross-tag duplicate rows and `{st_s19_db['drop_within_tag_dup']}` within-tag duplicates are dropped (`{st_s19_db['kept_calls']:,}` calls in `{st_s19_db['kept_groups']}` groups).
- **Fitted power law still beats both extremes:** On `S02_NC4_ALL` (`{s_all['nll_fit']:.5f}` vs `{s_all['nll_ms']:.5f}` / `{s_all['nll_pct']:.5f}`, `beta_fit = {s_all['median_beta_fit']:+.4f}`) and `S02_NC4_NON_REG` (`{s_nr['nll_fit']:.5f}` vs `{s_nr['nll_ms']:.5f}` / `{s_nr['nll_pct']:.5f}`, `beta_fit = {s_nr['median_beta_fit']:+.4f}`), an intermediate sub-linear exponent (`~0.27`, uneven `pos_beta = {s_un['pos_beta_uneven']:+.4f}`) outperforms pure constant-ms and pure fixed-%.
- **As-marked catalogue scatter only:** Like `T-1427`, `T-1843`, and `T-2124`, these tables cannot separate biological timing noise from annotation/marking error or within-label subtype mixing (especially on short gaps of uneven 4-click codas) without sub-millisecond audio re-marking.
- **Next step:** Re-mark raw multi-sensor audio (Dominica/Mediterranean/Pacific) at sub-millisecond precision to test whether the uneven 4-click fixed-ms advantage (`beta_fit ~ 0.21–0.36`) reflects an additive click-marking floor on short gaps or genuine biological timing precision, and compare 4-click even vs uneven rhythms on fresh datasets with verified callers and `>= 10` dates of 4-click codas.

## Reproduce

Python 3.11+, standard library only. Obtain `pacific_coda_data.csv` ([S02](../../SOURCES.md#s02-pacific-codas)) and `dswp-2014-2016-retagged-maor-2025.csv` ([S19A](../../SOURCES.md#s19a-retagged-deployment)) separately.

```sh
python3 -I experiments/weber-4click-audit/score.py \\
  --s02 "$D/S02/pacific_coda_data.csv" \\
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \\
  --out experiments/weber-4click-audit/results.json

python3 -I experiments/weber-4click-audit/check.py \\
  --s02 "$D/S02/pacific_coda_data.csv" \\
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```
"""
    OUT_PATH.write_text(md, encoding="utf-8")
    print(f"Wrote {OUT_PATH.relative_to(ROOT)} ({len(md)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
