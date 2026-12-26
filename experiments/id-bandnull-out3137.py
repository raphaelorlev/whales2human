"""Re-extract held-out triples only. Share fitted coefficients across both readings."""
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np


def helper(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def predictions(tables,folder,driver):
    risk = helper(driver,'6134917c1450bde9fd1ead573f314bbd6ee521fd115efee3f93351be533fce33')
    acoustic = helper(folder/'id-bandcopy-agree3137.py','1478f75fe43400d0f0e066f3a270b27a8125f32d70fd60fb5a291f656bd2a213')
    rows = risk['load'](folder)
    vectors = {k:acoustic['features'](acoustic['read'](tables,k)) for k in ('near','second-near')}
    out = []
    for field in sorted({r['field'] for r in rows}):
        train,test = risk['split'](rows,field)
        assert train and all(r['y'] is not None and r['field']!=field for r in train)
        common,second = [],[]
        for r in test:
            keys = [(r['encounter'],r[k]) for k in ('query','recent','older')]
            if not all(key in v for v in vectors.values() for key in keys):
                continue
            def features(v):
                q,a,b = (v[key] for key in keys)
                x,y = (acoustic['similarity'](q,j) for j in (a,b))
                return max(x,y),abs(x-y)
            assert np.max(abs(r['x'][-2:]-features(vectors['near'])))<1e-12
            x = r['x'].copy()
            x[-2:] = features(vectors['second-near'])
            common.append(r)
            second.append(dict(r,x=x))
        n = len(common)
        assert n
        # One call fits each model once on unchanged near training features.
        p = risk['predict'](train,common+second)
        assert np.allclose(p['context'][:n],p['context'][n:],rtol=0,atol=1e-14)
        for i,r in enumerate(common):
            out.append(dict(field=field,y=r['y'],context=p['context'][i],
                            near=p['sound'][i],second=p['sound'][i+n]))
    return rows,out


def summary(all_rows,common,scope,equal=False):
    fields = sorted({r['field'] for r in all_rows})
    resolved = [r for r in common if r['y'] is not None]
    unknown = [r for r in common if r['y'] is None]
    result = dict(scope=scope,weight='field' if equal else 'query',fields=len(fields),
                  n=len(common),missing=len(all_rows)-len(common),resolved=len(resolved),
                  outside=sum(r['y'] for r in resolved),unresolved=len(unknown))
    def avg(values,rows):
        if not rows:
            return ''
        if not equal:
            return float(np.mean(values))
        return float(np.mean([np.mean([v for r,v in zip(rows,values) if r['field']==f])
                              for f in sorted({r['field'] for r in rows})]))
    y = np.array([r['y'] for r in resolved])
    for name in ('context','near','second'):
        p = np.array([r[name] for r in resolved])
        assert np.all((0<p)&(p<1))
        result[name+'_loss'] = avg(-np.where(y,np.log(p),np.log1p(-p)),resolved)
        result[name+'_brier'] = avg((p-y)**2,resolved)
    result['second_gain'] = result['context_loss']-result['second_loss']
    for label,rows in [('resolved',resolved),('unresolved',unknown)]:
        a,b = [np.array([r[k] for r in rows]) for k in ('near','second')]
        result[label+'_mad'] = avg(abs(a-b),rows)
        result[label+'_up'] = int(sum((a<.5)&(b>=.5)))
        result[label+'_down'] = int(sum((a>=.5)&(b<.5)))
    return {k:format(v,'.6f') if isinstance(v,float) else v for k,v in result.items()}


if __name__=='__main__':
    folder = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    driver = Path(sys.argv[3]) if len(sys.argv)>3 else folder/'id-bandcopy-out3137.py'
    rows,common = predictions(Path(sys.argv[1]),folder,driver)
    out = [summary(rows,common,'all',eq) for eq in (False,True)]
    for f in sorted({r['field'] for r in rows}):
        for omit in (False,True):
            a,b = [[r for r in data if (r['field']==f)!=omit] for data in (rows,common)]
            for eq in ((False,True) if omit else (False,)):
                out.append(summary(a,b,('without_' if omit else '')+f,eq))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
