#!/usr/bin/env python3
"""Runs any program that finds clicks with ../gulf-fast-start/whale.py, with the running sum of the finder mended.

    python3 mended.py PROGRAM ARGUMENTS        as `python3 PROGRAM ARGUMENTS`

whale.py adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding stays in it until the piece of sound ends. The noise is then read too low or too high, and with it the level of every click (found by @GusevV1987 in the review of T-2975). Here the sum has 64 bits. Nothing else changes.
"""
import pathlib, runpy, sys
import numpy as np
from numba import njit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "gulf-fast-start"))
import whale


@njit
def right(y, w):
    n = len(y); e = np.empty(n, np.float32); s = 0.; f = 1. / w
    for i in range(n + w // 2):
        if i < n: s += float(y[i]) * float(y[i])
        if i >= w: s -= float(y[i - w]) * float(y[i - w])
        if i >= w // 2: e[i - w // 2] = max(s * f, 1e-20)
    return e


if __name__ == "__main__":
    whale._energy = right; program = pathlib.Path(sys.argv[1]).resolve(); sys.argv = [str(program), *sys.argv[2:]]; sys.path.insert(0, str(program.parent)); runpy.run_path(str(program), run_name="__main__")
