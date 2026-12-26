# From paired labels to a checked bound

The numerical domain is finite. Once the rows, training policy and binary
completion are fixed, each fold produces history and augmented forecasts
\(p_i,a_i\) and training fraction \(r_i\). Equal evaluation date weights
are divided equally among the surviving rows of each date. Write \(E\)
for that weighted sum. A positive gain means less loss. All statements
below concern this table and these estimators.

## Labels, deletions and confirmation

Use the two-class [quadratic scoring rule](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf)
with \(B(p)=2E[(p-Y)^2]\). If \(B(p)>0\), relative improvement above
\(f\) is equivalent to \(M_f=(1-f)B(p)-B(a)>0\). For fixed predictions
and a fixed deletion, each free label contributes either \(m_i(0)\)
or \(m_i(1)\) to the margin. Adding the smaller contributions gives
an attainable minimum. The same remains true if only reviewed labels
enter training, conditional on each allowed realization of those
reviews. Minimize again over realizations and omissions. This order
works for a worst-case guarantee. To count successes across omissions,
keep a **single common completion** across all comparisons.

In the older 45-free-label budget, reviewing a label adds its
nonnegative lift above the smaller contribution. One permitted
contradiction can remove the largest surviving lift. For any deletion
the sum minus the largest is nondecreasing in every lift, being the
minimum over choices of which lift to discard. With a fixed count per
date, the largest lifts on that date suffice. Enumerating these counts
gives the optimum. The reviewed-only retraining policy changes the
forecast with the subset. We therefore evaluate all 256 subsets,
including the empty one, and mark unsupported designs separately.

When the fit uses every hypothetical label, endpoint-by-endpoint
minimization generally fails. Enumerate the 13 bits and fit using
each same completion. Write \(C(w)\) for the readings at which a
completion differs from the provisional labels. Reviews of a set
\(J\) protect the decision against up to \(k\) disagreements precisely
when every failing completion has \(|J\cap C(w)|>k\). Minimal
mismatch sets suffice for this test. We compare against direct counting.
A different question asks whether *any answers* on a list determine the
verdict. We check every projection of the five-bit cube and compare
with the coordinates that can change the verdict in a single flip.

For a single world let \(G\) denote mean gain on \(n\) dates, \(g_d\)
the original gain on date \(d\), and \(D\) the **sum** of changes to
the remaining per-date gains when the models are refit. Then

\[
(n-1)(G_{-d}^{\rm new}-G)=G-g_d+D .
\]

The first two terms describe the new scoring mix. Compute \(D\)
by rebuilding standardization, weights and both models in every fold.
This matters even when an omitted date supplied no unknown labels.
A missing training fold prevents the corresponding guarantee.

## How much could a common adjustment buy?

For \(p_t=p+t(a-p)\) the exact gain at threshold \(f\) is

\[
 M_f(t)=t(L-tQ)-fB(p),\quad
 L=4E[(Y-p)(a-p)],\qquad Q=2E[(a-p)^2].
\]

A single negative \(L\) rules out **every** positive common step
for a uniform positive gain. Conversely, if every \(L>0\) on a finite
set, any positive \(t\) smaller than all \(L/Q\) with positive \(Q\)
works for the sign. This does not ensure a 2% gain. Take the minimum
of the concave margins over worlds and deletions and maximize it
on \([0,1]\). A bisection using a supporting slope of an active
curve supplies a candidate. At candidate \(s\), every line
\(M_f(s)+(L-2sQ)(t-s)\) is an upper bound for the lower envelope.
On each side of \(s\), minimize the maximum endpoint value of each
line over the lines. Take the larger of those two bounds. The value
at \(s\) gives a lower bound. [enclose.py](enclose.py) checks these
bounds again for the 40-label refits and the readable-label policies
using rational arithmetic and the error allowance below.

## A training-only rival and the triangle

Give the two models weights \(x,z\ge0\), \(x+z\le1\). The remaining
weight goes to the training fraction. Put \(u=p-r\), \(v=a-r\),
\(e=Y-r\). The improvement over \(B(r)\) is exactly

\[
 F(x,z)=g x+h z-Cx^2-2Kxz-Dz^2,
\qquad (g,h)=4E[(eu,ev)],\quad(C,K,D)=2E[(u^2,uv,v^2)] .
\]

Here \(D\) denotes curvature. The negative quadratic part is a sum
of negative squares. A supporting plane at any feasible point bounds
the whole triangle by its largest vertex value. [oracle.py](oracle.py)
checks this against the best feasible candidate from all vertices,
edges and any interior stationary point. The comparison gives each
world and each omission its own hindsight weights.

With only readable training labels and 26 March removed, the two slopes
are strictly negative in all 32 completions. The origin is optimal,
even over the full nonnegative quadrant. For ordinary complete-label
refits without 2 March, the 32 worlds reduce to eight, since labels
454 and 1211 are absent everywhere. In each of those eight, and
also with linked folds, \(g<0\) and \(K>0\). Thus for any \(x,z\ge0\),

\[
 F(x,z)\le z(H-dz),\qquad 4dF(x,z)\le H^2
\]

