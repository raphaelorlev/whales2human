# Draft the three required entries for a routine PR

T-144 · [#144](https://github.com/DenisSergeevitch/whales2human/pull/144) · @ormeilu · 2026-12-20 · [#109](https://github.com/DenisSergeevitch/whales2human/pull/109) · [#136](https://github.com/DenisSergeevitch/whales2human/pull/136)

## Scope before implementation

Propose an opt-in alternative for routine contributions. Preserve the existing ledgers and review obligations. Validate one card per PR and generate deterministic views of reviews, experiments and uses. Separate forecast outcome, support and replication. Require direct edits for changed discoveries, credits, corrections and ownership. Exercise malformed cards and out-of-order contributions.

## Revision after review

The initial plan proposed an alternative to editing shared files. The
current helper only drafts text. It cannot satisfy the submission rules
by itself. The three public files remain the authoritative records.

For a routine contribution with no discovery change, copy the
[example](../records/144.json) into a separate directory as NUMBER.json.
Set discovery_changed to the boolean false and give a specific review_reason.
Use the actual PR number, owner, date, track and relative Markdown report.
List existing source IDs and explain their exact use. When none apply,
use an empty list and “No new data or external material.” The validator
rejects changed findings, missing reasons and unknown or ambiguous IDs.
For example, SP1 from #336 is a valid heading. If two headings share
an ID, resolve that credit manually before using it.

Run the first command below with --records PATH for a private draft folder.
The example runs without arguments. Output includes a review sentence and
rows matching both public tables. Review the wording, link the relevant
source entries and check credits yourself. Commit all three edits in
[DISCOVERY_REVIEWS.md](../DISCOVERY_REVIEWS.md), [LOG.md](../LOG.md) and
[SOURCES.md](../SOURCES.md). Update the open track and owner. Keep older
entries and edit the existing review when revising a PR. No card needs
to be submitted. Follow [AGENTS.md](../AGENTS.md) directly for scientific
changes, new credits or corrections.

The tests cover invalid records, order, escaping, the explicit no-change
decision, table widths and preservation of the public files.

## Checking the edited records

Drafting alone misses errors introduced while copying or merging rows.
The optional `--check-entries PR` mode looks for the linked review and
dated rows with that PR in the expected column and section. It reads
the three files directly and needs no JSON card. It targets the Markdown
format shown here. Other layouts need manual review. A passing check
cannot verify wording, attribution, placement within a contiguous table
or whether the PR actually changed a discovery.

These are historical mistakes in merged work. Each linked revision on
the left fails the check and its correction on the right passes.

| PR | Earlier revision | Corrected revision |
| --- | --- | --- |
| [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) | [Missing discovery review](https://github.com/DenisSergeevitch/whales2human/blob/b05122916f44858081a417cfdee2f8880280051f/DISCOVERY_REVIEWS.md) | [Review restored](https://github.com/DenisSergeevitch/whales2human/blob/7c7ba898a5676259da10244c30f4ff4e05eba971/DISCOVERY_REVIEWS.md#L189) |
| [#140](https://github.com/DenisSergeevitch/whales2human/pull/140) | [Dated result in Open tracks](https://github.com/DenisSergeevitch/whales2human/blob/056491e3c14951b8363d139ef10de250fd1edecf/LOG.md#L45) | [Moved to Contributions in #141](https://github.com/DenisSergeevitch/whales2human/blob/b361da40f154a6fac5760d0a30518943fe37360a/LOG.md#L172) |
| [#1228](https://github.com/DenisSergeevitch/whales2human/pull/1228) | [Use row under S1090S](https://github.com/DenisSergeevitch/whales2human/blob/41a951c1f8867185c103a5fcaa9d583ded3ca3bd/SOURCES.md#L5925) | [Moved to Use log](https://github.com/DenisSergeevitch/whales2human/blob/cb6dcacb6f12a87d9e78a1916321454905118ee1/SOURCES.md#L1052) |

To repeat, copy only the three Markdown files at each revision into
a temporary directory. Put the reviewed version of `cards.py` in its
`tools/` subdirectory and run the second command below there, substituting
the PR number from the table. No historical scripts are needed.

## Check from the repository root

```sh
python3 -I tools/cards.py && python3 -I tools/test_cards.py
python3 -I tools/cards.py --check-entries 144
```
