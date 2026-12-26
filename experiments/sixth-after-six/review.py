"""Post hoc diagnostics for review 6511489381. No change to the frozen verdict."""
from collections import defaultdict
from pathlib import Path
import random
import runpy
import numpy as np

original = runpy.run_path(str(Path(__file__).with_name('run.py')))
cases = sorted(original['select'](0), key=lambda c: c['row'])
groups = defaultdict(list)
for i, c in enumerate(cases):
    groups[c['group']].append(i)
y = np.array([c['y'] for c in cases])
cue = np.array([c['cue'] for c in cases])
mixed = [g for g in groups.values() if len(set(cue[g])) > 1]
print('mixed groups, rows', len(mixed), sum(map(len, mixed)))
days = [c['day'] for c in cases]
weights = np.array([1 / days.count(d) / len(set(days)) for d in days])
dist = np.array([[sum((u-v)**2 for u, v in zip(a['x'], b['x']))
                  if a['day'] != b['day'] else np.inf for b in cases] for a in cases])


def loss(bits, k):
    # File row order breaks ties as in the original scorer.
    order = np.argsort(dist + (bits[:, None] != bits), axis=1, kind='stable')
    p = y[order[:, :k]].mean(axis=1)
    return weights @ ((p-y)**2)


constant = np.zeros_like(cue)
for k in (7, 15, 25, 40):
    print('k, gain', k, loss(constant, k) - loss(cue, k))
base = loss(constant, 15)
observed = base - loss(cue, 15)
assert abs(observed - original['score'](cases)) < 1e-12
rng = random.Random(3148)
null = []
for _ in range(1000):
    bits = cue.copy()
    for g in mixed:
        bits[g] = cue[rng.sample(g, len(g))]
    null.append(base - loss(bits, 15))
print('shuffle mean, central 95%, >= observed', np.mean(null),
      np.percentile(null, [2.5, 97.5]), sum(v >= observed for v in null))

# Synthetic association, conditioning on the observed outcomes, not causal power.
yes = np.flatnonzero(y).tolist()
no = np.flatnonzero(1-y).tolist()
for hits in (18, 16, 14, 11):
    gains = []
    for _ in range(200):
        bits = np.zeros_like(cue)
        bits[rng.sample(yes, hits) + rng.sample(no, int(cue.sum())-hits)] = 1
        gains.append(base - loss(bits, 15))
    print('placed on continuations, mean, >= .005', hits, np.mean(gains),
          sum(v >= .005 for v in gains))
