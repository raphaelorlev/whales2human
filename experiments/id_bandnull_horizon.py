"""Coverage only for a common 300 s history."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from collections import Counter
from pathlib import Path
import sys


def load(data,digest):
    assert sha256(data).hexdigest()==digest
    return list(csv.DictReader(data.decode().splitlines()))


here = Path(__file__).parent
calls = load((here/'hawaii-codas.csv').read_bytes(),
             '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
original = load(Path(sys.argv[1],'every-case.csv').read_bytes(),'a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
fixed = load((here/'id-bandcopy-sound-queries.csv').read_bytes(),'744065f10beb8463b29f66a43802d3421369c9584dc99bd3be6f2cb53544013d')
ends = defaultdict(list)
for r in calls:
    ends[r['encounter'],r['start']].append(Decimal(r['end']))


def end(e,q):
    value, = ends[e,q]
    return value


clock = load(Path(sys.argv[1],'clock-every-case.csv').read_bytes(),
             'd65aff42d08d79a4e257a978a8335192e2bb7e2e8a9d0389d5225fee43553cc7')
fields = {r['encounter']: r['field_encounter'] for r in load(
    (here/'hawaii-codas-encounters.csv').read_bytes(),
    '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')}



def key(r):
    return r['encounter'],r['query']


def archive(data):
    tab = {(r['encounter'],r['call']): {r['own_call'],r['other_call']} for r in data}
    assert len(tab)==len(data)
    return tab


primary = archive([r for r in original if r['score']])
allprimary = archive(original)
rule4 = archive(clock)
seen = {(r['encounter'],r[k]) for r in original+clock for k in ('call','own_call','other_call')}
short,long = [{key(r):r for r in fixed if r['window']==w} for w in ('120','300')]
assert short.keys()==long.keys() and len(fixed)==2*len(short)
counts = Counter()
for k,r in long.items():
    prev = short[k]
    if prev['older']:
        assert all(prev[j]==r[j] for j in ('recent','older','label','missing','score'))
    if r['label'] not in ('stay','turn'):
        continue
    e,q = k
    a,b = r['recent'],r['older']
    assert end(e,b)<end(e,a)<Decimal(q)<=end(e,b)+300
    old = sum(Decimal(q)-end(e,t)>120 for t in (a,b))
    assert bool(prev['older'])==(old==0)
    def kind(table):
        return 'absent' if k not in table else 'same' if table[k]=={a,b} else 'changed'
    if k not in allprimary:
        if r['label']=='turn':
            assert kind(rule4)=='same' and any((x['encounter'],x['call'])==k and x['score'] for x in clock)
        else:
            assert k not in rule4 and any(e==x['encounter'] and q in (x['own_call'],x['other_call'])
                                          and x['score'] for x in clock)
    counts[r['date'],fields[e],old,int(bool(r['score'])),kind(primary),int(k not in allprimary),
           kind(rule4),int(k not in seen),r['label']]+=1
with Path(__file__).with_name('id-bandnull-horizon.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow('date field older_than_120 scored primary new_query rule4 new_any_role label n'.split())
    for k,n in sorted(counts.items()):
        w.writerow((*k,n))
