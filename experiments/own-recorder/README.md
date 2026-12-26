# Strangers from the whale's own recorder

By @abarsegov with a Claude Code agent, 26 December 2026. A correction of four scores, no vote of its own.

Shared depth is compared with *strangers*, whales of other days that hunted within 700 m of the same place. Our programs took all recorders of one site together. **But a place is a distance and a bearing, and each recorder has its own zero for bearings.** So between two recorders "the same place" meant nothing. @lemonleks [found this mistake](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) in our test of the water in the Gulf of Maine ([#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410)). We then looked for it in our other programs.

`python3 own_depth.py` in this folder scores all four both ways, seconds with numpy ([output](own-depth.txt)). Nothing else is changed. **No verdict changes.**

| Planned score | First | Strangers of the own recorder |
| --- | ---: | ---: |
| [Shared depth at two more places](../../discoveries/shared-depth-elsewhere.md), plain | +0.43 (0.27 to 0.58) | +0.41 (0.27 to 0.56) |
| the same less strangers | +0.37 (0.18 to 0.54), 318 pairs | +0.38 (0.20 to 0.57), 259 pairs |
| [Depth of a later whale](../../discoveries/shared-hour.md#the-depth-forecast-again-by-a-stricter-rule), plain | +0.29 (0.23 to 0.42) | +0.28 (0.22 to 0.41) |
| the same less the time of day and strangers | +0.29 (0.22 to 0.43), 583 later whales | +0.25 (0.17 to 0.47), 403 later whales |
| [Shared depth by distance](../../theories/failed/depth-by-distance.md), near less far | +0.13 (-0.03 to 0.55), not confirmed | +0.11 (-0.05 to 0.52), not confirmed |
| the same less strangers | +0.08 (-0.10 to 0.52) | +0.12 (-0.06 to 0.51) |

- The plain numbers move a little too, because depth is first freed of what goes with range and bearing, and that fit is now made for each recorder
- Fewer whales have three strangers near them, so fewer pairs are left
- **Looked at and not touched:** the shared course of our two planned tests on the shelf took one recorder at each site, and tests with strangers at the same range do not use bearings
- **`moves-together/place.py`,** a look without a vote, had two recorders at two sites in the season 2017 to 2018. With the site replaced by the recorder in the line that makes `Z` the likeness less strangers of that season is +0.20 (0.08 to 0.61), 1,279 pair-minutes, before +0.25 (0.14 to 0.66), 1,494. The other two seasons do not change
