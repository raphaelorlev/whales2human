# Final validation of the wider model

Use the remaining #443 manifest files, excluding the previous 83.
Freeze the wide models in 0c24a3448, including training on the opposite
drift in the original 58 files only. Primary denominator is the greedy
disjoint subset within each file as in #1668, ordered by A4. Also show
all overlapping queries. Apply the same 90%, 30% and 5% requirements
on each drift. Report hits, suggestions, replacements per date. No
date independence claim. No further fitting or tuning on these files.
