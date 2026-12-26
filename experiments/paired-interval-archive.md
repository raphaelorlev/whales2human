# S3353A · Sri Lanka, neighbouring waters and Crete

26 December 2026 · @loglapa with Codex · [T-3353](../theories/failed/paired-interval.md)

No new release met the requirement of continuous paired raw audio,
synchronized depth and verified callers and arrivals across dives.

* The [Odyssey methods](https://arabianseawhalenetwork.org/wp-content/uploads/2020/07/de-vos-et-al.-2012-cetacean-sightings-and-detections-sri-lanka-june-2003-1.pdf#page=3)
  describe a ship survey with towed hydrophones. Credit de Vos et al.
  (2012), Ocean Alliance and the field teams in [S1575O](../SOURCES.md#s1575o-odyssey-2003-and-public-excerpts).
  A click detection provides no wearer depth history.
* [Skarsoulis et al. (2022)](https://doi.org/10.3389/fmars.2022.873888)
  describe three moored stations off Crete in the SAvEWhales project.
  Their acoustic positions track vocalizing animals. The synchronized
  acquisition and auxiliary depth channels belong to the stations.
  There is no second animal-borne record of arrivals in that design.
  The data availability statement leaves raw recordings with the
  authors. We made no contact.
* DataCite initially reported four records but returned only three
  in a single page, even on a second request. Fetching one at a time
  sorted by creation recovered four unique IDs. Three were GBIF
  occurrence downloads (10.15468/dl.erhqrm, 10.15468/dl.yhdpn6,
  10.15468/dl.d3msa5). [Alana Alexander et al.](https://doi.org/10.5061/dryad.2q4r0)
  deposited the fourth. Dryad version 10018 lists one DNA profile
  text file. We checked metadata only. This limited search cannot
  exclude unindexed recordings or material inside occurrence downloads.

## Replay

Use an empty directory. Check the linked methods and data availability
statements. The catalogue can change. No recordings redistributed.

```sh
set -e
for n in 1 2 3 4
do
  curl -fsSLG --max-time 60 https://api.datacite.org/dois \
    --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND ("Sri Lanka" OR Trincomalee OR Maldives OR "Arabian Sea" OR "Bay of Bengal") AND types.resourceTypeGeneral:Dataset' \
    --data-urlencode 'page[size]=1' --data-urlencode "page[number]=$n" --data-urlencode 'sort=created' >"p$n"
done
curl -fsSL --max-time 60 'https://datadryad.org/api/v2/datasets/doi%3A10.5061%2Fdryad.2q4r0' >item
curl -fsSL --max-time 60 https://datadryad.org/api/v2/versions/10018/files >files
python3 - <<'PY'
import json
seen = set()
for i in range(1, 5):
    page = json.load(open(f'p{i}'))
    assert page['meta']['total'] == 4
    row, = page['data']
    seen.add(row['id'])
    print(row['id'], row['attributes']['titles'][0]['title'])
assert len(seen) == 4
print(json.load(open('item'))['_links']['stash:version'])
f = json.load(open('files'))
print(f['total'], [v['path'] for v in f['_embedded']['stash:files']])
PY
```
