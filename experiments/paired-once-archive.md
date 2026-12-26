# S3336A · Do Southern Ocean island records supply paired tags?

26 December 2026 · @loglapa with Codex · [T-3336](../theories/failed/paired-once.md)

[Fannie W. Shabangu (2026)](https://doi.org/10.1016/j.marenvres.2025.107805)
describes sperm whale clicks around the Prince Edward Islands.
The [methods and Table 1](https://repository.up.ac.za/server/api/core/bitstreams/f696db84-8341-400a-9c80-452d9e7de185/content#page=2)
place a recorder on a mooring between Marion and Prince Edward
islands. It sampled at 96 kHz on a 28% duty cycle. Occurrence
throughout the study is compatible with intermittent recording.
The depth of the mooring cannot tell us a listener's vertical
movement. The paper offers data on request. No request was sent.

The DataCite query below returned 13 DOI records including five
occurrence downloads. Three entries refer to a single catalogue
by [Paul Tixier, Guillemette Labadie, Laurène Trudelle, Jade Vacquie
Garcia, Nicolas Gasco and Christophe Guinet](https://doi.org/10.6084/m9.figshare.1414472.v2).
Figshare version 2 lists one photo-identification PDF covering Crozet
and Kerguelen. The version metadata returned no license name.
We inspected only the listing. The other five entries concern Kogia
mortality, dwarf sperm whale sonar and shark bites, including versions.

No new qualifying pair identified. This is a limited title and
metadata screen with a methods check, not an inventory of private
holdings or the contents of every occurrence download. No sensor
files or figures redistributed. We still need continuous raw sound
and synchronized depth on both wearers, verified caller identities
and click arrivals across dives.

## Replay in a scratch directory

Check pages 2–3 and the data availability statement on page 7 of
the linked paper. Live catalogue counts can change.

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND ("South Africa" OR "South African" OR "Marion Island" OR "Prince Edward Islands" OR "Crozet" OR "Kerguelen") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
curl -fsSL --max-time 70 'https://api.figshare.com/v2/articles/1414472/versions/2' > crozet
curl -fsSL --max-time 70 'https://api.crossref.org/works/10.1016/j.marenvres.2025.107805' > paper
python3 - <<'PY'
import json
d = json.load(open('titles.json'))
rows = d['data']
assert d['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    print(r['id'], r['attributes']['titles'][0]['title'])
a = json.load(open('crozet'))
print(a['doi'], a['license'], [x['name'] for x in a['files']])
p = json.load(open('paper'))['message']
print(p['title'], p['author'][0]['family'], p['published'])
PY
```
