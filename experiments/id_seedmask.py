"""Run #1584 Weight on full and masked seed lists. Keep block keys private."""
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import id_many as many
import id_many_roll as roll


def blocks(source, root):
    sys.path.insert(0, str(source.resolve()))
    import id_adeonline_repeat as rep
    from id_adeonline_extract import base, al

    data = many.read(root / 'many')
    models = {site: many.fit(list(data[site].values()), 20, 'weight')
              for site in ('SAV', 'BLE')}
    for site in ('BLE', 'SAV', 'repeat'):
        model = models['BLE' if site == 'SAV' else 'SAV']

        # The original Direct slot receives exactly two valid histories.
        # Replace its scoring function alone. The six-slot output from
        # Weight has zero mass on padded candidates.
        def masked(x):
            assert x.shape[1:] == (2, 2, 20)
            return model(dict(x=x, k=np.full(len(x), 2)))

        if site == 'repeat':
            raw, cache = root/'ADEON1152', root/'ble-rep'
            hashes = al.load_sha256_map(rep.source/'audio.sha256')
            specs = rep.manifest()
        else:
            raw, cache = root/'ADEON', root/'adeonline-data'
            hashes = al.load_sha256_map(source/'adeon-listener.sha256')
            specs = [s for s in al.HOLDOUT_MANIFEST if s.site == site]
        for date in data[site]:
            for s in specs:
                if s.date_utc != date:
                    continue
                key = Path(s.filename).stem if site == 'repeat' else date
                r = rep.read(cache/(key+'.npz'))
                audio = al.load_flac_4ch(raw/s.filename, hashes[s.filename])[:, 0].copy()
                out = roll.replay(r, audio, masked, model, base, al)
                for (j, seed, labels), (truth, mask, full, _) in zip(roll.blocks(r), out, strict=True):
                    assert list(truth) == labels
                    assert len(seed) > 2 or np.array_equal(mask, full)
                    assert set(mask) <= {0, 1, many.OUT}
                    row = dict(site=site, date=date, filename=s.filename, start=j, k=len(seed))
                    for name, calls in zip(('truth', 'masked', 'full'), (truth, mask, full)):
                        row[name] = ''.join(map(str, calls))
                    yield row


def write(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows, group, subset):
    y, m, f = (np.array([list(r[name]) for r in rows]).reshape(-1, 5)
               for name in ('truth', 'masked', 'full'))
    absent = y == str(many.OUT)
    result = dict(group=group, subset=subset, blocks=len(rows), unseeded=absent.sum(),
                  older_targets=(~absent & (y >= '2')).sum())
    for arm, p in [('masked', m), ('full', f)]:
        issued = p != str(many.OUT)
        result[arm+'_hits'] = ((y == p) & issued).sum()
        result[arm+'_issues'] = issued.sum()
        result[arm+'_false'] = (absent & issued).sum()
        result[arm+'_exact'] = (y == p).all(axis=1).sum()
    a, b = (y == m).all(axis=1), (y == f).all(axis=1)
    result.update(both=(a & b).sum(), masked_only=(a & ~b).sum(),
                  full_only=(b & ~a).sum(), neither=(~a & ~b).sum())
    return result


def aggregate(rows):
    assert set(r['date'] for r in rows if r['site'] == 'repeat').isdisjoint(
        r['date'] for r in rows if r['site'] != 'repeat')
    expected = {}
    for line in (HERE/'id-many-roll.txt').read_text().splitlines()[1:]:
        key, mode, step, *counts = line.split()
        if mode == 'weight' and step == '0':
            expected[key] = list(map(int, counts))

    def checked(batch, group, subset, key):
        r = summarize(batch, group, subset)
        fields = ('blocks', 'full_hits', 'full_issues', 'full_false', 'unseeded', 'full_exact')
        assert [r[k] for k in fields] == expected.pop(key), key
        return r

    for group in ('BLE', 'SAV', 'original', 'repeat'):
        batch = [r for r in rows if r['site'] == group or
                 (group == 'original' and r['site'] != 'repeat')]
        yield checked(batch, group, 'all', group)
        yield summarize([r for r in batch if r['k'] == 2], group, 'two')
        yield summarize([r for r in batch if r['k'] > 2], group, 'more')
        for d in sorted({r['date'] for r in batch}):
            if group != 'original':
                yield checked([r for r in batch if r['date'] == d], group, d, d)
            left = [r for r in batch if r['date'] != d]
            if group in ('original', 'repeat'):
                yield checked(left, group, 'omit-'+d, group+'-omit-'+d)
            else:
                yield summarize(left, group, 'omit-'+d)
    assert not expected


def run(source, root, local):
    local = local.resolve()
    if local.is_relative_to(HERE.parent):
        raise ValueError('Keep block keys outside this repository')
    rows = list(blocks(source, root))
    assert len({(r['filename'], r['start']) for r in rows}) == len(rows)
    summaries = list(aggregate(rows))
    write(local, rows)
    write(HERE/'id-seedmask-summary.csv', summaries)
    print(len(rows), 'blocks', flush=True)


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
