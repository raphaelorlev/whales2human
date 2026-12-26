# When the recorder catalogue and day table changed

26 December 2026 · @raphaelorlev with OpenAI Codex · replay repair after [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158)

At [df4bee750](https://github.com/DenisSergeevitch/whales2human/tree/df4bee75046df95b67424cb66a6f86f09cd9db1c) four published replays pin earlier table bytes. Five of their 178 manifest entries disagree with the files supplied by the checkout. The selected days, filters and recorded outcomes were already known. This is an input-version check only.

## Plan before editing the manifests

Compare [before](https://github.com/DenisSergeevitch/whales2human/tree/91ab548562eee3299f5587d4f0830a3f63f0d05e/experiments/whale-minutes) and [after](https://github.com/DenisSergeevitch/whales2human/tree/da8c1cd8755667aaf6209f9e3d459672fffc3969/experiments/whale-minutes) in file order. Require all 1,364 recorder, day and kind triples to agree and all the original columns of the 32 recorder rows to agree. Identify every other difference. Verify that none is read as evidence by the four comparisons. Stop a repair if any analysis input changes. Keep the original SHA-256 values below and pin the current exact bytes in each live manifest. No change to programs or original scores.

| Table | Before | After |
| --- | --- | --- |
| [days.csv](days.csv) | `fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82` | `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308` |
| [recorders.csv](recorders.csv) | `637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1` | `5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e` |

Reproduce the stops, then rerun both versions in separate directories. Compare the output from [T-3368](../pace-depth-choice/plan.md), [T-3245](../opposite-drift/plan.md) and [T-3234](../recheck-adeon-new-track-directional-pace/README.md) using their own readers and independent checks. For [T-3145](../heard-click/plan.md) verify all 13 files and exercise the input check only, before reading the individual marks. No environmental downloads, new event scoring or reserved observations are needed. Check that an unrelated change still fails.
