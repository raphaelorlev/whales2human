"""Programmatically generate theories/current/coda-profile-transfer-cross-ocean.md from results.json.

Standard library only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def f6(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.6f}"


def fpct(v: float | None) -> str:
    return "n/a" if v is None else f"{v:+.1f}%"


def fci(pair: list[float | None]) -> str:
    if pair[0] is None or pair[1] is None:
        return "n/a"
    return f"[{pair[0]:+.6f}, {pair[1]:+.6f}]"


def render(data: dict[str, Any]) -> str:
    s = data["subsets"]
    c80 = s["S782M_CLEAN_CONF80"]
    all_clean = s["S782M_ALL_CLEAN"]
    x_dial = s["S782M_CROSS_DIALECT"]
    s01 = s["S01_ALL"]
    x_clan = s["S01_CROSS_CLAN"]

    plan_sha = data["plan_commit"]
    plan_short = plan_sha[:9]
    s782m_sha = data["inputs"]["S782M_sha256"]
    s01_sha = data["inputs"]["S01_sha256"]
    overall = data["overall_verdict"]

    order = [
        ("S782M_CLEAN_CONF80", "S782M clean, `codamax >= 0.80` (LODO)"),
        ("S782M_ALL_CLEAN", "S782M all `clean` (LODO)"),
        ("S782M_CROSS_DIALECT", "S782M `clean`, `BAL <-> HEL` (LODO + cross-region)"),
        ("S01_ALL", "S01 non-noise `CodaType` (LODO)"),
        ("S01_CROSS_CLAN", "S01 non-noise, `EC1 <-> EC2` (LODO + cross-clan)"),
    ]

    table_rows = []
    for key, desc in order:
        d = s[key]
        m = d["loss_mae_equal_date"]
        g = d["paired_gain"]
        ci = d["date_bootstrap_ci95"]
        pn = d["permutation_null"]
        table_rows.append(
            f"| `{key}` ({desc}) | {d['eligible_cells']} / {d['eligible_dates']} | "
            f"{f6(m['exact_form'])} | {f6(m['count_only'])} | {f6(m['zero'])} | "
            f"{fpct(g['pct_reduction_vs_count'])} / {fpct(g['pct_reduction_vs_zero'])} | "
            f"{fci(ci['count_only_minus_exact'])} | "
            f"{pn['p_null']:.4f} ({pn['exceed_count_vs_count']}/{pn['draws']}; null mean {pn['perm_gain_vs_count_mean']:+.4f}) | "
            f"**{d['verdict']}** |"
        )

    ph = data["posthoc"]
    interp = ph["interpretation_verdict"]
    circ_ds = ph["circularity_random_centroids"]["datasets"]
    dshuf_ds = ph["day_shuffle_exploratory"]["datasets"]
    ec1 = ph["ec1_donor_size_subsampling"]
    ec1_full = ec1["full_ec1_lodo_on_same_targets"]
    ec1_sub = ec1["subsampled_ec1_matched_to_ec2"]

    circ_rows = []
    for ds_key, ds_label in (
        ("S782M_CLEAN_CONF80", "`S782M_CLEAN_CONF80`"),
        ("S01_ALL", "`S01_ALL`"),
    ):
        for mode_key, mode_label in (
            ("real_codas", "Real codas + random centroids"),
            ("typeless_shuffled_icis", "Typeless shuffled-ICI codas + random centroids"),
        ):
            c = circ_ds[ds_key][mode_key]
            circ_rows.append(
                f"| {ds_label} | {mode_label} | {c['trials']} | "
                f"{f6(c['mae_exact_mean'])} vs {f6(c['mae_count_only_mean'])} | "
                f"{fpct(c['pct_reduction_vs_count_mean'])} ([{c['pct_reduction_vs_count_min']:+.1f}%, {c['pct_reduction_vs_count_max']:+.1f}%]) | "
                f"{fpct(c['pct_reduction_vs_zero_mean'])} | "
                f"`{c['p_null_max']:.4f}` ({c['n_p_null_eq_0005']}/{c['trials']} at `0.0050`) | "
                f"{c['n_pass_5pct_and_p005']}/{c['trials']} |"
            )

    day_rows = []
    for ds_key, ds_label in (
        ("S782M_CLEAN_CONF80", "`S782M_CLEAN_CONF80`"),
        ("S01_ALL", "`S01_ALL`"),
    ):
        dv = dshuf_ds[ds_key]
        day_rows.append(
            f"| {ds_label} | {f6(dv['true_days_mae_exact'])} | "
            f"{f6(dv['shuffled_days_mae_exact_mean'])} ([{f6(dv['shuffled_days_mae_exact_min'])}, {f6(dv['shuffled_days_mae_exact_max'])}]) | "
            f"{dv['diff_true_minus_shuffled_mean']:+.6f} | "
            f"{dv['n_shuffled_ge_true']}/{dv['draws']} | `{dv['p_day_variation']:.4f}` |"
        )

    lines = [
        "# Cross-ocean replication and permutation-null audit of within-coda log-ICI profile transfer",
        "",
        f"Interpretation verdict: **`{interp}`** (frozen pre-registered rule met numerically: `overall_verdict = {overall}`, "
        "but post-hoc random-centroid and typeless-coda circularity controls added after scoring pass the same rule in 20/20 trials each, so the frozen `SUPPORTED` label does not separate whale structure from the way the labels are made; parent [T-2018](coda-profile-transfer.md) also uses interval-derived forms, and these controls were not run there). "
        "This is a reanalysis of familiar, previously examined catalogues (`S782M` and `S01`), not an independent biological replication on new recordings and not evidence of caller intent, listener response, or communication rules.",
        "",
        f"Follow-up to [T-2018](coda-profile-transfer.md) · @lebedevilya with Antigravity · 2026-12-25 (post-hoc controls added 2026-12-26) · "
        f"[plan](../../experiments/coda-profile-transfer-cross-ocean/plan.md), frozen in `{plan_sha}` (`{plan_short}`) · "
        "[scorer](../../experiments/coda-profile-transfer-cross-ocean/score.py) · "
        "[independent check](../../experiments/coda-profile-transfer-cross-ocean/check.py) · "
        "[results](../../experiments/coda-profile-transfer-cross-ocean/results.json) · "
        "[replay](../../experiments/README.md#cross-ocean-within-coda-profile-transfer).",
        "",
        "## Summary across pre-registered subsets (frozen plan)",
        "",
        "Using T-2018's exact within-coda log-ICI OLS slope (`b`, invariant to uniform tempo scaling), duplicate ICI collapse within `(date, group, form, nclicks)`, equal-date MAE, 10,000-draw date bootstrap (seed `52052`), and a 199-draw within-`(date, nclicks)` form-label permutation null (seed `52053`):",
        "",
        "| Subset | Cells / Dates | Exact-form MAE | Count-only MAE | Zero MAE | Reduction vs count / zero | 95% date-bootstrap CI (count - exact) | Permutation `p_null` | Frozen rule verdict |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |",
        *table_rows,
        "",
        "## Post-hoc control suite (added after scoring)",
        "",
        "The three controls below were **added after scoring** in response to scientific review without altering the frozen `plan.md` or any primary numbers above. They overturn the naive biological reading of the frozen `SUPPORTED` rule, identify a genuine exploratory day-to-day variation signal within forms, and explain the `S01_CROSS_CLAN` failure.",
        "",
        "### 1. Random-centroid and typeless-coda circularity control (20 trials, added after scoring)",
        "",
        "For each click count `n`, we pick random codas equal in number to the catalogue's form count for that `n`, assign every coda to its nearest centroid in relative-ICI Euclidean space, and run the exact same `exact_form` vs `count_only` LODO MAE reduction and 199-draw within-`(date, nclicks)` permutation check. We run this both on real codas (seed `52060`) and on **typeless shuffled-interval codas** where each ICI column is independently permuted across codas of the same `nclicks` (seed `52062`), destroying all real coda types:",
        "",
        "| Dataset | Synthetic control | Trials | Mean MAE (exact vs count) | Reduction vs count (mean [min, max]) | Mean reduction vs zero | Max `p_null` (199 perms) | Pass 5% & `p <= 0.05` |",
        "| --- | --- | ---: | --- | --- | ---: | --- | ---: |",
        *circ_rows,
        "",
        "Even completely **typeless** codas with randomly placed centroids achieve ~47–63% LODO MAE reduction and `p_null = 0.0050` on every single trial (20/20 in both `S782M_CLEAN_CONF80` and `S01_ALL`). Nearest-centroid labels group codas of similar shape, and the log-ICI slope `b` is computed from that same shape, so such labels can forecast `b` on another day without any real coda types. The catalogue labels are also derived from the intervals. A pass therefore fits both whale-specific forms and grouping by shape alone, which makes the biological interpretation ambiguous.",
        "",
        "**These trials show that the rule can pass on shuffled data, not that it must pass for every interval-derived partition.** In [review of #3182](https://github.com/DenisSergeevitch/whales2human/pull/3182) the maintainer labelled `S01` codas by the parity of `floor(10000 × first gap / sum of gaps)` and, with the same held-date scoring, got MAE `0.100794` vs `0.101614` across 706 cells, short of the required 5% improvement (reported there, not rerun here). The catalogue's own interval-derived labels also fail in `S01_CROSS_CLAN`.",
        "",
        "### 2. Day-shuffle exploratory control (200 draws, added after scoring)",
        "",
        "To test whether codas of the same catalogue form vary from day to day beyond chance, we deal the codas of each `(form, nclicks)` anew across the `(date, group)` cells of that form (200 draws, seed `52061`, preserving exact cells and cell sizes) and compare `True days` LODO `exact_form` MAE against `Shuffled days` MAE:",
        "",
        "| Dataset | True days MAE | Shuffled days MAE (mean [min, max]) | True - Shuffled | Shuffled `>=` True | Empirical `p` |",
        "| --- | ---: | --- | ---: | ---: | ---: |",
        *day_rows,
        "",
        f"In both catalogues, true-day LODO error (`{f6(dshuf_ds['S782M_CLEAN_CONF80']['true_days_mae_exact'])}` in `S782M_CLEAN_CONF80`, `{f6(dshuf_ds['S01_ALL']['true_days_mae_exact'])}` in `S01_ALL`) is strictly larger than every single one of 200 day-shuffled draws (`{f6(dshuf_ds['S782M_CLEAN_CONF80']['shuffled_days_mae_exact_mean'])}` and `{f6(dshuf_ds['S01_ALL']['shuffled_days_mae_exact_mean'])}`, `0/200`, `p = 0.0050`). This is an **exploratory positive finding** (added after scoring): codas assigned to the same form are more similar within the same recording day than across different days, so within-form day-to-day variation exceeds chance.",
        "",
        "### 3. EC1 donor-size subsampling control (300 draws, added after scoring)",
        "",
        f"In `S01_CROSS_CLAN`, {ec1['ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days']}/{ec1['ec1_target_cells']} `EC1` target cells are predicted from only 2–6 `EC2` donor codas across 2–3 donor days. On those exact same {ec1['ec1_target_cells']} `EC1` target cells, full within-`EC1` LODO achieves `exact_form` MAE `{f6(ec1_full['mae_exact'])}` vs `{f6(ec1_full['mae_count_only'])}` count-only ({fpct(ec1_full['pct_reduction_vs_count'])}) and `{f6(ec1_full['mae_zero'])}` zero ({fpct(ec1_full['pct_reduction_vs_zero'])}). When we subsample donors **within `EC1` itself** (300 draws, seed `52063`) to match `EC2`'s exact donor-day counts and codas-per-day per `(form, nclicks)`:",
        "",
        f"- Mean subsampled within-`EC1` MAE is `{f6(ec1_sub['mae_exact_mean'])}` vs `{f6(ec1_sub['mae_count_only_mean'])}` count-only ({fpct(ec1_sub['pct_reduction_vs_count_mean'])}) and `{f6(ec1_sub['mae_zero_mean'])}` zero ({fpct(ec1_sub['pct_reduction_vs_zero_mean'])}).",
        f"- The frozen 5% rule (`>= 5%` reduction vs both `count_only` and `zero`) passes in only **{ec1_sub['n_pass_5pct_both']}/{ec1['draws']} ({ec1_sub['pass_rate_5pct_both_pct']:.1f}%)** of within-`EC1` draws ({ec1_sub['n_pass_5pct_vs_count']}/{ec1['draws']} vs count-only, {ec1_sub['n_pass_5pct_vs_zero']}/{ec1['draws']} vs zero).",
        "- Thus, the `S01_CROSS_CLAN` `FAILED_NULL` result is primarily a **low donor-power** artifact driven by tiny `EC2` donor samples rather than proven cross-clan non-transfer.",
        "",
        "## Key findings (frozen primary audit + post-hoc interpretation)",
        "",
        "1. **Frozen primary rule met numerically in both catalogues, but the circularity controls pass too, so the interpretation is `CANNOT_TELL`.**",
        f"   - **`S782M_CLEAN_CONF80`** ({c80['load_counts']['valid_vectors']} unique vectors from {c80['load_counts']['rows']} rows after excluding {c80['load_counts']['excluded_contam']} contaminated, {c80['load_counts']['excluded_conf80']} with `codamax < 0.80`, {c80['load_counts'].get('bad_intervals', 0)} bad-interval, and {c80['load_counts']['collapsed_repeat']} duplicate vectors): across {c80['eligible_cells']} cells on {c80['eligible_dates']} dates ({c80['eligible_years']} years), `exact_form` equal-date MAE is **{f6(c80['loss_mae_equal_date']['exact_form'])}** vs **{f6(c80['loss_mae_equal_date']['count_only'])}** (`count_only`, {fpct(c80['paired_gain']['pct_reduction_vs_count'])}) and **{f6(c80['loss_mae_equal_date']['zero'])}** (`zero`, {fpct(c80['paired_gain']['pct_reduction_vs_zero'])}). Date-bootstrap 95% CIs are {fci(c80['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(c80['date_bootstrap_ci95']['zero_minus_exact'])} vs zero. Exact-form wins {c80['paired_cell_wins']['vs_count_only']['exact_wins']}/{c80['eligible_cells']} cells vs count-only and {c80['paired_cell_wins']['vs_zero']['exact_wins']}/{c80['eligible_cells']} vs zero, passes all {c80['omissions']['year']['n_omissions']} year and {c80['omissions']['date']['n_omissions']} date omissions (min gain vs count-only {f6(c80['omissions']['year']['min_gain_vs_count'])}), and beats all 199 within-`(date, nclicks)` permutations (`p_null = {c80['permutation_null']['p_null']:.4f}`). However, the post-hoc random-centroid circularity control reproduces comparable reductions even on typeless shuffled-ICI codas.",
        f"   - **`S01_ALL`** ({s01['load_counts']['valid_vectors']} unique vectors from {s01['load_counts']['rows']} rows after excluding {s01['load_counts']['excluded_noise']} `-NOISE` rows and {s01['load_counts']['collapsed_repeat']} duplicate vectors, with mixed `dd/mm/yyyy` and `dd-mm-yyyy` dates parsed): across {s01['eligible_cells']} cells on {s01['eligible_dates']} dates ({s01['eligible_years']} years), `exact_form` equal-date MAE is **{f6(s01['loss_mae_equal_date']['exact_form'])}** vs **{f6(s01['loss_mae_equal_date']['count_only'])}** (`count_only`, {fpct(s01['paired_gain']['pct_reduction_vs_count'])}) and **{f6(s01['loss_mae_equal_date']['zero'])}** (`zero`, {fpct(s01['paired_gain']['pct_reduction_vs_zero'])}). Date-bootstrap 95% CIs are {fci(s01['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(s01['date_bootstrap_ci95']['zero_minus_exact'])} vs zero. Exact-form wins {s01['paired_cell_wins']['vs_count_only']['exact_wins']}/{s01['eligible_cells']} cells vs count-only, has sign agreement {s01['sign_agreement']['exact_form']*100:.1f}% vs {s01['sign_agreement']['count_only']*100:.1f}%, passes all {s01['omissions']['year']['n_omissions']} year and {s01['omissions']['date']['n_omissions']} date omissions, and beats all 199 permutations (`p_null = {s01['permutation_null']['p_null']:.4f}`). Again, typeless shuffled-ICI codas with random centroids pass the same rule on 20/20 trials.",
        "",
        "2. **Label-quality audit (`S782M_CLEAN_CONF80` vs `S782M_ALL_CLEAN`).**",
        f"   - Retaining lower-confidence clean rows (`codamax < 0.80`) increases coverage from {c80['eligible_cells']} to {all_clean['eligible_cells']} cells ({c80['eligible_dates']} to {all_clean['eligible_dates']} dates) while slightly degrading `exact_form` MAE from {f6(c80['loss_mae_equal_date']['exact_form'])} to {f6(all_clean['loss_mae_equal_date']['exact_form'])} and reducing the relative gain over `count_only` from {fpct(c80['paired_gain']['pct_reduction_vs_count'])} to {fpct(all_clean['paired_gain']['pct_reduction_vs_count'])}. Both meet the frozen rule numerically (`p_null = {all_clean['permutation_null']['p_null']:.4f}`), consistent with higher-confidence cluster assignments lying closer to their cluster centroids.",
        "",
        "3. **Cross-group splits (`S782M_CROSS_DIALECT` vs `S01_CROSS_CLAN`).**",
        f"   - **`S782M_CROSS_DIALECT` (`BAL <-> HEL`):** Across {x_dial['eligible_cells']} cells on {x_dial['eligible_dates']} dates, predicting Balearic from Hellenic donors (and vice versa, with same-date exclusion) achieves `exact_form` MAE **{f6(x_dial['loss_mae_equal_date']['exact_form'])}** vs **{f6(x_dial['loss_mae_equal_date']['count_only'])}** ({fpct(x_dial['paired_gain']['pct_reduction_vs_count'])}) and **{f6(x_dial['loss_mae_equal_date']['zero'])}** ({fpct(x_dial['paired_gain']['pct_reduction_vs_zero'])}), `p_null = {x_dial['permutation_null']['p_null']:.4f}`. Both directions gain: `BAL` targets ({x_dial['group_breakdown']['BAL']['eligible_cells']} cells, {x_dial['group_breakdown']['BAL']['eligible_dates']} dates) gain {f6(x_dial['group_breakdown']['BAL']['gain_vs_count'])} vs count-only; `HEL` targets ({x_dial['group_breakdown']['HEL']['eligible_cells']} cells, {x_dial['group_breakdown']['HEL']['eligible_dates']} dates) gain {f6(x_dial['group_breakdown']['HEL']['gain_vs_count'])}.",
        f"   - **`S01_CROSS_CLAN` (`EC1 <-> EC2`):** **`FAILED_NULL`**. Across {x_clan['eligible_cells']} cells on {x_clan['eligible_dates']} dates, `exact_form` MAE (**{f6(x_clan['loss_mae_equal_date']['exact_form'])}**) is *worse* than both `count_only` (**{f6(x_clan['loss_mae_equal_date']['count_only'])}**, {fpct(x_clan['paired_gain']['pct_reduction_vs_count'])}) and `zero` (**{f6(x_clan['loss_mae_equal_date']['zero'])}**, {fpct(x_clan['paired_gain']['pct_reduction_vs_zero'])}), with 95% CIs {fci(x_clan['date_bootstrap_ci95']['count_only_minus_exact'])} vs count-only and {fci(x_clan['date_bootstrap_ci95']['zero_minus_exact'])} vs zero, and `p_null = {x_clan['permutation_null']['p_null']:.4f}` ({x_clan['permutation_null']['exceed_count_vs_count']}/{x_clan['permutation_null']['draws']} permutations beat or matched observed). Breakdown shows an asymmetry: predicting `EC1` from `EC2` ({x_clan['group_breakdown']['EC1']['eligible_cells']} cells across {x_clan['group_breakdown']['EC1']['eligible_dates']} dates, drawn from only 6 `EC2` donor dates) loses against both baselines (`gain_vs_count = {x_clan['group_breakdown']['EC1']['gain_vs_count']:+.6f}`, `gain_vs_zero = {x_clan['group_breakdown']['EC1']['gain_vs_zero']:+.6f}`), while predicting `EC2` from `EC1` ({x_clan['group_breakdown']['EC2']['eligible_cells']} cells across {x_clan['group_breakdown']['EC2']['eligible_dates']} dates) beats `count_only` ({x_clan['group_breakdown']['EC2']['gain_vs_count']:+.6f}) but still loses to `zero` ({x_clan['group_breakdown']['EC2']['gain_vs_zero']:+.6f}). As shown by the post-hoc `EC1` donor-size subsampling control above, this failure is primarily explained by low donor power (`{ec1['ec1_cells_with_small_ec2_donors_2to6_codas_2to3_days']}/{ec1['ec1_target_cells']}` `EC1` cells have only 2–6 `EC2` donor codas on 2–3 days; matching that sample size within `EC1` passes the 5% rule in only `{ec1_sub['pass_rate_5pct_both_pct']:.1f}%` of draws).",
        "",
        "4. **Why the permutation null alone was insufficient.**",
        f"   - Under within-`(date, nclicks)` form-label permutation, the mean null `gain_vs_count` is positive in `S782M_CLEAN_CONF80` ({c80['permutation_null']['perm_gain_vs_count_mean']:+.6f}), `S782M_ALL_CLEAN` ({all_clean['permutation_null']['perm_gain_vs_count_mean']:+.6f}), `S782M_CROSS_DIALECT` ({x_dial['permutation_null']['perm_gain_vs_count_mean']:+.6f}), and `S01_ALL` ({s01['permutation_null']['perm_gain_vs_count_mean']:+.6f}) because equal-date averaging over the subset of donor dates where a form appears differs structurally from taking the median across all forms on all donor dates. Although observed gains beat all 199 permutations (`p_null = 0.0050`), random centroids on typeless codas *also* beat all 199 permutations (`p_null = 0.0050`) because permuting labels breaks the geometric link between centroid assignment and slope `b`, whereas any unpermuted ICI-space partition preserves it.",
        "",
        "## Limits and next test",
        "",
        "- **Circularity leaves the frozen transfer claim ambiguous (`CANNOT_TELL`).** Both `S782M` (`codatype`, model-based clustering of relative ICIs) and `S01` (`CodaType`, catalogue classification from relative click timing) derive form labels from the same inter-click intervals whose log-slope is scored. The post-hoc random-centroid labels passed on real and on typeless shuffled-ICI codas in 20/20 trials each, so a pass alone cannot show whale-specific form structure. Not every interval-derived partition passes (see the parity labels above and `S01_CROSS_CLAN`). Parent [T-2018](coda-profile-transfer.md) also uses interval-derived forms; these controls were not run there.",
        "- **Low donor power in `S01_CROSS_CLAN`.** With only 6 `EC2` dates (and 2–6 donor codas on 2–3 days for 189/256 `EC1` target cells), even within-`EC1` prediction fails the 5% rule in most subsampled draws, so `S01_CROSS_CLAN` cannot distinguish cross-clan non-transfer from sparse-donor noise.",
        "- **Exploratory day-to-day variation and next test.** The post-hoc day-shuffle control shows genuine day-to-day variation in slope `b` within a catalogue form (`p = 0.0050` in both catalogues). Testing whether that variation reflects caller identity, social context, or recording conditions — or testing profile transfer non-circularly — requires new recordings with independent non-acoustic labels (e.g., caller-grouped longitudinal sequences or contextual/behavioral tags) fixed independently of the scored intervals.",
        "",
        "## Data",
        "",
        f"- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, OSF CC BY-SA 4.0), SHA-256 `{s782m_sha}`.",
        f"- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, Project CETI / DSWP), SHA-256 `{s01_sha}`.",
        "- No source rows or coordinates are included; only code and aggregate summary JSON are published.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Render cross-ocean T-2018 report from results.json.")
    ap.add_argument("--results", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    data = json.loads(args.results.read_text(encoding="utf-8"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(render(data), encoding="utf-8")
    print(f"Rendered {args.out}")


if __name__ == "__main__":
    main()
