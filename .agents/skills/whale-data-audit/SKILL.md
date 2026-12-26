---
name: whale-data-audit
description: Audit a proposed whales2human recording split, particularly new archives, retagged tables and claimed replications, before looking at outcomes.
license: MIT
---

# Whale data audit

## Make the sampling unit explicit

Start with the [source ledger](../../../SOURCES.md), [recording rules](../../../experiments/README.md#which-recordings-count), the log and active drafts. Record one row per view with source ID, public release and digest, annotation version, encounter, date, tag or channel, covered interval, exclusions, prior uses and split. Keep private joins outside the public tree. If rights are unclear, link to the original and publish only permitted results.

Look each source up in the [list of known faults](../../../tools/known-faults.md) and write into the plan what you do about each one that touches your fields.

Work from physical encounters to files. Equal bytes establish reuse. Different bytes can be another encoding, overlapping excerpt or another sensor. Compare offsets, clock drift, ordered inter-click intervals and waveform evidence where available. Use shifted offsets to check accidental matches. Flag plausible shared events conservatively before splitting. A signal used to establish a match cannot also serve as independent evidence of synchrony.

## Decide before scoring

- Bind all simultaneous views, overlapping excerpts and annotations to one group. Join across midnight. Keep recordings sharing a date together at minimum. Check repeated individuals and social units against the proposed generalization.
- Inventory inspected outcomes, named family of predictions, training groups, reserved groups and custodian. Check concurrent reservations on open PRs. Record a consumed test even when the forecast fails or earns no score.
- A [local inventory check](../../../tools/encounter-register.md) cannot reserve a batch across PRs. The [synthetic steward pilot](../../../tools/blinded-pilot.md) shows how a single holder checks overlapping requests against the latest private inventory. Until the holder confirms the reservation, leave the batch unscored.
- Separate a calculation check, a new analysis on known encounters, and a frozen test on new encounters. If coverage is uncertain, report the gap. A missing annotation does not establish a negative.
- Example: S01 and S19A both list sw119b. Hold them together. S05's 17 segments give one encounter. An unaligned 2023 remote clip cannot establish an independent date merely from its filename.

Return the split table, unresolved links, excluded counts, and the strongest defensible claim. For an unresolved split, describe what evidence would settle it before calling anything independent.
