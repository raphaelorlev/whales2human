#!/usr/bin/env python3
"""A second look at the same clicks: does the sound repeat itself after the spacing that makers.py found in the spectrum?

  second.py FOLDER     FOLDER is that of "makers.py hear". Writes results/second.txt and results/curves.csv.gz (what figure.py draws)

For each click and hydrophone the sound is compared with itself shifted by 0 to 12 ms (autocorrelation of the analytic signal). The mean over all clicks and
hydrophones of a set has bumps where a pulse is repeated. The most prominent bump between 1.9 and 9 ms is the second spacing. No spectrum, no logarithm, no limit
from length.py is used. It agrees if both spacings are at most 0.15 ms apart. Needs numpy and scipy, and for the curves what makers.py needs."""
import argparse, gzip, pathlib, sys
import numpy as np
from scipy.signal import find_peaks, hilbert

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
FS, AGREE = 16000, 0.15


def repeat(w):
    """w: (clicks, hydrophones, samples). The spacing after which the sound repeats itself, ms, and how prominent that is"""
    a = np.fft.fft(hilbert(w.astype(float), axis=2), 1024, axis=2); r = np.abs(np.fft.ifft(np.abs(a) ** 2, axis=2))[..., :200]; r = (r / r[..., :1]).mean((0, 1))
    ms = np.arange(len(r)) / FS * 1000; k, about = find_peaks(r, prominence=0); m = (ms[k] >= 1.9) & (ms[k] <= 9)
    if not m.any(): return np.nan, 0.
    k, v = k[m], about["prominences"][m]; i = k[v.argmax()]; x, y, z = r[i - 1:i + 2]; return ms[i] + .5 * (x - z) / (x - 2 * y + z) * ms[1], v.max()


def curve(c, length):
    """The curve in which length.spacing looks for the peak, in units of its scatter between 7 and 11 ms, from 1.5 to 9.5 ms"""
    q = length.LAG[length.KEEP] * 1e3; c = c / np.median(c[..., q > 5], axis=-1, keepdims=True); m = c.mean((0, 1)); m = m - length.median_filter(m, int(1.2 / (q[1] - q[0])) | 1)
    far = m[(q > 7) & (q < 11)]; k = (q >= 1.5) & (q <= 9.5); return q[k], m[k] / (1.48 * np.median(abs(far - np.median(far))) + 1e-9)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("folder", type=pathlib.Path); a = p.parse_args(); import makers
    sets = makers.read(HERE / "sets.csv"); found = {(r["kind"], r["recorder"], r["recording"], r["second"], r["clicks"]): r for r in makers.read(HERE / "results/sets.csv")}; rows, curves, names = [], [], []
    for path in sorted(a.folder.glob("*.npz")):
        with np.load(path) as z:
            for i in sorted(int(k[1:]) for k in z.files if k[0] == "w"):
                s = sets[i]; r = found[s["kind"], s["recorder"], s["recording"], s["second"], s["clicks"]]; ms, v = repeat(z[f"w{i}"]); rows.append((r, ms, v))
                if s["kind"] == "run": q, y = curve(z[f"c{i}"], makers.length); curves.append(np.clip(y * 4, 0, 255).astype("u1")); names.append(" ".join((s["recorder"], s["recording"], s["second"])))
    with gzip.GzipFile(HERE / "results/curves.csv.gz", "wb", mtime=0) as f:      # four times the height, 0 to 255
        f.write((",".join(["row"] + [f"{x:.3f}" for x in q]) + "\n" + "".join(n + "," + ",".join(map(str, y)) + "\n" for n, y in zip(names, curves))).encode())
    out = [f"sets measured twice: {len(rows)}. Share in which the sound repeats itself after the same time, within {AGREE} ms", f"{'':52s} clear row of pulses   not clear"]
    for g, name in makers.NAMES.items():
        for kind in ("run", "hunting"):
            v = [(r["clear"] == "1", abs(ms - float(r["spacing"])) <= AGREE) for r, ms, _ in rows if r["split"] == "test" and makers.TESTED[r["group"]] == g and r["kind"] == kind]
            if v: out.append(f"{name + ', ' + kind:52s} " + "   ".join(f"{sum(y for x, y in v if x == c):3d} of {sum(x == c for x, _ in v):3d} = {np.mean([y for x, y in v if x == c]):4.0%}" for c in (True, False)))
    print("\n".join(out)); (HERE / "results/second.txt").write_text("\n".join(out) + "\n")


if __name__ == "__main__": main()
