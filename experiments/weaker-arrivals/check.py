"""Offline boundary checks for direction selection and inserted peaks."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recent import FS, Peaks, candidates, recent, add, loudest, separate
from score import matches, sets


def peaks(t, deg=0):
    v = np.array(t, int)
    a = np.radians(np.broadcast_to(deg, v.shape))
    return Peaks(v, np.column_stack((np.cos(a),np.sin(a),np.zeros(len(a)))), v, v)


def main():
    t = 8*FS
    probe = peaks([t])
    past = peaks([0, 1920, t-1920])
    assert recent(past, probe).tolist() == [True]
    for missed in ([0,1919,t-1920], [0,1920,t-1919], [-1,1920,t-1920]):
        assert not recent(peaks(missed), probe).any()
    assert not recent(peaks(past.t, [0, 0, 3.01]), probe).any()
    later = peaks([*past.t, t+1, t+3000, t+9000], [0,0,0,5,90,0])
    assert recent(later, probe).tolist() == [True]
    # Candidate extraction itself has an 8 ms guard both ways.
    assert not len(candidates(later,probe).t)
    assert not separate(peaks([t-1920]),probe)[0]
    assert separate(peaks([t-1921]),probe)[0]
    assert separate(peaks([t+1920]),probe)[0]
    assert not separate(peaks([t+1920]),probe,True)[0]
    assert separate(peaks([t-160],4),probe)[0]
    at = peaks([t+500])
    test = peaks([t-1,t+372,t+373,t+627,t+628,120*FS])
    assert candidates(at,test).t.tolist() == [t+372,t+628]
    assert loudest(np.array([1.,2.,2.]),1).tolist() == [False,True,False]
    assert not loudest(np.array([2.,3.]),0).any()
    ref = peaks(t+np.arange(6)*10000)
    idx = np.arange(6)[None,:]
    assert matches(peaks([t+16]),ref).all() and not matches(peaks([t+17]),ref).any()
    partial = ref.take([0,1,2,4,5])
    assert not sets(ref,idx,partial)[0].any()
    full = add(partial,ref.take([3]),np.ones(1,bool))
    assert sets(ref,idx,full)[1].all()
    bad = add(full,peaks([t+5000]),np.ones(1,bool))
    good = add(full,peaks([t+5000],5),np.ones(1,bool))
    assert sets(ref,idx,bad)[0].all() and not sets(ref,idx,bad)[1].any()
    assert sets(ref,idx,good)[1].all()
    print('Direction history, spacing, ties, future replacement and insertion checks passed')


if __name__ == '__main__':
    main()
