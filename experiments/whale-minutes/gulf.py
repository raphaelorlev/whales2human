"""Ships near eight recorders in and before the Gulf of Maine: which way do they look, and which way round do their bearings run? Rules and steps are those of ships.py.

  python3 gulf.py days WORK SET [K N]        ships near the recorders. About 300 MB pass through for a day. K N: only every Nth day from the Kth on, to run side by side
  python3 gulf.py passes WORK SET            the recordings in which one ship passes and no other is near
  python3 gulf.py hear WORK SET [RECORDER]   listens to the ships, each in its two nearest recordings. No sound is kept
  python3 gulf.py keep WORK                  the tables in gulf/
  python3 gulf.py north                      do the directions point to where the ships are? North as in ships.py, with the level hydrophones as in gulf/recorders.csv and swapped

SET. @abarsegov named days before anybody had looked, to learn how much four recorders turn (his plan-ships-gulf.md, 464ca6973aa): named (31 days), before (the day before each) and
after (the day after). before2 and after2 (two days before and after) are ours, because his days gave few ships. A day that was there already does not come twice. ours: for the four
recorders of our own table that lie here. The 20 days with most whales at AE22023-705 (days.csv), on which two of his recorders were down too, and at the Northeast Channel (2022, 2023,
2024) every third day from June to September, because ship positions reach it on some summer days only. In 2022 that gave two usable ships, so there every day.

gulf/                     ships-heard.csv.gz and ships-passed.csv.gz by his plan: his three sets, the first 16 ships of each recorder
gulf/all, gulf/ours       every ship of his days and of the rings around them; every ship of our days
gulf/recordings.csv       to which set a recording belongs, and which place its ship has in the order: set by set, in each the nearest first
gulf/recorders.csv        places and depths from the archive, north from gulf/north.txt. Arms from the clicks of whales, 160 recordings for each recorder (place.py arms).
                          swapped: the level hydrophones stand the other way round than at the recorders further south. Whales cannot tell that, ships can"""

import collections
import csv
import datetime
import gzip
import json
import pathlib
import shutil
import sys
import tempfile

import listen

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "gulf"
with (OUT / "recorders.csv").open() as f:
    ROWS = {r["recorder"]: r for r in csv.DictReader(f)}
listen.recorders = lambda: ROWS
listen.ARRAYS = listen.arrays()

import ships

ships.FAR_PLACES |= {"Jordan Basin": 10, "Wilkinson Basin": 10}  # km, as for the other places of the Gulf
FOLDER, MOST = "aeon/audio/{0}/aeon_{0}_{1}.1-2-3-4.16000/audio/", 16
SITE = {"AEON4-504": "aeon4", "AEON4JOB-929": "aeon4-job", "AEON2ECS-507": "aeon2-ecs", "AEON5WIB-696": "aeon5-wib", "AE22023-705": "aeon2-ecs"}
SITE |= {"2022": "aeon1", "2023": "aeon1-nec", "2024": "aeon1-nec"}
DAYS = {
    "AEON4-504": "20220425 20220426 20220524 20220529 20220603 20220613 20220618 20220814 20220824 20220825 20220908",
    "AEON4JOB-929": "20230411 20230413 20230613 20230622 20230623 20230709 20230714 20230722 20230912",
    "AEON2ECS-507": "20240807 20240811 20240819 20240919 20240926 20240930 20241002 20241004 20241018",
    "AEON5WIB-696": "20230610 20230812",
}
OURS = "20230319 20230328 20230329 20230602 20230629 20230723 20230729 20230731 20230813 20230815 20230906 20230907 20230909 20230914 20230922 20230923 20230927 20230928 20230929 20231017"
SETS = {"named": 0, "before": -1, "after": 1, "before2": -2, "after2": 2}  # days beside the named ones
PLAN = ("named", "before", "after")


