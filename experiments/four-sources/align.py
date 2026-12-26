"""Post-score alignment, rhythm and conditional fit. See follow.md."""
from collections import Counter
from decimal import Decimal as D
from itertools import pairwise
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def offset(g, k):
    return (g[k].t - g[0].t)*1000


def align(pair, times, bad, verbose):
    a, b = pair
    u, v = times[a], times[b]
    matches = [(i, j) for i in range(len(u)) for j in range(len(v))
               if abs(offset(u, i)-offset(v, j)) <= 1]
    left, right = [Counter(z) for z in zip(*matches)]
    linked = [(i, j) for i, j in matches if left[i] == right[j] == 1]
    assert all(i < k and j < m for (i, j), (k, m) in pairwise(linked))
    reject = [(i, j) for i, j in linked if (a, i) in bad or (b, j) in bad]
    use = [(i, j) for i, j in linked if (i, j) not in reject]
    if verbose:
        print('  lines', a, b, 'links', len(linked), 'max ms',
              max(abs(offset(u, i)-offset(v, j)) for i, j in linked))
        for k, g in enumerate((u, v)):
            print('   unmatched', pair[k],
                  sorted(set(range(1, len(g)+1)) - {z[k]+1 for z in linked}))
        print('   excluded', [(i+1, j+1) for i, j in reject])
    return tuple(u[i] for i, _ in use), tuple(v[j] for _, j in use)


def bound(seq):
    values, _, duration, _, _, _, _, _, _ = s.partition(seq)
    assert all(x is not None for v in values for x in v)
    result = {}
    for p in s.ALL:
        if any(p[i] == p[j] for i, j in duration):
            continue
        errors = []
        for name in sorted(set(p)):
            z = [x for k, g in enumerate(values) if p[k] == name for x in g]
            errors.append((max(z)-min(z))/2)
        result[p] = max(errors)
        assert all(max(x for k, g in enumerate(values) if p[k] == name for x in g)-result[p]
                   <= min(x for k, g in enumerate(values) if p[k] == name for x in g)+result[p]
                   for name in set(p))
    print('  tolerance, ms', ' '.join(f'{p}={s.ms(v)}' for p, v in result.items()))
    print('  by source count', [(n, s.ms(min(v for p, v in result.items() if len(set(p)) == n)))
                                 for n in (2, 3, 4)])


def rhythm(pairs, times):
    for side in zip(*pairs):
        gaps, length = [], []
        for i in side:
            g = [z for k, z in enumerate(times[i], 1) if (i, k) != (2378, 2)]
            gaps.append([(v.t-u.t)*1000 for u, v in pairwise(g)])
            length.append(offset(g, -1))
        print('  lines', side, 'durations ms', *length)
        for i, j in s.PAIRS:
            a, b = gaps[i], gaps[j]
            if len(a) == len(b) == 4:
                print('   positions, mean abs gap difference, duration difference',
                      i+1, j+1, sum(abs(x-y) for x, y in zip(a, b))/4,
                      abs(length[i]-length[j]))


def context(pairs, links, rows, times):
    freq = Counter(i for pair in links for i in pair)
    def key(i):
        return rows[i]['REC'], rows[i]['Bout']
    def starts(pair):
        return tuple(times[i][0].t for i in pair)
    candidates = sorted([p for p in links if all(freq[i] == 1 and key(i) == key(j)
                                                 for i, j in zip(p, pairs[0]))], key=starts)
    for when in ('before', 'after'):
        keep = [p for p in candidates if all(x < y for x, y in zip(starts(p), starts(pairs[0])))]
        if when == 'after':
            keep = [p for p in candidates if all(x > y for x, y in zip(starts(p), starts(pairs[-1])))]
        for p in (keep[-2:] if when == 'before' else keep[:2]):
            print(when, p, 'click counts', *(len(times[i]) for i in p),
                  'medians', *(s.ms(s.pulse(times[i])) for i in p))


def run(root):
    rows, times, links = s.inputs(root)
    targets = {n for g in s.SETS for pair in g for n in pair}
    delta = abs(s.pulse(times[2173])-s.pulse(times[2460]))
    other = [abs(s.pulse(times[a])-s.pulse(times[b])) for a, b in links
             if not {a, b} & targets and None not in (s.pulse(times[a]), s.pulse(times[b]))]
    print('other links at least', s.ms(delta), 'ms apart', sum(x >= delta for x in other),
          'of', len(other))
    for pairs in s.SETS:
        print('quartet', pairs[0])
        rhythm(pairs, times)
        context(pairs, links, rows, times)
        print('raw')
        bound([tuple(times[i] for i in pair) for pair in pairs])
        for rad in (1, 10):
            print('collision limit, ms', rad)
            bad = s.collisions(rows, times, D(rad)/1000)
            series = [align(p, times, bad, True) for p in pairs]
            print('retained', [len(a) for a, b in series])
            s.report('aligned', series)
            bound(series)
            counts = Counter()
            for k, (a, b) in enumerate(series):
                for i in range(len(a)):
                    temp = series.copy()
                    temp[k] = a[:i]+a[i+1:], b[:i]+b[i+1:]
                    v, _, _, _, _, strong, _, weak, _ = s.partition(temp)
                    counts[all(x is not None for z in v for x in z),
                           tuple(strong), tuple(weak[2])] += 1
            print('single omissions: complete, strong, weak plus overlap, n')
            for key, n in sorted(counts.items()):
                print(' ', *key, n)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
