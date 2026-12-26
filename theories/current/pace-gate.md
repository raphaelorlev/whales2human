# A 30-second slowdown can change much later comparison windows

T-3558 · [#3558](https://github.com/DenisSergeevitch/whales2human/pull/3558) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Synthetic plan](../../experiments/pace-gate/plan.md)

**The [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) calibration now checks every comparison window.** In the [updated plan](https://github.com/sergey-nechaev/whales2human/blob/0293cf2941334e9f0223e124c62fb4d230e917a2/experiments/coda-answer/plan.md#changes-since-the-plan-is-public), a 6% slowdown was detectable in 26% of trials, down from 34%. The simulation shifts later clicks by three seconds even after the slowdown ends. The shortcut can therefore miss a change in either the score or the number of eligible listeners.

This concerns the power and exclusion calculations for **pace**. The main comparison on unmodified clicks does not call the planting routine. We used synthetic clicks only for this audit and did not run the planned score. The calibration figures below are from the study team’s follow-up on moved moments.

## One artificial example

Take a 540 s recording with a single train at 90° to the caller. Move a one-second call to second 60. [The 10% slowdown](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L198-L211) ends by second 101. After that, gaps regain their original lengths, but every later click in that direction still arrives 3 s later (10% of 30 s).

Now move the comparison call to **180 s**. Its earliest look starts at 149 s. The [overlap check](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L219-L241) rejects this row for both versions. Consequently [the shortcut](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L300-L306) always reports zero difference.

For a train clicking every .5 s until second 188 and every .6 s afterwards, the comparison window [182,197) contains 12 gaps of .5 s and 14 of .6 s. After translation it samples the original [179,194), with 18 short gaps and nine longer ones. The median changes from .6 to .5 s while the before median stays .5 s. The change in the log contrast is **−log(1.2)**.

| Three examples at 180 s | Direct change | Shortcut |
| --- | ---: | ---: |
| Change from .5 to .6 s at 188 s, post-call sum | −.182322 | 0 |
| Same change at 155 s, earlier sum | +.182322 | 0 |
| Nine pre-call marks starting at 166 s, spaced 1.5 s apart, post-call count | −1 | 0 |

In the last example, the mark at 178 s moves to 181 s. Eight marks remain before the call, one short of the nine needed for eight regular gaps.

## Smallest repair to test

In `plant`, use `None` for the last argument of **both** calls to `steady` on the sampled comparison moves when `kind == "pace"`. Keep the existing span for the other questions and the existing skip when nothing was planted. Alternatively extend each affected span to the end of the recording for this slowdown. We checked both by comparing the four pace columns.

Across 540 integer starts per example, including ineligible starts, the shortcut differed from direct recomputation at **18, 18 and 12** starts. The extended spans agreed everywhere. With zero slowdown both versions agreed everywhere. These counts test the implementation. They cannot estimate how often it matters in real recordings.

This is separate from [assigning one move another move's correction](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8090402259). The discrepancy already occurs at the **same** comparison move. The [direct check after that review](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/plan.md#where-codas-stand-close-together) covers silence and loudness.

## Follow-up before the field score

The [reply on #3558](https://github.com/DenisSergeevitch/whales2human/pull/3558#issuecomment-8102547114) reports a byte-for-byte reproduction. The [revised calibration](https://github.com/sergey-nechaev/whales2human/blob/0293cf2941334e9f0223e124c62fb4d230e917a2/experiments/coda-answer/more.py) uses copies of the original program and the same seeds. It recalculates all the comparison windows. The agreed scoring program, limits and rules stay fixed.

| All listeners for 30 seconds | Trials | Detection before | Detection with all windows |
| --- | ---: | ---: | ---: |
| 4% slower | 200 | 16% | 10% |
| 6% slower | 200 | 34% | 26% |
| 8% slower | 200 | 61% | 56% |
| 10% slower | 200 | 81% | 76% |
| 10% slower | 999 | 84% | 80% |

We checked the [published output](https://github.com/sergey-nechaev/whales2human/blob/0293cf2941334e9f0223e124c62fb4d230e917a2/experiments/coda-answer/more.txt) against the reply. With a 10% slowdown the share wrongly reporting no change larger than the limit fell from 3% to 1% in the 999 trials. The added 10% speed-up was detected in 82% of 200 trials. Neither set of trials says what happens after a real coda. The reply was generated by an agent for @sergey-nechaev and marked as awaiting their review.

For future pace simulations, compare the fast and direct calculations at the same control times, including times after the last altered gap.

[Code, pinned method, and replay](../../experiments/pace-gate/README.md) · [Output](../../experiments/pace-gate/full.txt)
