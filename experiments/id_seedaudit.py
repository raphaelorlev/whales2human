"""Audit paired five-step decisions under the fixed T-3168 test exclusions."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def pinned(name, digest):
    data = (HERE / name).read_bytes()
    assert sha256(data).hexdigest() == digest
    return data.decode().splitlines()


def exclusions():
    flags = list(csv.DictReader(pinned('id-bandcopy-adeondays-flags.csv',
        'd7546c48d5d3fec57cfcfde49422153d4a1d47b18aa54992cf31ff38e8db6c09')))
    inventory = csv.DictReader(pinned('id-bandcopy-adeondays-inventory.csv',
        '71297d5906f1af86cb84c261df96d4dabd4036456280e6963fc426fc68a8dea2'))
    by_day = {}
    for row in inventory:
        day = row['day']
        date = day.replace('-', '')
        applicable = [(r['day'], r['kind']) for r in flags
                      if r['recorder'] == row['recorder'] and r['day'] <= date]
        other = (date, 'other') in applicable
        period, status = max(t for t in applicable if t[1] != 'other')
        assert (str(int(other)), period, status) == (row['other'], row['period'], row['geometry'])
        assert day not in by_day and status in ('clear', 'flag')
        by_day[day] = row
    return by_day


def summarize(batch, panel, screen, subset):
    result = dict(panel=panel, screen=screen, subset=subset,
                  dates=len({b['date'] for b in batch}),
                  files=len({b['filename'] for b in batch}), blocks=len(batch))
    for arm in ('masked', 'full'):
        pairs = [(y, p) for b in batch for y, p in zip(b['truth'], b[arm])]
        result['unseeded'] = sum(y == '6' for y, p in pairs)
        result[arm+'_hits'] = sum(y == p != '6' for y, p in pairs)
        result[arm+'_issues'] = sum(p != '6' for y, p in pairs)
        result[arm+'_false'] = sum(y == '6' != p for y, p in pairs)
        result[arm+'_exact'] = sum(b[arm] == b['truth'] for b in batch)
    result['full_only'] = sum(b['full'] == b['truth'] != b['masked'] for b in batch)
    result['masked_only'] = sum(b['masked'] == b['truth'] != b['full'] for b in batch)
    gain = result['full_only'] - result['masked_only']
    assert gain == result['full_exact'] - result['masked_exact']
    result['gain_pp'] = f'{100*gain/len(batch):.6f}' if batch else ''
    result['passes'] = int(gain > 0 and result['full_false'] * 50 <= result['unseeded']) if result['unseeded'] else ''
    return result


def audit(rows):
    by_day = exclusions()
    assert len({(b['filename'], int(b['start'])) for b in rows}) == len(rows)
    for b in rows:
        meta = by_day[b['date']]
        assert meta['eligible'] == '1'
        assert b['site'] == ('repeat' if meta['panel'] == 'extra' else meta['site'])
        assert b['filename'].upper().startswith('AMAR'+meta['recorder'][-3:]+'.'+b['date'].replace('-', ''))
        k = int(b['k'])
        assert 2 <= k <= 6 and (k > 2 or b['masked'] == b['full'])
        for key in ('truth', 'masked', 'full'):
            allowed = '01' if key == 'masked' else '012345'[:k]
            assert len(b[key]) == 5 and set(b[key]) <= set(allowed+'6')
        b['days'] = meta['other'] == '1'
        b['geometry'] = meta['geometry'] == 'flag'
        b['both'] = b['days'] or b['geometry']
        b['none'] = False

    original = pinned('id-many-roll.txt',
        'e76cfa41dcdee339682fe3843d81044133782bea0f69b70f6ff31eba315780f4')
    dates = {b['date'] for b in rows}
    expected = {key: list(map(int, counts)) for key, mode, step, *counts in
                map(str.split, original[1:]) if mode == 'weight' and step == '0' and key[0].isdigit()}
    assert dates == set(expected)
    for day in sorted(dates):
        batch = [b for b in rows if b['date'] == day]
        r = summarize(batch, batch[0]['site'], 'none', day)
        assert [r[k] for k in ('blocks', 'full_hits', 'full_issues', 'full_false',
                               'unseeded', 'full_exact')] == expected[day]
        if batch[0]['both']:
            yield r

    for panel in ('BLE', 'SAV', 'original', 'repeat'):
        pool = [b for b in rows if b['site'] == panel or
                (panel == 'original' and b['site'] != 'repeat')]
        for screen in ('none', 'days', 'geometry', 'both'):
            kept = [b for b in pool if not b[screen]]
            yield summarize(kept, panel, screen, 'all')
            yield summarize([b for b in kept if int(b['k']) > 2], panel, screen, 'more')
            for d in sorted({b['date'] for b in kept}):
                yield summarize([b for b in kept if b['date'] != d], panel, screen, 'omit-'+d)


if __name__ == '__main__':
    with Path(sys.argv[1]).open(newline='') as f:
        results = list(audit(list(csv.DictReader(f))))
    with (HERE/'id-seedaudit.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)
