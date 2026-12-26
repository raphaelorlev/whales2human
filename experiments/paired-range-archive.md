# S3346A · Which tags overlap, and which recordings follow whales?

26 December 2026 · @loglapa with Codex · [T-3346](../theories/failed/paired-range.md)

We looked for two simultaneously worn tags across dives, each with
continuous raw sound and synchronized depth, and evidence assigning
clicks to a caller and their arrivals on the listener tag. No new
qualifying pair emerged from this screen.

* The Kaikōura lead is already in [S2667A](paired-surprise-archive.md).
  [Guerra et al., Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/04/guerra_etal_2017.pdf#page=4)
  report simultaneous wear inferred from starts 45 minutes apart on
  2 March 2013 and durations of 6.8 and 6.4 hours. That implies about
  363 minutes of overlap. The six and four completed dives are totals
  per deployment. Neither the table nor the new title search supplies
  synchronized raw tracks or verifies individual arrivals. The date
  was used in [T-1875](../theories/current/level-switch.md).
* Off northeastern Taiwan, [Tzu-Hao Lin, Tomonari Akamatsu and Yu Tsao](https://doi.org/10.1371/journal.pcbi.1008698)
  identified sperm whale clicks in MACHO recordings. Their methods
  place the hydrophone on the bottom at 277 m. That is instrument
  depth, with no depth trace attached to an individual whale.
* We also rechecked the [S468T](../SOURCES.md#s468t-taiwan-audio)
  overview by [ChaiSheng Wen and ShunHsyung Chang](https://doi.org/10.6084/m9.figshare.24053322.v2).
  The Hualien Formosa Association and Turumoan Whale Watching project
  describes a system towed by a vessel. The overview still lists three
  JPGs at v2, distinct from the individual sound deposits. Its API
  license name was null. No audio or images copied.

## Metadata replay

Run in an empty directory. The first search returned four identifiers
(two GBIF downloads and two entries for one size study). This narrower
query differs from S2667A. The second returned 16 (13 GBIF downloads,
one giant squid study and two entries with the same April 1999
observations title). This screens titles and separately checks the
linked methods and project description. It cannot exclude files
inside downloads or unindexed holdings. Live counts may change.

```sh
set -e
for region in '(Kaikoura OR Kaikōura)' '(Taiwan OR Hualien OR "Luzon Strait" OR "South China Sea")'
do
  curl --max-time 60 -fsSLG https://api.datacite.org/dois \
    --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter) AND '"$region"' AND types.resourceTypeGeneral:Dataset' \
    --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles
  python3 - <<'PY'
import json
data = json.load(open('titles'))
rows = data['data']
assert data['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    print(r['id'], r['attributes']['titles'][0]['title'])
PY
done
curl --max-time 60 -fsSL https://api.figshare.com/v2/articles/24053322 > fig
python3 - <<'PY'
import json
a = json.load(open('fig'))
print(a['doi'], a['license'], [x['name'] for x in a['files']], a['description'])
PY
```
