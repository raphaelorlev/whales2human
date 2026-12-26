"""Read the same views as T-3237. Clock and credits as in its frame.py."""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path

FORK = {'sw078a', 'sw085a', 'sw090b'}


def read(path, ref, normalize=False):
    raw = path.read_bytes()
    if normalize:
        raw = raw.replace(b'\r\n', b'\n')
    if sha256(raw).hexdigest() != ref:
        raise ValueError(f'Unexpected version of {path.name}')
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def inputs(root):
    table = read(root / 'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                 '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    other = read(root / 'S01/sperm-whale-dialogues.csv',
                 '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    cat = read(root / 'S01/DominicaCodas.csv',
               '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    wear = read(Path('experiments/behaviour-labels/deployments.csv'),
                'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee', True)
    by_id = {r['codaNUM2018'].removesuffix('.0'): r['Date'].replace('/', '-') for r in cat}
    votes = defaultdict(Counter)
    owner = {}
    for r in table:
        tag = r['Tag']
        date = by_id.get(r['codaNUM2018'].removesuffix('.0'))
        if date:
            votes[tag][date] += 1
        if r['Whale'] == '1':
            assert D(r['Focal']) == 1
            assert owner.setdefault(tag, r['IDN']) == r['IDN']
    assert FORK == {tag for tag, code in owner.items() if int(code) == 5151}
    day = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    span = {r['tag']: (D(r['on_whale_s']), D(r['off_whale_s'])) for r in wear}
    limits = {tag: span['sw' + date[-2:] + '_' + tag[2:]] for tag, date in day.items()}
    return [('S19A', table), ('S01', other)], day, limits


@dataclass(frozen=True)
class Mark:
    line: int
    block: tuple
    t: D
    slot: int
    unknown: bool
    clicks: tuple

    @property
    def tag(self):
        return self.block[0]


def parse(rows):
    for line, r in enumerate(rows, 2):
        t = D(r['TsTo'])
        clicks = [t]
        for i in range(1, int(r['nClicks'])):
            gap = D(r.get(f'ICI{i}') or 0)
            if gap <= 0:
                break
            clicks.append(clicks[-1] + gap)
        rec = r['REC']
        key = (r.get('Tag', rec[:6]), rec, int(r.get('Bout', -1)))
        yield Mark(line, key, t, int(r['Whale']), r.get('Focal') == '', tuple(clicks))


def links(root):
    edges = read(root / 'pairs.csv', '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    return {int(x[k]) for x in edges if x['table'] == 'S19A' for k in ('line', 'other_line')}
