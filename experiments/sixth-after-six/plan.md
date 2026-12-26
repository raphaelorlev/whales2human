# Does a sixth click predict another sixth?

2026-12-26 · @ivan-magda with Codex · exploratory forecast audit

Closest are [T-896](../../theories/failed/heard-count.md) and [#235](../../theories/failed/sixth.md) on the same seven Dominica development days below (S19A and overlapping S01 respectively). Unlike their whole-count and opening-speed tests, an improvement from A reaching six **after conditioning on B's own five-click prefix**, beating a displaced A cue, would separate exchange-specific continuation from predictable rhythm and local repertoire.

Read their results and [#3092](https://github.com/DenisSergeevitch/whales2human/pull/3092) on guessing five via the [choice question](../../theories/current/coda-choice-summary.md) before this plan. Checked #1062, including Norwegian sound marks, which do not supply these paired coda prefixes. Only verified file digest so far. No new test set or progress check. This estimates whether a particular extra predictor helps on reused labels, with no inference from a miss to absence of a listener effect.

## Inventory and selection

Use only [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged 2025 CSV SHA256
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Each line groups all listed sw tags, all annotated REC intervals and any other views together for one held-out fold, training on the other six. No other archives, dates or partial dates. Same split and parsing as [T-896](../omnibus_form.py).

    2014-04-16 106a 106b
    2014-04-24 114a 114b
    2014-04-29 119a 119b
    2015-03-02 061b
    2015-03-19 078a 078b 078c
    2015-03-26 085a
    2015-03-31 090a 090b

Within Tag, REC sort Focal 0.0 (A, pooled others) and 1.0 (B) rows by TsTo seconds then file order. No clock adjustment. End = start plus sum of first nClicks−1 ICIs (Duration if incomplete or nonpositive gaps). Use consecutive B rows P,B with 0 < B start minus P end <=30 s. Exclude either disputed, screening all focal rows on other tags that day for equal count and every absolute gap difference <.002 s as in T-896. This retrospective audit filter uses full annotations. Require B's first four gaps present and positive and at least five clicks. Take latest ending A (tie later file row) starting strictly after P ends and ending strictly before B starts. Abstain without one. Treat listed boundaries as given. No inference of silence, attachment, distinct sources, receipt or direct paths.

## Frozen comparison

At click five of B predict nClicks >=6 within that row. Use 15 nearest training rows (or all if fewer, break ties by B file row), arithmetic fraction positive, as in spirit of #235. Squared Euclidean distance on natural logs of B's four gaps and time from P end to B start, plus squared difference of P's indicator of reaching six. Add one more squared binary difference for A reaching six. This gives a mismatch the cost of an e-fold tempo difference in one gap. Control replaces A's bit with the preceding eligible opportunity's bit cyclically in each Tag, REC in B order, including training. Also compare always stopping. All scores mean squared probability error by date then equal dates. Report every prediction and misses at >=.5, attrition, changed bits and range dropping each date (refit). Repeat excluding A ending less than .5 s before B starts as a boundary ambiguity stress test, before rotation and fitting.

Keep if baseline minus augmented >=.005 (one full error per 200), better than rotation, positive against baseline on majority of dates and every date deletion, and still positive under stress. Fail if primary gain <=0 or no better than rotation. Otherwise unresolved, also if fewer than three scorable dates or no changed bits. Independently reconstruct eligible B rows and sixth counts. Run python3 -I experiments/sixth-after-six/run.py CSV.
