"""Later looks at the line of the place, after the score. No vote.

    python3 after-line.py"""
from line import *


def on_a_line(R, rng, wide=0.0):
    """the real whales, each group of one time turned as a whole so that its mean direction is one of the two ways along a line. wide: how far groups stray from it, radians"""
    out = []
    for d in sorted({r[0] for r in R}):
        axis, group, before = rng.uniform(0, np.pi), [], None
        for r in sorted((r for r in R if r[0] == d), key=lambda r: r[2]) + [(None, None, 1e9, 0, 0)]:
            if before is not None and r[2] - before > TOGETHER:
                mean = np.angle(np.mean(np.exp(1j * np.array([q[3] for q in group]))))
                turn = axis + np.pi * rng.integers(2) + rng.normal(0, wide) - mean
                out += [(*q[:3], q[3] + turn, q[4]) for q in group]
                group = []
            group.append(r)
            before = r[2]
    return out


if __name__ == "__main__":
    F = load(TEST)
    R = whales(F)
    print("Real groups turned as a whole onto a line, 200 times: what strangers share then (the real value is +0.006, the rule asks for less than half of +0.36)")
    for wide in (0, 20, 30, 40):
        z = [draw(*likeness(on_a_line(R, np.random.default_rng(s), np.radians(wide)), 2, APART, 1e6), 2)[0] for s in range(200)]
        print(f"  groups stray from it by {wide:2d} degrees: {np.median(z):+.2f} (90%: {np.percentile(z, 5):+.2f} to {np.percentile(z, 95):+.2f})")
    print("Did a recorder turn on the sea floor? Then strangers of a few days would still share the line")
    A = whales(load(FIRST + TEST))
    for lo, hi, name in ((12, 72, "12 hours to 3 days"), (72, 240, "3 to 10 days"), (240, 1200, "10 to 50 days"), (1200, 1e6, "more than 50 days")):
        for what, X in (("the test", R), ("all three seasons", A)):
            s, (a, b) = draw(*likeness(X, 2, lo, hi), 2000)
            print(f"  {name:20s} {what:18s} {s:+.3f} ({a:+.3f} to {b:+.3f})")
    print("Other limits for the error of a velocity, whales 3 days apart or more")
    for worst in (0.25, 0.45, 0.6):
        s, (a, b) = draw(*likeness(whales(F, worst), 2, APART, 1e6), 2000)
        print(f"  {worst} m/s: {s:+.3f} ({a:+.3f} to {b:+.3f})")
    s, (a, b) = draw(*likeness(A, 2, APART, 1e6), 4000)
    l2, h2, _ = widened(A, s, a, b)
    print(f"All three seasons together, no test: {len(A)} whales, {len({r[1] for r in A})} days, {s:+.3f} ({a:+.3f} to {b:+.3f}), widened {l2:+.3f} to {h2:+.3f}")
    print("Is it a line for part of the whales? Shares of groups on one line that would give the widened upper end:")
    for what, end in (("the test", 0.094), ("all three seasons", h2)):
        print(f"  {what}: {np.sqrt(end / LINE):.0%}, since two strangers must both be on it")
