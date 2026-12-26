"""After scoring, trace inserted peaks in formerly uninterrupted histories."""
from collections import Counter
from pathlib import Path
import argparse
import sys
import numpy as np
import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import HERE, FS, ANGLE, prepare, read, rows, anchors, calibration, hear, sets, matches
from recent import candidates, recent


def trace(reference, original, other, ids, strong, new):
    clean = sets(reference, ids, strong)[1]
    same, second = matches(new, original), matches(new, other)
    broken, details = set(), []
    for j,t in enumerate(new.t):
        k = np.searchsorted(reference.t,t) - 1
        if k < 0 or k+1 >= len(reference.t):
            continue
        left, right = reference.t[k:k+2]
        if not left+16 < t < right-16:
            continue
        v = (right-t)*reference.u[k]+(t-left)*reference.u[k+1]
        if v @ new.u[j] < ANGLE*np.linalg.norm(v):
            continue
        affected = np.flatnonzero(clean & (ids[:,0] <= k) & (ids[:,-1] > k))
        if len(affected):
            broken.update(affected)
            details.append((int(t), (t-left)/16, (right-t)/16, int(same[j]),
                            int(second[j]), tuple(ids[i,-1] for i in affected)))
    return broken, details


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tables', type=Path)
    p.add_argument('audio', type=Path)
    args = p.parse_args()
    panel = prepare(args.tables, args.audio)
    sys.path.insert(0, str(HERE.parent/'adeon'))
    import lander
    meta = {r['recorder']:r for r in rows(HERE.parent/'whale-minutes/recorders.csv')}
    counts = rows(HERE/'counts.csv')
    log, seen = Counter(), set()
    print('pair side sample_since_start after_ms before_ms same other ending_indices_zero_based')
    with duckdb.connect(config={'threads':1}) as db:
        for pair, report in enumerate(counts, 1):
            entries = panel[2*pair-2:2*pair]
            if not int(report['recent_spoiled']):
                continue
            cal = calibration(lander, meta[entries[0]['station']])
            x, y = (read(r,args.audio) for r in entries)
            a, b = (hear(lander,v,cal) for v in (x,y))
            g = np.sqrt(a[1]/b[1])
            z = ((x.astype(float)+g*y.astype(float))/(1+g)).astype('f4')
            strong = hear(lander,z,cal)[0]
            pool = candidates(strong,hear(lander,z,cal,True)[0])
            new = pool.take(recent(strong,pool))
            broken = 0
            for side,(role,other) in enumerate(((a,b),(b,a)),1):
                ref,idx = anchors(db,args.tables,entries[side-1],role[0])
                losses,detail = trace(ref,role[0],other[0],idx,strong,new)
                broken += len(losses)
                for t,d,e,self_hit,other_hit,end in detail:
                    print(pair,side,t,f'{d:.4f}',f'{e:.4f}',self_hit,other_hit,','.join(map(str,end)))
                    seen.add((pair,t))
                    log['same'] += self_hit
                    log['other'] += other_hit
                    log['insertions'] += 1
                    log['affected memberships'] += len(end)
            assert broken == int(report['recent_spoiled'])
            log['histories'] += broken
    print('distinct peaks',len(seen),dict(log))


if __name__ == '__main__':
    main()
