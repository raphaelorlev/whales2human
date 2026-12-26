"""Sperm whales or somebody else? One row for each recorder and day in days.csv. Run it after tables.py.

  python3 days.py HourlyPresenceSpreadsheets.zip > days.txt

The zip (1.4 MB, MD5 d5047c0668e850ad58f1c5aaefe0eb86, CC BY 4.0) is the hourly list of Bruce Martin and Jennifer Miksis-Olds: https://doi.org/10.6084/m9.figshare.16595684.v2

A sperm whale's click is a row of pulses, that of a pilot whale or dolphin is not. So a day belongs to sperm whales if at least 15% of its whales show clear pulses. It belongs to others
if fewer do, if their clicks are high as well (the median of `low` is under 0.68), and if there are four whales or more. With fewer, sperm whales alone would often look like that, as
@DenisSergeevitch found in the review of #2986. Everything else is left open, and so is every day of a recorder with 8,000 samples a second."""

import csv
import datetime
import gzip
import hashlib
import io
import pathlib
import re
import sys
import zipfile

import listen
import numpy as np

MD5, SURE, HIGH, ENOUGH = "d5047c0668e850ad58f1c5aaefe0eb86", 0.15, 0.68, 4
HEARD = {"sperm": {"SpermWhale"}, "pilot": {"PilotWhaleWhistle", "PilotKillerWhaleWhistle"}, "dolphin": {"DolphinClick", "DolphinWhistle", "DolphinWhistles"}}
FIELDS = ["recorder", "day", "recordings", "whales", "with_pulses", "low", *(f"jasco_{k}" for k in HEARD), "kind"]


def hours(path):
    """(site, hour) -> for each kind whether JASCO's detectors or listeners marked it. A kind for which the worksheet has no column is left out"""
    data, out = pathlib.Path(path).read_bytes(), {}
    if hashlib.md5(data).hexdigest() != MD5:
        sys.exit("not the file of the docstring")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            site = name.rsplit("_", 1)[-1][:-4]
            if not name.endswith(".csv") or len(site) != 3:  # VAC1 and VAC2 belong to a recorder that is not in the tables
                continue
            sheet = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"))
            columns = {
                k: [c for c in sheet.fieldnames if (m := re.match(r"(?:Validated|Automated)([A-Za-z]+)", c)) and m[1] in names] for k, names in HEARD.items()
            }
            for r in sheet:
                try:
                    t = datetime.datetime.strptime(r[next(c for c in sheet.fieldnames if c.startswith("Time") and "UTC" in c)], "%Y-%m-%d %H:%M")
                except ValueError:
                    continue
                for k, some in columns.items():  # two sheets of WIL share 19 hours
                    if some:
                        now = out.setdefault((site, t), {})
                        now[k] = now.get(k, False) or any(r[c] == "1" for c in some)
    return out


def alike(pulses, low):
    """Do these whales look like others: few with pulses, and high clicks?"""
    return np.mean(pulses) < SURE and np.median(low) < HIGH


def mistakes(whales):
    """How many days would be called `other` if every animal were a sperm whale? For each day as many whales are drawn as it has, from one clear sperm whale day of the same place at a
    time: ten whales or more, 40% with pulses. The question and the way are those of @DenisSergeevitch"""
    places, rng = {}, np.random.default_rng(0)
    for (place, _), some in whales.items():
        places.setdefault(place, []).append(np.array(some))
    clear = {p: [d for d in some if len(d) >= 10 and d[:, 0].mean() >= 0.4] for p, some in places.items()}
    print("\nplace, days with whales | days called `other`, and how many would be if all were sperm whales, by the least number of whales on a day")
    for place, some in places.items():
        pool, sizes = clear[place] or sum(clear.values(), []), np.array([len(d) for d in some])
        rate = {
            n: np.mean([alike(*d[rng.integers(len(d), size=n)].T) for d in (pool[i] for i in rng.integers(len(pool), size=4000))]) for n in set(sizes.tolist())
        }
        says, by_chance = np.array([alike(*d.T) for d in some]), np.array([rate[n] for n in sizes])
        print(
            f"{place:28s} {len(some):4d} | "
            + ", ".join(f"{k} or more: {(says & (sizes >= k)).sum():2d} and {by_chance[sizes >= k].sum():4.1f}" for k in range(1, 6))
        )


def main(path):
    jasco, rows, judged = hours(path), [], {}
    starts = {}
    for site, t in sorted(jasco):
        starts.setdefault(site, []).append(t)
    for name, about in listen.recorders().items():
        with gzip.open(listen.HERE / "whales" / f"{name}.csv.gz", "rt") as f:
            whales = list(csv.DictReader(f))
        days = {}
        for w in whales:
            days.setdefault(w["recording"][:8], []).append(w)
        for day, some in sorted(days.items()):
            stamps = sorted({w["recording"] for w in some})
            marks = []
            for s in stamps:
                t = datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ")
                i = np.searchsorted(starts.get(name[:3], []), t, "right") - 1
                if i >= 0 and (t - starts[name[:3]][i]).total_seconds() < 3600:
                    marks.append(jasco[name[:3], starts[name[:3]][i]])
            pulses, low = [w["pulses"] != "" for w in some], [float(w["low"]) for w in some]
            clear, middle, kind = sum(pulses), np.median(low), ""
            if about["samples_per_s"] == "16000":
                judged[about["place"], f"{name} {day}"] = list(zip(pulses, low))
                kind = "sperm" if clear >= SURE * len(some) else "other" if alike(pulses, low) and len(some) >= ENOUGH else ""
            heard = [round(np.mean(marked), 2) if (marked := [m[k] for m in marks if k in m]) else "" for k in HEARD]
            rows.append([name, day, len(stamps), len(some), clear, f"{middle:.2f}", *heard, kind])
    with open(listen.HERE / "days.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(rows)
    print("kind, days, whales, and the mean share of recordings in which JASCO heard sperm whales, pilot whales, dolphins")
    for k in ("sperm", "other", ""):
        q = [r for r in rows if r[-1] == k]
        share = [np.mean([r[i] for r in q if r[i] != ""] or [np.nan]) for i in (6, 7, 8)]
        print(f"{k or 'open':6s} {len(q):5d} {sum(r[3] for r in q):6d}  " + "  ".join(f"{x:.2f}" for x in share))
    mistakes(judged)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
