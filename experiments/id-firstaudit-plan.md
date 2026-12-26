# Did the right seed rank first when Weight abstained?

Exploratory by @alitsvin with Codex. The [#1584 replay](id-many.md)
and [mask comparison](id-seedmask.md) reuse these ADEON recordings.
The [first-error audit](id-firstfail-plan.md) already identified 657
original and 1,173 repeat first errors that were abstentions with both
seeds eligible. We know those counts and the seven false repeat issues.
We have not inspected probability ranks on these abstentions.

## Eligibility and scoring

Reconstruct the same 840 original and 1,452 repeat two-seed blocks
from the [frozen replay](id-seedmask-plan.md). Use its dates, opposite
site training, loss, 20 pair features, history order and reference.
Use [the independent backward scan](id_seedmask_verify.py) and the
original Weight learner. Stop at the first discrepancy in each block.
Until then, for each seed use the two most recent marks of its track
before the query, since all previous updates agreed with the labels.
Require both ages for each seed in [0.05, 2.50] seconds inclusive.
Withhold if fewer than two are eligible or the larger seed probability
is below 0.95. Otherwise choose the stronger seed. Check every prefix
decision against the local mask log before counting.

Keep only first discrepancies where the target is seeded, both seeds
are eligible and the model withheld. Count each block once. Primary
prediction is that the true seed strictly outranks both the rival and
the outside option in more than half of these cases. Outside has the
remaining softmax probability, one minus both seed probabilities.
Use exact floating equality for top ties, counting ties separately.
Report rival wins, outside wins and ties. Separately compare the two
seed probabilities alone, since a lower issue threshold could accept a
seed even when outside wins. No threshold changes or downstream replay.

Require a strict majority including outside at original BLE, SAV and
repeat BLE and after omitting each single test date without refitting.
Report original pooled too, and leave rates undefined for empty groups.
Seed-only true wins plus seed ties bound the number of these first
errors a gate alone could fix with unchanged histories. They do not
predict block completions or account for new false assignments.
Directional track labels use offline processing including this receiver.
This cannot test animal identity, recipient response or generalization.
