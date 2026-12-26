"""Independent block, feedback and outcome reconstruction for the #1584 ablation.

Use the original Weight learner and low-level feature extractors. Never
import either rollout. Optionally compare a local block log without
writing any mark positions. Run from the repository root with -IB.
"""
from collections import defaultdict
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from id_adeonline_extract import al, base
import id_adeonline_ble as ble
import id_many as fit
OUT = fit.OUT


def starts(times, labels, queries):
    # Rebuild #1570 qualification backwards, including ineligible newest tracks.
    end = -1
    reserved = set()
    rebuilt = []
    for j in range(len(times)):
        history = {}
        for i in range(j-1, -1, -1):
            if times[j]-times[i] > 2.5:
                break
            history.setdefault(labels[i], []).append(i)
        recent = list(history)[:2]
        ids = [a for a, v in history.items() if len(v)>=2 and times[j]-times[v[0]]>=.05]
        if len(recent)<2 or recent != ids[:2]:
            continue
        marks = [i for a in recent for i in history[a][:2]]
        rebuilt.append(marks+[j])
        if j+5>len(times) or min(marks)<=end:
            continue
        end = j+4
        initial = [history[a][:2] for a in ids]
        used = set(range(j,j+5)).union(*initial)
        if reserved & used:
            continue
        reserved |= used
        truth = tuple(ids.index(a) if a in ids else OUT for a in labels[j:j+5])
        yield j, initial, truth
    np.testing.assert_array_equal(np.array(rebuilt).reshape(-1,5),queries)


def replay(stream, raw, predict):
    times = stream['times']
    blocks = list(starts(times,stream['labels'],stream['q']))
    if not blocks:
        return
    band,env = al.preprocess_bandpass_env(raw)
    states,errors = base.run_causal_mono_tracker(times,None,'ICI')

    @lru_cache(None)
    def feature(i):
        return base.extract_click_mono_features(times[i],raw,band,env)

    @lru_cache(None)
    def pair(i,j):
        timing = base.compute_ici_pair_features(times[i],times[j],times,states[i],states[j],errors[j])
        level,spec,_ = base.compute_non_ici_pair_features(feature(i),feature(j))
        return np.concatenate((timing,level,spec))

    def arm(start, initial):
        histories = [list(v) for v in initial]
        for j in range(start,start+5):
            valid = [index for index,v in enumerate(histories)
                     if .05<=times[j]-times[v[0]] and times[j]-times[v[1]]<=2.5]
            chosen = OUT
            if len(valid)>=2:
                pairs = [[pair(i,j) for i in histories[index]] for index in valid]
                probabilities = predict(dict(k=np.array([len(valid)]),x=np.array([pairs])))[0]
                best = np.argmax(probabilities)
                if probabilities[best]>=.95:
                    chosen = valid[best]
                    histories[chosen] = [j,histories[chosen][0]]
            yield chosen

    for j,initial,y in blocks:
        masked = tuple(arm(j,initial[:2]))
        full = tuple(arm(j,initial))
        assert len(initial)>2 or masked==full
        yield j, len(initial), y, masked, full


def reconstruct(root):
    data = fit.read(root/'many')
    models = {s: fit.fit(list(data[s].values()),20,'weight') for s in ('BLE','SAV')}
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
                stream = {k:record[k] for k in ('times','labels','q')}
            signal = al.load_flac_4ch(root/raw/sp.filename,hashes[sp.filename])[:,0].copy()
            model = models['BLE' if site=='SAV' else 'SAV']
            for row in replay(stream,signal,model):
                yield (site,day,sp.filename,*row)


def score(rows, arm, step=0):
    y = np.array([r[5] for r in rows])
    p = np.array([r[arm] for r in rows])
    if step:
        y,p = y[:,[step-1]],p[:,[step-1]]
    issued = p!=OUT
    return (len(y),((p==y)&issued).sum(),issued.sum(),(issued&(y==OUT)).sum(),
            (y==OUT).sum(),np.all(y==p,axis=1).sum())


def digest(rows):
    return sha256(''.join('|'.join(map(str,r[:5]))+'|'+'|'.join(''.join(map(str,a))
        for a in r[5:])+'\n' for r in sorted(rows)).encode()).hexdigest()


def check(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r[0]].append(r)
        groups[r[1]].append(r)
        if r[0]!='repeat':
            groups['original'].append(r)
    for row in (here/'id-many-roll.txt').read_text().splitlines():
        name,method,step,*expected = row.split()
        if method!='weight':
            continue
        if '-omit-' in name:
            group,day = name.split('-omit-')
            sub = [r for r in groups[group] if r[1]!=day]
        else:
            sub = groups[name]
        assert score(sub,7,int(step))==tuple(map(int,expected)), (name,step)
    print('All historical Weight rows verified')
    for key in ('BLE','SAV','original','repeat'):
        sub = groups[key]
        wins = sum(r[5]==r[7]!=r[6] for r in sub)
        losses = sum(r[5]==r[6]!=r[7] for r in sub)
        print(key,'two',sum(r[4]==2 for r in sub),'wins losses',wins,losses)
        for arm in (6,7):
            print(('masked','full')[arm-6], *score(sub,arm))


if __name__=='__main__':
    rows = list(reconstruct(Path(sys.argv[1])))
    check(rows)
    print('Ordered decision digest',digest(rows))
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open() as f:
            log = [(r['site'],r['date'],r['filename'],int(r['start']),int(r['k']),
                    *(tuple(map(int,r[k])) for k in ('truth','masked','full')))
                   for r in csv.DictReader(f)]
        assert sorted(rows)==sorted(log)
        print('Matched all',len(log),'local records')
