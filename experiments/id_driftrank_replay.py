"""Last panel, untouched by #1668, #1677 or initial #1679 models."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import id_driftrank as m

used = {r[2] for r in list(m.data.chosen())+list(m.data.chosen(True))+list(m.extra())}
rows = [r.split() for r in (m.voice/'shared-repeat.sha256').read_text().splitlines()
        if r.split()[2] not in used]
assert len(used)==83 and len(rows)==136
if sys.argv[4]=='build':
    m.data.folder = m.folder
    sys.argv.append('--wide')
    part,total = map(int,sys.argv[5:7])
    selected = rows[part::total]
    for r in selected:
        m.prepare(r)
        m.extract([r],m.folder/(r[2]+'.csv'))
else:
    base = m.read(sys.argv[5])
    table = {}
    for r in rows:
        table.update(m.read(m.folder/(r[2]+'.csv')))
    assert not set(table)&set(base)
    import numpy as np
    print('attempts calls correct other replacement')
    for test in (4,17):
        train = np.vstack([v for v in base.values() if v[0,0]!=test])
        train = train[train[:,5]>=0]
        y = (abs(train[:,4]-train[:,5])<=96).astype(float)
        cols = list(range(10))
        model = (cols,m.fit(train[:,6:],y))
        print('held',test,'files',sum(int(r[1])==test for r in rows),
              'supported',sum(v[0,0]==test for v in table.values()))
        results = [(m.drift.day(name),d,r[:4]) for name,v in table.items() if v[0,0]==test
                   for d,r in m.evaluate(v,[model]*3)]
        for label,subset in [('disjoint',[r for r in results if r[1]]),('all',results)]:
            m.report(label,subset)
            for day in sorted({r[0] for r in subset}):
                m.report(day,[r for r in subset if r[0]==day])
