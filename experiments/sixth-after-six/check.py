"""Independent raw-row recount using tag day codes and decimal times."""
import csv
import sys
from decimal import Decimal as D
from collections import defaultdict

groups = defaultdict(list)
by_day = defaultdict(list)
with open(sys.argv[1]) as f:
    for i, r in enumerate(csv.DictReader(f), 2):
        tag = r['Tag']
        if tag[2:] not in '106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b'.split():
            continue
        if r['Focal'] not in ('1.0', '0.0'):
            continue
        n = int(float(r['nClicks']))
        gaps = tuple(D(r['ICI'+str(j)]) for j in range(1, min(n, 41)))
        span = sum(gaps) if len(gaps)==n-1 and min(gaps)>0 else D(r['Duration'])
        start = D(r['TsTo'])
        groups[tag, r['REC']].append((start, i, start+span, n, r['Focal']=='1.0'))
        if r['Focal']=='1.0':
            by_day[tag[:5], n].append((tag, i, gaps))

bad = {i for rows in by_day.values() for tag, i, g in rows
       for other, _, h in rows if tag != other and
       max(abs(a-b) for a, b in zip(g, h)) < D('.002')}
for margin in (0, D('.5')):
    found = {}
    for rows in groups.values():
        previous = None
        for start, i, end, n, focal in sorted(rows):
            if not focal:
                continue
            if previous and n >= 5 and i not in bad and previous[1] not in bad:
                left = previous[0]
                if 0 < start-left <= 30:
                    cues = [(e, j) for s, j, e, _, b in rows
                            if not b and left < s and e < start]
                    if cues and start-max(cues)[0] >= margin:
                        found[i] = (max(cues)[1], int(n > 5))
            previous = (end, i)
    expected = {}
    active = False
    with open(sys.argv[2]) as predictions:
        for line in predictions:
            if ' Counter(' in line and line[0].isdigit():
                active = line.startswith(str(margin)+' Counter')
            if active and line.startswith('201') and line.split()[-1] in ('hit', 'miss'):
                t = line.split()
                expected[int(t[1])] = (int(t[2]), int(t[5]))
    print(margin, len(found), sum(y for _, y in found.values()), found == expected)
    assert found == expected
