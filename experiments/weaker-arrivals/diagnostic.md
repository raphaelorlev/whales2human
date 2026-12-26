# Initial diagnostic before testing direction selection

On pairs 1–18 of #3615, 614 of the 3,828 marks contributing to regular histories were missing in the balanced mixture. Classify each by its first failure in this order, searching within 16 samples of the original detection.

| First barrier | Lost |
| --- | ---: |
| No peak in lander.detect | 455 |
| Failed lander.usable | 123 |
| Array length or correlation | 21 |
| Centroid | 1 |
| SNR floor | 4 |
| Direction disagreement | 10 |

Reducing the energy threshold from 15 to 7.5 and the SNR floor from 11.8 to 11.8 − 10 log10(2) dB matched 249 of the 614. In [0,120) the low pass added 1,364 detections not already within 1 ms and 3° of a standard detection. Of these, 975 had a corresponding mark at that tolerance in at least one unmixed clip.

This motivated the later comparison. The planned experiment additionally requires eight seconds of history and an 8 ms separation from the standard detections. Neither the number added nor the support rate from this preliminary step is the answer to that test.
