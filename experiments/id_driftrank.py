"""Cross-drift prediction of stereo returns from channel one."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import numpy as np
from scipy import signal, optimize, special
folder,voice,search = map(Path,sys.argv[1:4])
sys.path[:0] = [str(voice),str(search)]
import id_driftvoice_data as data
from id_driftvoice import trials,drift
from drift_mono import FS,load,options,spectra,select


def extra():
    used = {r[2] for flag in [False,True] for r in data.chosen(flag)}
    by_day = defaultdict(list)
    for line in (voice/'shared-repeat.sha256').read_text().splitlines():
        r = line.split()
        by_day[r[2][-20:-12]].append(r)
    for day,rows in sorted(by_day.items()):
        group = sorted(rows,key=lambda r:r[2])
        for i in sorted({1,len(rows)-2}):
            if 0<=i<len(rows) and group[i][2] not in used:
                yield group[i]


def prepare(row):
    path = data.download(row)
    dest = path.with_suffix('.npz')
    if not dest.exists():
        data.shared_audio.build(path,dest)
    print(path.name,flush=True)


if __name__=='__main__' and sys.argv[4]=='prepare':
    data.folder = folder
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(prepare,extra()))
    sys.exit()


def features(x,v,marks,candidates):
    early = marks-54*FS
    gaps = np.diff(marks)
    tol = max(2880,2*np.median(abs(gaps-np.median(gaps))))
    z = spectra(x,np.r_[early,[p-54*FS for _,p,_ in candidates]].astype(int))
    dist = np.linalg.norm(z-np.median(z[:4],axis=0),axis=1)
    radius = 2*np.median(dist[:4])
    refs = v[early[:,None]+np.arange(-48,48)]
    refs /= np.maximum(np.linalg.norm(refs,axis=1,keepdims=True),1e-16)
    def level(j):
        a = x[j-384:j+384]
        return 20*np.log10(abs(a-a.mean()).max()+1e-12)
    baseline = np.median([level(j) for j in early])
    for (e,p,ok),d in zip(candidates,dist[4:]):
        assert ok is None or ok==(d<=radius)
        j = p-54*FS
        w = np.lib.stride_tricks.sliding_window_view(v[j-72:j+72],96)
        w = w/np.maximum(np.linalg.norm(w,axis=1,keepdims=True),1e-16)
        scores = (refs@w.T).max(1)
        bg = np.r_[v[j-1968:j-48],v[j+48:j+1968]]
        prominence = 10*np.log10((np.mean(v[j-48:j+48]**2)+1e-20)/(np.mean(bg**2)+1e-20))
        yield [p,e,e/tol,d,d/max(radius,1e-12),np.median(scores),min(scores),max(scores),
               level(j),abs(level(j)-baseline),prominence]


def windows(audio,start,hist):
    if '--wide' not in sys.argv:
        yield from options(audio,start,hist)
        return
    _,peaks = audio
    for marks in hist:
        gaps = np.diff(marks)
        typical = np.median(gaps)
        tol = max(14400,2*np.median(abs(gaps-typical)))
        forecast = marks[-1]+typical
        candidates = peaks[(peaks>hist[0,-1]+4800)&(peaks<=marks[-1]+144000)&(abs(peaks-forecast)<=tol)]
        yield sorted((int(abs(p-forecast)),int(p),None) for p in candidates)


def extract(rows,path):
    import csv
    with path.open('w') as f:
        out = csv.writer(f)
        out.writerow('file station trial disjoint side target peak'.split()+[f'x{i}' for i in range(10)])
        for _,station,name,*_ in rows:
            src = folder/name
            batch = sorted(trials(src.with_suffix('.npz')),key=lambda r:r[4][r[0][-1]])
            if not batch:
                continue
            x,peaks = load(src,54)
            v = signal.sosfilt(signal.butter(4,[3500,24000],fs=FS,btype='bandpass',output='sos'),x)
            end = -1
            for i,(a,b,ia,ib,t) in enumerate(batch):
                hist = t[[a,b]]
                independent = hist.min()>end
                if independent:
                    end = max(t[ia],t[ib])
                for k,group in enumerate(windows((x,peaks),54,hist)):
                    for r in list(features(x,v,hist[k],group)) or [[-1]+[0]*10]:
                        out.writerow([src.stem,station,i,int(independent),k,t[[ia,ib][k]],*r])
            f.flush()


if __name__=='__main__' and sys.argv[4] in ('base','extra'):
    extract(list(data.chosen())+list(data.chosen(True)) if sys.argv[4]=='base' else extra(),Path(sys.argv[5]))
    sys.exit()


def fit(x,y):
    mu,sd = x.mean(0),x.std(0)
    z = (x-mu)/sd
    def objective(w):
        s = z@w[1:]+w[0]
        loss = np.logaddexp(0,s).sum()-s@y+(w[1:]@w[1:])/2
        diff = special.expit(s)-y
        return loss,np.r_[diff.sum(),z.T@diff+w[1:]]
    opt = optimize.minimize(objective,np.zeros(z.shape[1]+1),jac=True,
                            method='L-BFGS-B',options=dict(ftol=1e-14,gtol=1e-8))
    assert opt.success and abs(opt.jac).max()<.001
    return mu,sd,opt.x


def read(path):
    import csv
    rows = defaultdict(list)
    with open(path) as f:
        for name,*v in list(csv.reader(f))[1:]:
            rows[name].append(list(map(float,v)))
    return {name:np.array(v) for name,v in rows.items()}


def evaluate(v,models):
    x = v[:,6:]
    probs = []
    for cols,(mu,sd,w) in models:
        probs.append(special.expit(((x[:,cols]-mu)/sd)@w[1:]+w[0]))
    probs += [np.where(x[:,3]<=1,x[:,4],-2),x[:,4]]
    scores = np.stack(probs)
    cutoffs = [.9,.9,.9,.8,-1.]
    result = []
    for tid in np.unique(v[:,1]):
        ix = np.flatnonzero(v[:,1]==tid)
        ref = [int(v[ix[v[ix,3]==k][0],4]) for k in (0,1)]
        out = []
        for prob,cut in zip(scores,cutoffs):
            groups = [sorted((-prob[i],int(v[i,5]),True) for i in ix
                             if v[i,3]==k and v[i,5]>=0 and prob[i]>=cut) for k in (0,1)]
            picks = select(groups)
            pair = []
            for k,p in enumerate(picks):
                pair.append([int(bool(p)),int(p and abs(p[0]-ref[k])<=96 or 0),
                             int(p and abs(p[0]-ref[1-k])<=96 or 0),
                             int(bool(select(groups,remove=ref[k])[k])),p[1] if p else np.inf])
            out.append(pair)
        result.extend((v[ix[0],2],r) for r in np.array(out).transpose(1,0,2))
    arr = np.stack([r for _,r in result])
    cap = int(min(arr[:,0,0].sum(),arr[:,-1,0].sum()))
    matched = np.zeros_like(arr[:,[0,-1],:2])
    for j,k in enumerate([0,-1]):
        idx = np.argsort(arr[:,k,4],kind='stable')[:cap]
        matched[idx,j] = arr[idx,k,:2]
    for (disjoint,r),m in zip(result,matched):
        yield disjoint,np.r_[r[:4,:4].flatten(),m.flatten()].astype(int)


def report(title,rows):
    if rows:
        print(title,len(rows),*np.sum([r[-1] for r in rows],axis=0))


if __name__=='__main__':
    assert sys.argv[4]=='score'
    base,new = map(read,sys.argv[5:7])
    assert not set(base)&set(new)
    print('attempts, calls correct other replacement for full noWave noLevel waveGate, then matched calls hits for full and waveform')
    for test in (4,17):
        train = np.vstack([v for v in base.values() if v[0,0]!=test])
        train = train[train[:,5]>=0]
        y = (abs(train[:,4]-train[:,5])<=96).astype(float)
        print('test',test,'training peaks and hits',len(y),int(y.sum()))
        models = [(c,fit(train[:,6:][:,c],y)) for c in [list(range(10)),[0,1,2,3,7,8,9],list(range(7))]]
        print('weights',*np.round(models[0][1][-1],5))
        for title,table in [('base',base),('extra',new)]:
            rows = [(drift.day(name),d,r) for name,v in table.items() if v[0,0]==test
                    for d,r in evaluate(v,models)]
            report(title,rows)
            report('disjoint',[r for r in rows if r[1]])
            for day in sorted({r[0] for r in rows}):
                report(day,[r for r in rows if r[0]==day])
