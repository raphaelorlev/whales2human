"""Fixed-triple cross-fitting of a single added #3137 sound score."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

base = Path(sys.argv[1])
here = Path(__file__).parent
pins = {'': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0', '-minutes': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8', '-encounters': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66'}


def local(file,pin):
    x = (base/file).read_bytes()
    assert sha256(x).hexdigest()==pin
    return list(csv.DictReader(x.decode().splitlines()))


def archive(suffix):
    src = (here / ('hawaii-codas'+suffix+'.csv')).read_bytes()
    assert sha256(src).hexdigest()==pins[suffix]
    return list(csv.DictReader(src.decode().splitlines()))


files = {Path(r['file']).stem for r in local('recordings.csv','9b12d8fa7bd8d8cd094ae4f3cc8543f165268ffd33a12b58908ed565c8df2e47')}
enc = {r['encounter']:r for r in archive('-encounters')}
mins = defaultdict(list)
for r in archive('-minutes'):
    mins[r['encounter']].append((float(r['start']),r['file']))
runs = defaultdict(list)
for r in archive(''):
    runs[r['encounter'],r['start']].append(r)


alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
sounds = {}
for r in local('near.csv','971554627355299e2fff600de86c58c3d72a89d99e16e1f24dff6f9a26889143'):
    row = np.array(list(map(alphabet.index,r['row'])),float)-32
    tone = np.array(list(map(alphabet.index,r['tone'])),float).reshape(-1,2)@[64,1]-2048
    sounds[r['encounter'],r['start']] = row,tone/np.linalg.norm(tone)


def acoustics(query,recent,older):
    # Reconstruct the signed margin in chronological order without using the answer.
    x,tone = sounds[query]
    x = x[2:-2]
    def match(ref):
        y,u = sounds[ref]
        windows = np.lib.stride_tricks.sliding_window_view(y,len(x))
        den = np.maximum(1e-9,np.linalg.norm(x)*np.linalg.norm(windows,axis=1))
        return np.max((windows@x)/den)/.28+(tone@u)/.08
    return round(float(match(recent)-match(older)),3)


def triple(r):
    e = r['encounter']
    keys = [(e,r[k]) for k in ('call','own_call','other_call')]
    assert all(len(runs[k])==1 for k in keys)
    rows = [runs[k][0] for k in keys]
    q = float(rows[0]['start'])
    assert abs(float(rows[0]['delay_ms'])-float(rows[1]['delay_ms']))<=.300001
    assert abs(float(rows[0]['delay_ms'])-float(rows[2]['delay_ms']))>=.999999
    age = [q-float(v['end']) for v in rows[1:]]
    assert min(age)>0 and age[0]!=age[1]
    assert all(round(x,2)==float(r[k]) for x,k in zip(age,('own_s','other_s')))
    order = np.argsort(age)
    names = [max((t,f) for t,f in mins[e] if t<=float(v['start']))[1] for v in rows]
    assert set(names)<=files
    assert len({enc[k[0]]['pair'].split()[0] for k in keys})==1
    field = enc[e]['field_encounter']
    assert field!='1706-58'
    y = int(order[0]==0)
    if 'turn' in r:
        assert y==1-int(r['turn'])
    else:
        assert not y
    features = []
    for i in order:
        level = abs(float(rows[0]['level_db'])-float(rows[i+1]['level_db']))
        features.extend([np.log1p(age[i]),int(age[i]>120),int(names[0]==names[i+1]),level])
    margin = acoustics(keys[0],keys[order[0]+1],keys[order[1]+1])
    # Check against the original score, oriented to own, only after reconstruction.
    s = float(r['score'])
    assert s!=0 and (s>0)==int(r['right'])
    assert margin==s*(2*y-1)
    return dict(day=e[:10],field=field,dates={x.split('_')[1] for x in names},
                runs=set(keys),y=y,x=features+[margin],raw=int(s>0),
                channel=enc[e]['pair'].split()[0])


def panel(file,digest):
    return [triple(r) for r in local(file,digest) if r['score']]


primary = panel('every-case.csv','a692a83c59cdc6f1c050e1012c920a56d76bae3218a75fbb2fcaa21715c55434')
clock = panel('clock-every-case.csv','d65aff42d08d79a4e257a978a8335192e2bb7e2e8a9d0389d5225fee43553cc7')
assert (len(primary),sum(r['raw'] for r in primary),sum(r['y'] for r in primary))==(240,185,205)
assert (len(clock),sum(r['raw'] for r in clock))==(123,85)


def fit(train,test,k):
    x,z = [np.array([r['x'][:k] for r in rows]) for rows in (train,test)]
    y = np.array([r['y'] for r in train])
    mean,sd = x.mean(axis=0),x.std(axis=0)
    sd[sd==0] = 1
    x,z = [np.column_stack((np.ones(len(t)),(t-mean)/sd)) for t in (x,z)]

    def objective(b):
        v = x@b
        return (np.logaddexp(0,(1-2*y)*v).sum()+.5*(b[1:]@b[1:]),
                x.T@(expit(v)-y)+np.r_[0,b[1:]])

    result = minimize(objective,np.zeros(k+1),method='BFGS',jac=True,options={'gtol':1e-8})
    assert np.max(abs(result.jac))<1e-5
    return z@result.x


def summary(label,day,rows):
    y = np.array([r['y'] for r in rows])
    out = dict(panel=label,day=day,n=len(rows),recent=int(y.sum()),sound=sum(r['raw'] for r in rows),
               recent_file=sum(r['x'][2] for r in rows),older_file=sum(r['x'][6] for r in rows),
               both_file=sum(r['x'][2]*r['x'][6] for r in rows),
               older_over120=sum(r['x'][5] for r in rows))
    hits = []
    for model in ('base','plus'):
        v = np.array([r[model] for r in rows])*(2*y-1)
        h = (np.sign(v)+1)/2
        hits.append(h)
        out[model+'_loss'] = round(np.logaddexp(0,-v).mean(),8)
        out[model+'_correct'] = h.sum()
        out[model+'_switches'] = h[y==0].sum()
    out['gain'] = np.maximum(0,hits[1]-hits[0]).sum()
    out['lost'] = np.maximum(0,hits[0]-hits[1]).sum()
    return out


report = []
for label,rows in [('primary',primary),('clock',clock)]:
    for day in sorted({r['day'] for r in rows}):
        test = [r for r in rows if r['day']==day]
        field = {r['field'] for r in test}
        dates = set.union(*(r['dates'] for r in test))
        calls = set.union(*(r['runs'] for r in test))
        train = [r for r in primary if r['day']!=day and r['field'] not in field
                 and not r['dates']&dates and not r['runs']&calls]
        for name,k in [('base',8),('plus',9)]:
            for r,v in zip(test,fit(train,test,k)):
                r[name] = v
        report.append(dict(**summary(label,day,test),train=len(train)))
    report.append(dict(**summary(label,'all',rows),train=''))
    parts = [r for r in report if r['day']!='all' and r['panel']==label]
    scores = np.array([[r[k+'_loss'] for k in ('base','plus')] for r in parts])
    delta = scores[:,0]-scores[:,1]
    omit = (delta.sum()-delta)/(len(delta)-1)
    print(label,scores.mean(0),delta.mean(),omit.min(),omit.max(),len(parts))
with (here/'id-bandnull-nuisance.csv').open('w',newline='') as f:
    out = csv.DictWriter(f,fieldnames=report[0],lineterminator='\n')
    out.writeheader()
    out.writerows(report)
