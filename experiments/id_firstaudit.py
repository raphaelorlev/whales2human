"""Audit top ranks at the first two-eligible abstention in each failed block."""
from collections import Counter, defaultdict
import csv
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from id_seedmask_verify import starts, base, al, ble, fit, OUT

fields = ('blocks','abstain','true','rival','outside','tie','seed_true','seed_rival','seed_tie')


def winner(values, names):
    return 'tie' if values.count(max(values))>1 else names[values.index(max(values))]


def audit(t, labels, blocks, predict, raw):
    band,env = al.preprocess_bandpass_env(raw)
    states,errors = base.run_causal_mono_tracker(t,None,'ICI')

    @lru_cache(None)
    def feature(i):
        return base.extract_click_mono_features(t[i],raw,band,env)

    def pair(i,j):
        timing = base.compute_ici_pair_features(t[i],t[j],t,states[i],states[j],errors[j])
        level,spec,_ = base.compute_non_ici_pair_features(feature(i),feature(j))
        return np.concatenate((timing,level,spec))

    counts = Counter(blocks=len(blocks))
    for start,initial,truth,record in blocks:
        ids = [labels[h[0]] for h in initial]
        for j,y,logged in zip(range(start,start+5),truth,record,strict=True):
            past = [np.flatnonzero(labels[:j]==a)[-2:][::-1] for a in ids]
            valid = all(.05<=t[j]-t[i]<=2.5 for h in past for i in h)
            pred = OUT
            if valid:
                x = np.array([[pair(i,j) for i in h] for h in past])
                p = predict(dict(x=x[None],k=np.array([2])))[0,:2].tolist()
                if max(p)>=.95:
                    pred = p.index(max(p))
            assert pred==logged
            if pred==y:
                continue
            if valid and pred==OUT and y!=OUT:
                counts['abstain'] += 1
                values = [p[y],p[1-y]]
                counts['seed_'+winner(values,['true','rival'])] += 1
                counts[winner(values+[1-sum(p)],['true','rival','outside'])] += 1
            break
    return counts


def recount(root, log):
    with log.open() as f:
        rows = [r for r in csv.DictReader(f) if r['k']=='2']
    records = {(r['site'],r['date'],r['filename'],int(r['start'])):r for r in rows}
    assert len(records)==len(rows)==2292
    data = fit.read(root/'many')
    models = {s:fit.fit(list(data[s].values()),20,'weight') for s in ('BLE','SAV')}
    daily = defaultdict(Counter)
    for repeat, manifest, sha, archive, raw in (
        (False,al.HOLDOUT_MANIFEST,here/'adeon-listener.sha256','adeonline-data','ADEON'),
        (True,ble.manifest(),ble.source/'audio.sha256','ble-rep','ADEON1152')
    ):
        hashes = al.load_sha256_map(sha)
        for sp in manifest:
            site = 'repeat' if repeat else sp.site
            day = sp.date_utc
            if day not in data[site]:
                continue
            key = Path(sp.filename).stem if repeat else day
            with np.load(root/archive/(key+'.npz'),allow_pickle=False) as record:
                t,labels,q = (record[k] for k in ('times','labels','q'))
            blocks = []
            for j,initial,y in starts(t,labels,q):
                if len(initial)==2:
                    r = records.pop((site,day,sp.filename,j))
                    assert y==tuple(map(int,r['truth'])) and r['masked']==r['full']
                    blocks.append((j,initial,y,tuple(map(int,r['full']))))
            model = models['BLE' if site=='SAV' else 'SAV']
            results = daily[site,day]
            if blocks:
                signal = al.load_flac_4ch(root/raw/sp.filename,hashes[sp.filename])[:,0].copy()
                results.update(audit(t,labels,blocks,model,signal))
    assert not records
    return daily


def summary(daily):
    for group in ('BLE','SAV','original','repeat'):
        days = {d:c for (g,d),c in daily.items() if g==group or (group=='original' and g!='repeat')}
        total = sum(days.values(),Counter())
        if group in ('original','repeat'):
            assert (total['blocks'],total['abstain'])==dict(original=(840,657),repeat=(1452,1173))[group]
        for label,c in [('all',total),*sorted(days.items()),*(('omit-'+d,total-days[d]) for d in sorted(days))]:
            assert c['abstain']==sum(c[k] for k in fields[2:6])==sum(c[k] for k in fields[6:])
            yield dict(group=group,subset=label,**{k:c[k] for k in fields})


if __name__=='__main__':
    rows = list(summary(recount(*map(Path,sys.argv[1:]))))
    with (here/'id-firstaudit.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
