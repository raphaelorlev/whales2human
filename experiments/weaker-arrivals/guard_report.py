"""Read the optional --guards output. Check all columns against the original run."""
import csv
from pathlib import Path
import sys


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def main():
    data = read(Path(sys.argv[1]))
    original = read(Path(__file__).with_name('counts.csv'))
    for first, second in zip(original, data, strict=True):
        assert all(second[k] == v for k,v in first.items())
    for name, part in [('first three sites', data[:18]), ('Hatteras', data[18:])]:
        print(name)
        def total(col):
            return sum(int(r[col]) for r in part)
        print('selector         additions backed intact restored spoiled net')
        for method in ('recent', 'all'):
            for end in ('','_past','_either'):
                key = method+end
                n, backed, found, restored, spoiled = (total(key+k) for k in
                                                       ('_n','','_found','_restored','_spoiled'))
                print(f'{key:15} {n:8} {backed:6} {found:6} {restored:8} {spoiled:7} {restored-spoiled:+4}')


if __name__ == '__main__':
    main()
