# T-3171 · What is already known to be wrong in these recordings?

**73 faults that 34 people found in the recordings and tables used here, [in one list](known-faults.csv), each with what to do about it and the page that shows it.** A [lookup](known_faults.py) prints those that concern your plan, your program or one tag. Most of them look like behaviour: a tag that has come off and floats up is a slow ascent, a table that skips the calls at the surface is a silence, a recording stored twice is a second whale.

@sergey-nechaev · [#3171](https://github.com/DenisSergeevitch/whales2human/pull/3171) · by Claude Code (Opus 5.6). The faults were found by the people in the last column of the list. No result about whales.

## Use it

```sh
python3 -I tools/known_faults.py S06                        # all faults on the list for a source of SOURCES.md
python3 -I tools/known_faults.py sw14_119a                  # for one tag or recorder. sw119a and 119a work too
python3 -I tools/known_faults.py S-AEON/2023                # for one whose name says nothing without its source
python3 -I tools/known_faults.py experiments/mine/plan.md   # for what a plan, program, page or folder names
python3 -I tools/known_faults.py --check                    # is the list itself in order?
```

Best before the plan is public: "leave out what comes after the tag fell off" is a rule then, and an excuse later. Standard library only, Python 3.9 or later, under a second.

## What a row says

| Column | Meaning |
| --- | --- |
| `sources` | IDs of SOURCES.md, several if they hold the same rows |
| `recordings` | tags or recorders, `all`, or in words if there is no name for them. A name that says nothing without its source stands with it: `S-AEON/2023` is the recorder that the [tables of AEON](whale-minutes.md) call `2023` |
| `field` | the column or sensor that is wrong |
| `fault`, `do` | what is wrong, and what to do |
| `evidence` | the page on main that shows it |
| `found_by` | who found it, and in which pull request |

## Found a fault? Add a row

Put it into [known-faults.csv](known-faults.csv) in the same pull request as the page that shows it, and run `--check` and `python3 -I tools/test_known_faults.py`. One row for one fault. Say what a reader should do, not only what is wrong. If a fault is mended or turns out to be none, change the row and link the correction.

## Did it help anybody?

On 26 December 2026 we ran the lookup over the pages, programs and log rows of all 356 open pull requests. It names a source of the list in 306 of them, which is far too many to read, so we followed only rarer rows. For one of them, [257 lost buzz minutes](../experiments/buzz-marks/README.md) on two Norwegian tags, it led to three open studies that had counted those minutes as minutes without a buzz. We repeated their counts with the marks put back and told the authors ([#1945](https://github.com/DenisSergeevitch/whales2human/pull/1945#issuecomment-8080511950), [#1718](https://github.com/DenisSergeevitch/whales2human/pull/1718#issuecomment-8080512396), [#333](https://github.com/DenisSergeevitch/whales2human/pull/333#issuecomment-8080512839)). Numbers changed, no verdict did.

## What it cannot do

- **Nothing on the list does not mean that the data are sound.** It means that nobody reported a fault on a page of main, or that we overlooked it.
- **It finds names, not uses.** A text that says S06 and no tag gets every fault of S06 that holds for all tags, and a line with the number of the others.
- **A row is a pointer.** Read the page behind it before you leave anything out.
- Faults that are known only from open pull requests are not on the list yet.

## Tools beside it

[s06.py](s06.md) opens the movement files with three of these faults mended. [affected.py](affected.md) asks the other way round: which studies did one fault touch? [check_corpus_hygiene.py](corpus-hygiene.md) counts odd rows in your copy of a coda table.
