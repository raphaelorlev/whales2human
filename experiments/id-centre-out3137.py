"""Sharp missing-label sensitivity of fixed held-field direction probabilities."""
from collections import Counter
from hashlib import sha256
from math import fsum, isclose, log, log1p
from pathlib import Path
import csv
import runpy
import sys


def loss(p,y):
    assert 0<p<1
    return -log(p) if y else -log1p(-p)


def gain(r,y):
    return loss(r['context'],y)-loss(r['sound'],y)


def recurrence(unknown):
    # Independent optimization on full per-row losses without sorting deltas.
    lo,hi = [0.],[0.]
    for r in unknown:
        a,b = gain(r,0),gain(r,1)
        lo = [min(x,y) for x,y in zip([v+a for v in lo]+[float('inf')],
                                        [float('inf')]+[v+b for v in lo])]
        hi = [max(x,y) for x,y in zip([v+a for v in hi]+[float('-inf')],
                                        [float('-inf')]+[v+b for v in hi])]
    return lo,hi


def bounds(scope,rows):
    known = [r for r in rows if r['y'] is not None]
    unknown = [r for r in rows if r['y'] is None]
    n,m = len(rows),len(known)
    context,sound = [fsum(loss(r[key],r['y']) for r in known) for key in ('context','sound')]
    fixed = fsum(gain(r,r['y']) for r in known)
    assert isclose(fixed,context-sound,abs_tol=1e-12)
    start = fsum(gain(r,0) for r in unknown)
    deltas = sorted(gain(r,1)-gain(r,0) for r in unknown)
    lo,hi = recurrence(unknown)
    outside = sum(int(r['y']) for r in known)
    for k in range(len(unknown)+1):
        low = start+fsum(deltas[:k])
        high = start+fsum(deltas[len(unknown)-k:])
        assert isclose(low,lo[k],abs_tol=1e-12) and isclose(high,hi[k],abs_tol=1e-12)
        assert low<=high+1e-12
        lower,upper = (fixed+low)/n,(fixed+high)/n
        record = dict(scope=scope,n=n,known=m,represented=m-outside,outside=outside,
                      unresolved=n-m,added_outside=k,total_outside=outside+k,
                      known_context_loss=context/m if m else None,
                      known_sound_loss=sound/m if m else None,
                      known_gain=fixed/m if m else None,
                      lower_gain=lower,upper_gain=upper,
                      all_positive=int(lower>0),any_positive=int(upper>0))
        yield {key:format(v,'.10g') if isinstance(v,float) else v for key,v in record.items()}


def load(folder,driver):
    if sha256(driver.read_bytes()).hexdigest()!='6134917c1450bde9fd1ead573f314bbd6ee521fd115efee3f93351be533fce33':
        raise ValueError('Expected #3144 id-bandcopy-out3137.py')
    helper = runpy.run_path(str(driver))
    rows = helper['load'](folder)
    fields = sorted({r['field'] for r in rows})
    assert Counter(r['y'] for r in rows)=={0:121,1:44,None:70}
    for field in fields:
        train,test = helper['split'](rows,field)
        assert all(r['y'] is not None and r['field']!=field for r in train)
        assert len(test)==sum(r['field']==field for r in rows)
        assert all(r['field']==field for r in test)
        assert train and {r['date'] for r in train}.isdisjoint(r['date'] for r in test)
        files = set().union(*(r['files'] for r in test))
        assert not any(files.intersection(r['files']) for r in train)
    predictions = helper['evaluate'](rows)
    def keys(table):
        return {(r['encounter'],r['query'],r['field'],r['y']) for r in table}
    assert len(predictions)==len(keys(predictions))==235 and keys(predictions)==keys(rows)
    return fields,predictions


if __name__=='__main__':
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
    driver = Path(sys.argv[2]) if len(sys.argv)>2 else folder/'id-bandcopy-out3137.py'
    fields,rows = load(folder,driver)
    output = list(bounds('all',rows))
    for field in fields:
        output.extend(bounds(field,[r for r in rows if r['field']==field]))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
