# Can any confidence cutoff meet the represented and outside targets?

@alitsvin with Codex, follow-up to [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144). [Soundhold](id-bandcopy-soundhold.md) reports 69 correct represented calls and six outside acceptances from its cross-validated absolute gate. The new [multi-channel comparison](id-bandcopy-agree3137-plan.md) evaluates a fixed rule. This is a label-informed feasibility bound, never a deployment estimate.

Use exactly the 235 prior-only 120 s triples, with 121 represented, 44 outside and 70 unresolved. Use the same near-only scores and the minimum over near, second-near and far for each reference separately. Switch from recent to older only if older leads by more than 1.5. Confidence is the larger of the two scores. Missing scores always abstain. A single strict cutoff accepts every row above it and never splits tied confidence values.

For each method enumerate every distinct accepted set including empty. Report maximum represented correct at each integer outside budget from zero through 44, also wrong, held and unresolved accepted among maximizers, with ranges where nonunique. Repeat allowing a separate cutoff per field encounter with one global outside budget. Use exact dynamic programming, assigning unrestricted label access even to fields without outside examples. Check optimality independently. Test whether any global cutoff reaches ≥91 correct with ≤4 outside and whether even the optimistic field bound fails. Expect neither to reach both targets. Report the least budget that permits 91 if possible.

These reused NOAA observations share recordings and timing-derived labels. No tuning recommendation, independent trial, biological identity or behavioral claim follows. If infeasible, a different ranking or independently labeled dataset is needed.

Terminology clarified after scoring. The three inputs are near, far and a [second processing of near](https://github.com/Tenischev/whales2human/blob/53852a7c149c6e4d28e7b14b4d8850607a3f58cb/experiments/who-called/reread.py). Only two physical receiver positions are involved. The files and calculations are unchanged.