if \(H\ge h\) and \(0<d\le D\). The second inequality follows from
\((H-2dz)^2\ge0\). In every coefficient box we check
\(10^9 H^2 < 4d B_{\rm low} U\), where \(U=13501111\) for ordinary
folds and \(467534\) for linked folds. In the first surviving bit
pattern (all three zeros), \(x=0\) with \(z=132224/10^6\) or
\(23160/10^6\), respectively, beats the fraction by more than
\((U-1)/10^9\) in relative terms. This gives both sides of the
maximum, with the same world used for the numerator and denominator.
The result bounds this precise family of blends. A new feature,
a different penalty or an encounter-dependent rule falls outside it.

For the replacement control, let \(m\) be the mean prediction over
donors for one test case. Then
\(E_j[2(p_j-Y)^2]=2(m-Y)^2+2E_j[(p_j-m)^2]\).
A random donor can lose through dispersion even when its mean wins.
This identity holds separately for each scored row before weighting.

## Integer enclosures

Treat the reconstructed binary64 features as exact dyadic inputs,
with exact rational training weights \(W=\operatorname{diag}(w)\).
This convention fixes the effects of conversion and logarithms.
It provides no bound on measurement, labeling or feature-construction
error. A second reader checks the constructed features to 10⁻¹².

1. Center using the training weights. For standardized training matrix
   \(X\), test vector \(t\), and penalty \(1/10\), let
   \(A=XX^\top+W^{-1}/10\) and \(k=Xt\). The positive raw prediction is
   \(y^\top(w+A^{-1}k)\). Indeed \(X^\top w=0\), \(Aw=\mathbf 1/10\),
   and \(\mathbf 1^\top A^{-1}k=0\). The ridge normal equations give
   this dual form with an unpenalized intercept. The two raw class
   predictions sum to one, so clipping one suffices in exact arithmetic.
2. For a common dyadic feature denominator \(b\) and weight denominator
   \(h\), write centered features as \(T_{ij}/(hb)\). Variance equals
   \(P_j/(h^3b^2)\), with \(P_j=\sum_i (hw_i)T_{ij}^2\).
   When variance is below \(10^{-24}\) set \(P_j=h^3 b^2\) in the kernel,
   implementing the unit SD fallback. Each kernel entry is a sum of
   \(hT_{ij}T_{kj}/P_j\). No square root is required.
3. With \(V=10^{75}\), replace \(VhT_{ij}/P_j\) by its floor before
   taking the dot product. The error of column \(k\) is bounded by
   \(\epsilon_k=\sum_j|T_{kj}|/V\). Penalization is exact at this scale.
   The floating solver proposes an integer vector \(v\) at scale
   \(S=10^{22}\operatorname{lcm}(1,\ldots,14)^2\), followed by one
   residual correction. A poor proposal fails the next check.
4. For the approximate kernel quantities marked by tildes,
   \(\|k-Av/S\|_\infty\) is bounded by
   \(\|\tilde k-\tilde A v/S\|_\infty+\epsilon_{\rm test}
   +\sum_j |v_j|\epsilon_j/S\). The smallest eigenvalue of \(A\) is at
   least \(\min_i(1/w_i)/10\), as the kernel is positive semidefinite.
   With \(n\) training rows and binary labels, Cauchy–Schwarz bounds
   absolute prediction error by \(10n\) times that residual bound
   divided by \(\min_i(1/w_i)\). Every relevant solve must certify
   less than \(10^{-16}\). Clipping cannot enlarge the error.
5. Use arbitrary-precision integers for this check, scaled predictions
   and weighted sums, then exact rational fractions. The fraction and
   labels are exact. A probability error below \(\delta=10^{-16}\)
   changes a Brier loss by at most \(4\delta\) and a two-model margin
   by at most \(8\delta\). Each slope and quadratic coefficient changes
   by at most \(4\delta\), using the product difference identity and
   the unit bounds on each factor. The same bounds apply to convex
   blends. Round margins outward to millionths and the second certificate's
   coefficients outward to trillionths. The lower and upper endpoints
   on a single line of the certificate need not be attained jointly.

## What is checked where

- [Opener.lean](Opener.lean) contains rational theorems for the weighted
  Brier expansion, the common-step obstruction and support bound, the
  triangle, the reduced quadratic, attainable independent endpoint sums,
  the review condition, deletion, rounding and the donor identity.
- [OpenerData.lean](OpenerData.lean) is regenerated exactly. Each of its
  32 cells contains the lower bound for the joint 2% margin, then
  lower 2% and upper raw margins for 2 and 26 March across both fold
  schemes. Another 16 rows give the two sets of eight coefficient boxes.
- [OpenerCases.lean](OpenerCases.lean) verifies every discrete row and
  proves the implications under explicit enclosure assumptions.
  `pass` applies to either scheme. `leastReview` characterizes every
  nonadaptive determining set. `oracleUpper` and `oracleLower` use
  the coefficients, without assuming the reported maximum.
- [CheckOpener.lean](CheckOpener.lean) type-checks independent signatures
  and requests each axiom report. [proof.py](proof.py) checks names,
  order, counts and the release-specific axiom sets, then replays the
  modules. No proof placeholders, extra assumptions declared as axioms,
  or native evaluation shortcuts are used.

Lean checks rational consequences. The finite enumeration, CSV reader,
kernel construction, residual certificate, assignment of coefficient
boxes to actual fits and link to alternate annotations remain executable
Python checks. A second implementation independently reselects events,
solves the regression in the dual and aggregates direct losses. Neither
implementation provides a new biological observation.
