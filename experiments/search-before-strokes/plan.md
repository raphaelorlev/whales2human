# Does the stroke forecast survive matching the second whale's own search?

26 December 2026 · @ivan-magda with OpenAI Codex · exploratory audit

[The closest result, #2885](https://github.com/DenisSergeevitch/whales2human/pull/2885), found 1.69 extra strokes lost after shared clicks on **the same sw19_241a/b encounter off Norway, 29–30 August 2019**. A drop of at least one extra stroke against other rhythm breaks with comparable regular clicking on the presumed listener's tag would distinguish this forecast from selection of different search activity.

A break on B followed by five clicks on B's list could mark B **resuming**
its own search. When those clicks also appear on A's list they may all
belong to A while B is between searches. [#2648](../click-imprint/intervals.md)
found only the continuing side had a regular-click interval at 44 of 45
named onsets, with one unresolved. Its annotation boundaries often coincide
with list entries. A separate table can expose a mismatch even if both
use the same annotators. It cannot independently establish the caller.

## What could this study detect?

This is an audit of support and specificity on one spent encounter. All
views, both roles and midnight stay together. No fitting or reserved data.
We saw [#2612](../../theories/failed/shared-effort.md)'s failed increase,
#2885's changes, controls and closer matches, #2648's results and
[#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)'s
speed comparison. We have not joined the new annotations to the controls.
With zero groups after dropping this pair, even unanimous differences
cannot establish replication or exclude a listener response. We can count
exactly how many comparisons survive and whether the descriptive advantage
in these minutes survives. No progress check. See the
[movement guide](../../theories/current/listener-summary.md).
Checked the log, source ledger, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new contact or evidence of access to synchronized waveforms.

## One group and three files

Use both full tag views below, excluding every other tag. Hash before
reading. All three include the same recording as #1338, #1372, #2612,
#2648, #2885 and #2888. Include baseline and exposure periods. Use no
other version, no inferred independence and no buzz or model-state fields.

| File and use | SHA-256 |
| --- | --- |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt, listed times and finite depth | 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2 |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata, 1,406 a and 1,254 b minute starts, depth, strokes, baseline | aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8 |
| [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) experiment_clean.RData v1, regular-click intervals | 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9 |

## Reconstruct the opportunities

Use [#2612's plan](../shared-effort/plan.md) and [implementation](../shared-effort/run.py)
on the recorded grids. In each list sort unique finite sss with finite z.
Add 4230 s to b and 30765.4 s to both for seconds after 29 August UTC
midnight. Pair five consecutive marks starting with b in [a−3,a+3) s,
all four a gaps >0.2 s and corresponding gaps differing by <0.002 s.
Sort unique paired indices lexicographically. Append to the newest
compatible group (a step ≤60 s, change of b minus a <0.020 s in
absolute value), else start another. Keep at least 12 pairs.

At each first mark define p as the median of the following three gaps,
g as ln(previous gap / p). Require |g| <0.1 on A and >0.2 on B or
abstain. A is the provisional source, B the other wearer. Let t be
B's first mark. Use B's first minute boundary k at least 10 s after
the later twelfth mark. Recheck the prefix and role through k with
future marks removed. Require the four consecutive starts through k on
B, through the latest A start at or before k aged <60 s, and through
B's last complete minute ending strictly before the earlier first mark.
Use finite depths and stroke counts. Keep the earliest issue in each
UTC minute, then earliest group number. Require the same 50 groups and
26 (run, A, B row) decisions as [#2612](../shared-effort/cases.csv).
Split ordered decisions after gaps >600 s. Show also nominal A first
(strictly earlier first mark). Under #2612's ±1 s and ±50 ppm stress
no train has stable order throughout. No direct-path, echo, masking,
attachment, hearing or reaction-time inference from these lists.

Use [#2885's break rule](https://github.com/alexalexalex333000-ctrl/whales2human/blob/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/plan.md).
At a real or comparison start take h as the last B minute ending strictly
before t−3 s. Require h−1 and the latest A start at or before h aged
<60 s. Record B depth z at h, depth change v from h−1, A depth there,
B fluken f at h and change P from h−1. Require same sign of v and
same joint baseline indicator (both B starts and this A start flagged).

Search on the same B within ±3600 s of the real mark for five consecutive
marks with all four gaps >0.198 s, previous gap available, |g| >0.2
and same sign as real g. Exclude starts within 120 s inclusive of any
B mark in any five-mark match, even ungrouped. This is a retrospective
control screen. For each candidate replace t with its first mark, copy
the real wait from t to the later twelfth mark plus 10 s, then round
up to a B start k. Require the fifth mark strictly before k. Minimize
the sum of absolute differences in z/100, v/20, A depth/200, f/2,
P/2, ln(p)/0.2, (k−t)/30 in seconds and g. Tie by absolute time
difference then earlier t. Allow reuse. Check original matches against
the published row pairs and changes. No control is evidence of silence.

## New comparison and attempts to disprove it

Use [#2648's primitive reader](../click-imprint/intervals.py) and tag
times, codes 29 and 30 for a and b. Merge overlapping or touching
finite positive-duration RC intervals [sfromtot, sfromtot + duration)
on each tag's own clock. Missing marks mean unmarked. Count seconds of
B coverage in [t−63,t−3), one full minute clear of the pairing radius.
Also ask whether the **third** B mark lies in an RC interval. This is
the central click of the minimum five, away from the two edges, known
by issue on both arms. These are retrospective annotations. Later
interval edits cannot be ruled out. Clip at k and discard later starts
to verify the features are unchanged.

1. Reproduce the original comparison. Count disagreements in third-mark
   coverage and report pre-onset coverage differences.
2. **Primary.** From the same pool require the same third-mark state
   and pre-onset coverage within 15 s inclusive (a quarter of the
   minute). Minimize exactly the original cost among survivors. Count
   empty pools and distinct controls. Keep the original matches on
   the identical surviving runs to distinguish selection from rematching.
3. Separately impose only the prior-minute rule, only the third-mark
   rule and both plus equal k−h in minutes and B coverage within 15 s
   in [k−60,k). The last can condition away an early response. Stress
   the primary rule by moving both ends of every RC interval by −1 s
   and +1 s separately, then use only original code soc at zero shift.
   None replaces the primary. For each variant report failures to match.

At k forecast f or max(0,f−1) for B's next 60 s. D is target fluken
minus f. Report mean D(shared) minus D(control), also after subtracting
P from D, and mean absolute error saved by subtracting one in each arm.
Show misses and counterexamples. Following #2885 require ≥12 pairs,
both directions and ≥4 blocks or call support inconclusive. With
support, require both contrasts ≤−1 stroke (the smallest whole step),
greater error saving for shared than for controls, and a negative
raw contrast after every single block deletion. Otherwise the
specificity test fails. Report deletion range and directions as
within-record sensitivity only. Compare changes from k−1 as well to
check how much happened earlier. A pass would leave shared dive phase,
sonar, source errors and selection by click detection open.

Run `python -I experiments/search-before-strokes/score.py D` with all
three files in D. Produce a per-run inventory of choices and misses
and check the key counts separately from the input records.
