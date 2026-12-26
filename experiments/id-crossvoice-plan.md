# Can spectra recover a temporal pairing on different clicks?

#202 contrasted same-event spectra on tags and a stationary array.
#1185 and #1205 used supplied event correspondences. #1600 links
anonymous tracks across bottom landers from timing alone. Here hide
that link and ask whether spectra on different clicks across landers
recover it beyond peak level. Prior inspection found 16 windows with
two or more unique links on four file pairs and three dates before
late-mark filtering. No spectral pairing scores yet.

Use the 14 transfer pairs in alitsvin/whales2human at
c14b613eaa10c27ad0e2dc7a7128647687c0b849. Keep #1600 training links
from AMAR384 [2,7) in each 15 s window, dropping every collision.
For each linked history on 384 use all [2,7) marks. On the linked 705
track require at least three marks in [10,15) after the coarse -51 s
correction alone. The maximum local lag is two seconds so the two
summaries cannot feature the same aligned marks under that correction.

For each unordered pair of retained links, take coordinatewise medians
of channel 1 #1435 spec_full (12 bins) per track. Prefer the mapping
with smaller summed squared Euclidean distances, giving half for ties.
Compare to median amp_pk_db the same way. Also report spec_bp, cepstral
lag and a background control using spec_full 50 ms before every mark.
Average pairs within window, windows within file, files within date and
dates equally. Report counts and raw outcomes, omit every date. Require
at least 10 windows across >=3 dates and >=4 files, accuracy >=70%,
gain >=10 points over level and background, positive gain over both
on every omission. Report all date-wise label reversals as a reference
for the spectrum advantage over chance. Do not treat repeated windows
as independent. Also restrict to links with at least one #1600 guarded
held hit on each track. This is a label sensitivity only.

Matching a local timing association cannot establish individual ID.
Channel orientation, level-dependent noise and autocorrelated behavior
can all create persistent track-specific spectra.

## Stress tests after the 20/20 primary result

Keep the same rule and report new intervals separately. Score all
six first pairs used in #1600's clock audit at the frozen correction.
These labels reuse timing evidence, so also report only windows 5–9
starting after the 384 clock screen. In all 20 pairs the correction
makes three more complete 15 s windows possible at seconds 150–195.
Report those as a separate tail sample. Apply the same support and
effect criteria without pooling to rescue a thin subset.

For the original and additional comparisons examine consistent mapping
after reversing the temporal roles (705 [0,5), 384 [10,15), require
three marks on each), using only the earliest comparison per file
and unordered pair of track labels, and repeating channel 1 extraction
on channel 2 at unchanged marks. Report the latter separately from
channel 1. Check if level-dependent noise might explain the shape
contrast by subtracting median background power per band from per-click
power and renormalizing. Use the same 50 ms earlier background cuts.
Clip corrected band power at 1% of the observed band power. Also
report pairing by band-limited peak level above that background.
These checks are descriptive, with no identity or generalization claim.

## Missing candidates after the two-way result

Keep the same 14 transfer pairs, original ten windows. For every
noncolliding #1600 link with at least three late marks as before,
use all AMAR705 tracks with at least three [10,15) marks as the
candidate list. Require a competitor. Construct one additional trial
by deleting only the linked candidate. Reuse the AMAR384 query.
The other candidates may be track fragments. This is a masked
reference test, not verified stranger detection.

Rank independently by RMS distance of the 12-band median spectra.
Compare absolute median peak difference and absolute difference of
median per-mark peak above the 50 ms earlier cut. Require a unique
nearest track. On other dates only, set each distance cutoff just
below the smallest masked nearest distance, then apply unchanged to
the excluded date. Report correct, wrong and withheld for intact,
and false issues for masked, by date and overall. Compare mandatory
nearest without a cutoff, and restrict to the guarded timing subset
with unchanged cutoffs. Require >=30 queries across >=3 dates, >=95%
precision among intact issues, >=25% correct per query and <=5%
masked assignments pooled, no more than 10% on any date, and >=5
points more correct per query over each level comparator. Require
positive gain over both when omitting any one test day. Repeated
queries within a file remain dependent.
