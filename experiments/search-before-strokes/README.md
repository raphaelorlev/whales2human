# Reproduce T-3252

[Result](../../theories/failed/search-before-strokes.md) · [PR #3252](https://github.com/DenisSergeevitch/whales2human/pull/3252)
· [Plan before scoring](https://github.com/ivan-magda/whales2human/commit/bc5e1b4b32424fc61c0036dcb17c0086cb57aca0)
· [Later challenges](challenge.md) · [Expected output](output.txt)

## Inputs and credit

All views of the same two tags off Norway, 29–30 August 2019, are one
exploratory group. No training or reserved sample. The [plan](plan.md)
pins the three source files by SHA-256. The readers check those bytes
before decoding. Use the entire two lists and interval table for those
tags, with movement coverage limited to the minute grids below.

| Tag | S160W first to last minute start, UTC | S429C alignment to 29 August midnight | S2648R code and positive RC intervals |
| --- | --- | ---: | ---: |
| sw19_241a | 29 Aug 08:33:51.2 to 30 Aug 07:58:51.2 | +30765.4 s | 29, 1465 |
| sw19_241b | 29 Aug 09:43:16.2 to 30 Aug 06:36:16.2 | +34995.4 s | 30, 1197 |

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques et al., supplement f35af43. The 3S-2019-OPS teams collected and annotated these deployments. Use listed click times with finite depth. No separate license identified. Link only.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim and colleagues, 2025, 0a36e4c. Use minute starts, tag, first depth, detected stroke count and baseline mask. The two affected tags in [#2964](../buzz-marks/) are elsewhere. No buzz flags or inferred states enter matching or scoring. Article CC BY 4.0, data link only.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Alec Burslem, Patrick Miller and Saana Isojunno, OSF g698z v1, CC BY 4.0. The 3S auditors marked the intervals. Use positive-duration RC intervals in each tag's own seconds. Add the same offset as for its click list. This uses the [pressure alignment](../../theories/current/pressure-time.md), without fitting to stroke counts.
- [#2612](../shared-effort/plan.md) by @alexalexalex333000-ctrl supplies the shared trains and [#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885) the break comparison. [#2648](../click-imprint/intervals.md) by @gulldan supplies the interval reader. No external code from a pull request is required.

## Commands

POSIX shell from the repository root, tested on Python 3.12.14. Use a fresh
directory outside the checkout. Skip downloads for files already available.
The only use of the R Markdown file is reading the public link on line 69.

```sh
D=$(mktemp -d)
python3.12 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install rdata==1.1.0 numpy==2.3.5 pandas==3.1.2 scipy==1.17.0 xarray==2026.12.0
repo=https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377
curl -fsSL "$repo/SpermWhaleCueRatesSuppPub1.Rmd" -o "$D/source.Rmd"
url=$(sed -n '69p' "$D/source.Rmd" | tr -d '"\r' | sed 's/dl=0/dl=1/')
curl -fsSL --retry 2 --max-filesize 420000000 "$url" -o "$D/clall.txt"
curl -fsSL --retry 2 https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata -o "$D/Supplementary_data.Rdata"
curl -fsSL --retry 2 'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' -o "$D/experiment_clean.RData"
E=experiments/search-before-strokes
"$P" -I "$E/score.py" "$D" "$D/detail.csv" > "$D/output.txt"
diff -u "$E/output.txt" "$D/output.txt"
"$P" -I "$E/check.py" "$D" "$D/detail.csv"
```

Expect a POSIXct/POSIXt warning from rdata. The parent reader requires
numeric seconds and consecutive 60 s steps. No manual calls. The CSV
path is optional and must be unused. Keep that file outside the checkout.
For a direct comparison to the original [published decisions](https://github.com/alexalexalex333000-ctrl/whales2human/blob/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/cases.csv)
also run the following. The checker verifies the CSV digest.

```sh
curl -fsSL https://raw.githubusercontent.com/alexalexalex333000-ctrl/whales2human/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/cases.csv -o "$D/original.csv"
"$P" -I "$E/check.py" "$D" "$D/detail.csv" "$D/original.csv"
```

## What to check

[score.py](score.py) should reproduce 26 comparisons, including all
original reference and forecast rows. In [output.txt](output.txt), the
final table lists each shared train and its original and rematched
changes D. A negative gain means subtracting one stroke hurt. A dash
is unmatched. The columns old_close_n and new_n count available breaks
passing the closer movement and primary search screens separately.
The detailed CSV uses 1-based mtab row positions, prefix b_ for a
control on the same B, mid for third-click status and diff_ for absolute
discrepancies. A start can qualify for several runs. The 1,743 candidates
count run–start combinations.

[check.py](check.py) shares #2612's extraction and train decisions
and #2648's primitive vector decoder. It scans raw intervals in tag
seconds and independently enumerates and ranks breaks. It compares
candidate counts, close movement counts, selected rows, annotation
flags and changes for both original and primary rules. Expect 12
matched cases, totals −21 and −27, and zero primary candidates passing
the closer movement screen.

A separate local scalar run also checked all 208 run–rule decisions,
including abstentions, and the assignment bounds. Its first diagnostic
export showed nominal labels for shifted controls in 19 cells. Exporting
the labels used for selection resolved the discrepancy. No choices or
scores changed. Codex ran both calculations for @ivan-magda. These are
checks on the same inputs. No new whale or verified arrival was added.