def wanted(which):
    """For each recorder the days of this set that no earlier set holds"""
    beside = lambda days, n: {(datetime.datetime.strptime(d, "%Y%m%d") + datetime.timedelta(n)).strftime("%Y%m%d") for d in days.split()}
    if which == "ours":
        summers = {year: set().union(*(beside(year + "0601", n) for n in range(0, 122, step))) for year, step in (("2022", 1), ("2023", 3), ("2024", 3))}
        return summers | {recorder: set(OURS.split()) for recorder in ("AE22023-705", "AEON4JOB-929", "AEON5WIB-696")}
    earlier = list(SETS.values())[: list(SETS).index(which)]
    return {recorder: beside(days, SETS[which]).difference(*(beside(days, n) for n in earlier)) for recorder, days in DAYS.items()}


def passes(work, which):
    days = wanted(which)
    ships.passes(work / which, {r: ([FOLDER.format(SITE[r], ROWS[r]["amar"].lower())], days.get(r, set()).__contains__) for r in ROWS})


def keep(work, sets, out):
    """Every ship of these sets, and for each recording its set and the place of its ship in the order"""
    out.mkdir(exist_ok=True)
    every, rows, place = [], [], collections.Counter()
    with tempfile.TemporaryDirectory() as t:
        both = pathlib.Path(t)
        (both / "rows").mkdir()
        for which in sets:
            some = collections.defaultdict(list)
            for p in json.loads((work / which / "passes.json").read_text()):
                some[p["recorder"], p["ship"], p["recording"][:8]].append(p)  # a ship counts once a day, as in ships.py
            for v in sorted((sorted(v, key=lambda p: p["km"])[:2] for v in some.values()), key=lambda v: v[0]["km"]):
                recorder = v[0]["recorder"]
                place[recorder] += 1
                for p in v:
                    name = f"{recorder}.{p['recording']}.csv"
                    shutil.copy(work / which / "rows" / name, both / "rows")
                    every.append(p)
                    rows.append((recorder, p["recording"], which, place[recorder], p["km"]))
        (both / "passes.json").write_text(json.dumps(every))
        ships.HERE = out
        ships.keep(both)
    shutil.copy(OUT / "recorders.csv", out)
    return sorted(rows)


def part(folder, out, use):
    """The rows of some recordings"""
    for name in ("ships-heard.csv.gz", "ships-passed.csv.gz"):
        head, *lines = gzip.decompress((folder / name).read_bytes()).decode().splitlines()
        with (out / name).open("wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as z:
            z.write("\n".join([head, *(x for x in lines if tuple(x.split(",", 2)[:2]) in use)]).encode() + b"\n")


def tables(work):
    his, ours = keep(work, SETS, OUT / "all"), keep(work, ["ours"], OUT / "ours")
    part(OUT / "all", OUT, {r[:2] for r in his if r[2] in PLAN and r[3] <= MOST})
    with (OUT / "recordings.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([("recorder", "recording", "set", "place_in_order", "km"), *his, *ours])


def north():
    """For both ways in which the level hydrophones can stand. For the other way round every bearing is mirrored. Where zero lies does not matter, because north and
    everything else is fitted anew"""
    for folder in (OUT / "all", OUT / "ours"):
        ships.HERE = folder
        loaded = ships.load()
        for name, other in (("level hydrophones as in gulf/recorders.csv", False), ("the other way round", True)):
            print(f"gulf/{folder.name}, {name}")
            for recorder, some in loaded.items():
                row = ships.score(recorder, [p | {"bearing": ships.turn(90 - p["bearing"])} for p in some] if other else some)
                numbers = " ".join(f"{k} {v}" for k, v in row.items() if v != "" and k != "recorder")
                print(f"  {recorder:12s} {numbers} | north {'given' if ships.sure(row) else 'not given'} by the rule of ships.py", flush=True)


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or [""]
    if what == "north" and not rest:
        north()
    elif what == "keep" and len(rest) == 1:
        tables(pathlib.Path(rest[0]))
    elif what in ("days", "passes", "hear") and len(rest) >= 2 and rest[1] in (*SETS, "ours"):
        work, which = pathlib.Path(rest[0]), rest[1]
        if what == "days":
            first, step = map(int, rest[2:] or (0, 1))
            ships.days(work / which, sorted(set().union(*wanted(which).values()))[first::step])
        elif what == "passes":
            passes(work, which)
        else:
            ships.hear(work / which, 999, *rest[2:])
    else:
        sys.exit(__doc__)
