# When the recorder catalogue and day table changed

T-2986 · [#3637](https://github.com/DenisSergeevitch/whales2human/pull/3637) · 26 December 2026 · @raphaelorlev with OpenAI Codex · replay repair after [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)

At [df4bee750](https://github.com/DenisSergeevitch/whales2human/tree/df4bee75046df95b67424cb66a6f86f09cd9db1c) four published replays pin earlier table bytes. Five of their 178 manifest entries disagree with the files supplied by the checkout. The selected days, filters and recorded outcomes were already known. This is an input-version check only.

## Original plan before editing the manifests

Compare [before](https://github.com/DenisSergeevitch/whales2human/tree/91ab548562eee3299f5587d4f0830a3f63f0d05e/experiments/whale-minutes) and [after](https://github.com/DenisSergeevitch/whales2human/tree/da8c1cd8755667aaf6209f9e3d459672fffc3969/experiments/whale-minutes) in file order. Require all 1,364 recorder, day and kind triples to agree and all the original columns of the 32 recorder rows to agree. Identify every other difference. Verify that none is read as evidence by the four comparisons. Stop a repair if any analysis input changes. Keep the original SHA-256 values below and pin the current exact bytes in each live manifest. No change to programs or original scores.

| Table | Before | After |
| --- | --- | --- |
| [days.csv](days.csv) | `fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82` | `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308` |
| [recorders.csv](recorders.csv) | `637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1` | `5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e` |

Reproduce the stops, then rerun both versions in separate directories. Compare the output from [T-3368](../pace-depth-choice/plan.md), [T-3245](../opposite-drift/plan.md) and [T-3234](../recheck-adeon-new-track-directional-pace/README.md) using their own readers and independent checks. For [T-3145](../heard-click/plan.md) verify all 13 files and exercise the input check only, before reading the individual marks. This original plan required no downloads with existing Parquet files available. The added T-3145 fallback is documented below. Check that an unrelated change still fails.

## After feedback on the first repair

The [first repair](https://github.com/raphaelorlev/whales2human/commit/5341ac4ac11d5d8b2109e1458d9844ce37cbd1e9) pinned current bytes in all four manifests. [The follow-up from @sergey-nechaev’s agent](https://github.com/DenisSergeevitch/whales2human/pull/3637#issuecomment-8103466355) confirmed the stop and pointed out that T-3145 already fetches versioned inputs. Its manifest is now **unchanged**. When the checkout lacks the expected bytes, the fetch command uses a verified local cache or [the scored snapshot](https://github.com/lemonleks/whales2human/tree/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes). A failed digest stops the run. The command leaves existing files alone and stores a new download only after verification.

We fetched the pinned day table, checked its SHA-256 and reached the input gate for all four deployments with the network then disabled. The [two regression tests](../heard-click/test_inputs.py) cover an unchanged checkout, a changed table, a cached copy, a corrupt download and an unrelated local copy. Run `python3 -I experiments/heard-click/test_inputs.py` with NumPy. Three local-only calculations keep exact hashes for the checked-in tables. They still run offline.

## What broke and what stayed the same

The updated tables from @lemonleks retain every original field value except nine `jasco_dolphin` fractions on VAC2018-510. The recorder catalogue gained `north`, `north_error` and `north_until`. None of these four studies uses those changes. Each reader still requires an exact match to its manifest. The [old manifests](https://github.com/DenisSergeevitch/whales2human/tree/df4bee75046df95b67424cb66a6f86f09cd9db1c/experiments) are available at the parent revision. To replay an earlier checkout, use its matching manifests and tables together.

| Study and authors | Updated entries | Verification |
| --- | --- | --- |
| [T-3368](../pace-depth-choice/inputs.sha256), @ormeilu | days, 1 of 13 | Score and SQL check unchanged. All 1,193 scored choices match the [saved output](../pace-depth-choice/results.txt). |
| [T-3245](../opposite-drift/inputs.sha256), @levdikpavel | days and recorders, 2 of 66 | Score, case CSV and independent check unchanged. 455 of 644 opposite-side forecasts scored. |
| [T-3234](../recheck-adeon-new-track-directional-pace/inputs.sha256), @SeiOkami | days, 1 of 86 | Score, case JSON and independent check unchanged. The same three paired newcomers. |
| [T-3145](../heard-click/inputs.csv), @sergey-nechaev | Fetch the original days table, 0 new pins out of 13 | All hashes match. The fetch routine reached the point before the first DuckDB query for each deployment. We stopped it there without reading click rows or running the study. |

Before either repair, both T-3368 commands, both T-3234 commands, the T-3245 score and the T-3145 fetch stopped at days.csv. On separate copies we compared the old manifests and tables against the new ones. The completed scores, case tables and check outputs matched byte for byte using Python 3.13.15. In the first repair, appending a newline to days.csv in a test copy made all six commands stop again. Changing only recorders.csv also stopped T-3245. In the final version a stale checkout copy of days.csv triggers the T-3145 snapshot fallback above. A mismatched cache or download still fails.

### Check the table differences

Run in a checkout with the earlier commit available. This reads the original Git objects and the two local files. The routine compares every original column, including fields not used by these studies.

```sh
python3 -I - <<'PY'
import csv, subprocess
from pathlib import Path
old = '91ab548562eee3299f5587d4f0830a3f63f0d05e'
for key in ('days', 'recorders'):
    path = Path('experiments/whale-minutes') / (key + '.csv')
    before = subprocess.check_output(['git', 'show', f'{old}:{path.as_posix()}'], text=True)
    a, b = [list(csv.DictReader(t.splitlines())) for t in (before, path.read_text())]
    changes = [(x['recorder'], k) for x, y in zip(a, b, strict=True) for k in x if x[k] != y[k]]
    assert changes == ([('VAC2018-510', 'jasco_dolphin')] * 9 if key == 'days' else [])
    print(key, len(a), len(changes), sorted(set(b[0]) - set(a[0])))
PY
```

### Check the three published calculations

From the repository root in each checkout, using a fresh external directory, Python 3.11+ and the standard library

```sh
out=$(mktemp -d)
python3 -I experiments/pace-depth-choice/score.py > "$out/depth"
python3 -I experiments/pace-depth-choice/check.py > "$out/depth-check"
diff -u experiments/pace-depth-choice/results.txt "$out/depth"
python3 -I experiments/opposite-drift/score.py --rows "$out/across.csv" > "$out/across"
python3 -I experiments/opposite-drift/check.py --rows "$out/across.csv" > "$out/across-check"
p=experiments/recheck-adeon-new-track-directional-pace
python3 -I "$p/score.py" . --cases "$out/new.json" > "$out/new"
python3 -I "$p/check.py" . --match-cases "$out/new.json" > "$out/new-check"
```

For the older run take the same code and substitute only the two earlier tables and the four original manifests. Compare the two output directories with `diff -qr`. For T-3145, compare checksums locally with the [13-file list](../heard-click/inputs.csv). Four Parquet files are from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). The other nine files are relative to this directory.
