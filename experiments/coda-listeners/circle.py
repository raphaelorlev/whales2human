"""Does leaving out the small moves make p too small? Made-up whales whose habit to pause changes slowly, and codas that have nothing to do with it.

  python3 circle.py > circle.txt      about two minutes, one core

A recording is nine minutes long and is a circle. A listener begins a pause at a rate that wanders over some time, the codas come in a cloud of their own. What is seen is how often a
pause begins within 4 s after a coda. All codas of a recording move together, as in rule 8 of plan.md: by any amount, or by any amount except the first minute either way, as in the two
older tests. Share of made-up tests with p of 5% or less: 5% would be right."""

import numpy as np

LONG, WINDOW, MOVES, TESTS, SETS = 540, 4, 999, 4000, 40  # s, s, moves, made-up tests, recordings in one test
rng = np.random.default_rng(20261225)


def wander(slow, size):
    """Smooth noise on the circle with SD 1, alike over about `slow` seconds"""
    f = np.fft.rfftfreq(LONG, 1.0)
    w = np.exp(-0.5 * (2 * np.pi * f * slow / 2.355) ** 2)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal((size, LONG)), axis=1) * w, LONG, axis=1)
    return x / x.std(1, keepdims=True)


def one(slow, change):
    """p with all moves and with the first minute left out"""
    rate = 0.03 * np.exp(change * wander(slow, SETS))  # pauses that begin in a second: about 12 in 100 windows of 4 s
    begins = (rng.random((SETS, LONG)) < rate).astype(float)
    hit = np.stack([np.roll(begins, -k, axis=1) for k in range(WINDOW)]).max(0)  # a pause begins within the window after this second
    cloud = np.exp(1.5 * wander(slow, SETS))
    codas = np.stack([rng.choice(LONG, 5, p=c / c.sum()) for c in cloud])
    circle = np.stack([hit[i][(codas[i][:, None] + np.arange(LONG)) % LONG].sum(0) for i in range(SETS)])  # by recording and move
    seen = circle[:, 0].sum()
    out = []
    for low in (0, 60):
        moves = rng.integers(low, LONG - low, (SETS, MOVES))  # LONG - 0 is the whole circle
        moved = np.take_along_axis(circle, moves, 1).sum(0)
        middle = moved.mean()
        out.append((1 + (abs(moved - middle) >= abs(seen - middle) - 1e-9).sum()) / (MOVES + 1))
    return out


print("habit alike over   how much it changes   all moves   without the first minute")
for slow in (60, 120, 240):
    for change in (0.5, 1.0, 1.5):
        p = np.array([one(slow, change) for _ in range(TESTS)])
        print(f"{slow:9d} s   {change:18.1f}   {np.mean(p[:, 0] <= 0.05):9.1%}   {np.mean(p[:, 1] <= 0.05):24.1%}", flush=True)
