"""Why only recorders with 16,000 samples a second? The two encounters of the open part heard as they are, and thinned to 8,000 samples a second.

  python3 eight.py LIST.json > eight.txt      about 1.5 GB pass through, no sound is kept. LIST is made like that of `hear.py list`, for the open part

At 8,000 samples the detector has the settings of the 8 kHz recorders (LOW_KHZ and LOW_TRACK in adeon/lander.py), and also the lower threshold that hear.py uses. A coda is found
again if one begins within half a second of it from less than 8 degrees away."""

import json
import pathlib
import sys

import numpy as np
from scipy import signal

import hear  # first: it finds the folders of the others

lander, listen = hear.lander, hear.listen
import listeners

ENCOUNTERS = ("20181129T030618Z", 33), ("20190416T140618Z", 29)  # first recording, number of recordings: gate-open-2.txt
NEAR = np.cos(np.radians(8))


def codas(d, cal):
    c, u = lander.directions(d, cal, 0)
    heard = c[:, 0].astype(float), c[:, 1].astype(float), u
    return listeners.codas(*heard, cal["up"]), len(listeners.codas(*listeners.deal(*heard), cal["up"]))


jobs = sorted((name.split(".")[1], parts) for recorder, name, parts in json.loads(pathlib.Path(sys.argv[1]).read_text()) if recorder == "BLE2018-384")
stamps = [s for s, _ in jobs]
total = np.zeros((3, 3), int)
print("first recording     recordings   16 kHz: codas, by chance   8 kHz: codas, by chance, found again   8 kHz, lower threshold")
for start, many in ENCOUNTERS:
    n = np.zeros((3, 3), int)
    i = stamps.index(start)
    for stamp, parts in jobs[i : i + many]:
        x, rate = listen.sound(parts)
        assert rate == 16000
        cal = listen.array("BLE2018-384", stamp)
        thin = signal.resample_poly(signal.resample_poly(x, 1, 2, axis=1), 2, 1, axis=1).astype("f4")
        full, chance = codas(lander.usable(lander.detect(x, thr=hear.THRESHOLD)[0]).astype("f4"), cal)
        n[0] += len(full), chance, len(full)
        for k, low in enumerate((lander.LOW_KHZ, lander.LOW_KHZ | {"thr": hear.THRESHOLD}), 1):
            some, chance = codas(lander.usable(lander.detect(thin, **low)[0]).astype("f4"), cal | lander.LOW_TRACK)
            n[k] += len(some), chance, sum(any(abs(a[0] - b[0]) < 0.5 and a[2] @ b[2] > NEAR for b in some) for a in full)
    total += n
    print(f"{start}   {many:10d}   {n[0, 0]:14d}, {n[0, 1]:9d}   {n[1, 0]:13d}, {n[1, 1]:9d}, {n[1, 2]:11d}   {n[2, 0]:7d}, {n[2, 1]}, {n[2, 2]}", flush=True)
print(
    f"both: of {total[0, 0]} codas {total[1, 2]} are found again at 8 kHz, {total[1, 2] / total[0, 0]:.0%}, and {total[2, 2]} with the lower threshold, {total[2, 2] / total[0, 0]:.0%}"
)
