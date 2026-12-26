"""Draws calls.svg, 70 calls drawn at random from each place: python3 figure.py DominicaCodas.csv pacific_coda_data.csv calls.svg"""

import sys

import after
import calls
import numpy as np

SHOW, LONGEST, WIDE, LEFT, TOP, STEP, GAP = 70, 2.4, 225, 14, 74, 5.2, 18  # calls, s, pixels


def main(dominica, ocean, out):
    clans = calls.dominica(dominica)
    here = [g for r, g in after.rows("test.csv") if r["clear"] == "1"]
    sets = (
        ("Blake Escarpment", here),
        ("Pacific, clan Plus-One", [g for _, g in after.pacific(ocean)["PO"]]),
        ("Dominica, clan EC2", [g for _, g in clans["EC2"]]),
        ("Dominica, clan EC1", [g for _, g in clans["EC1"]]),
    )
    rng, high, wide = np.random.default_rng(calls.SEED), TOP + SHOW * STEP + 44, LEFT + len(sets) * (WIDE + GAP)
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {high:.0f}" font-family="Helvetica, Arial, sans-serif" font-size="13" fill="#1f2933">',
        f'<rect width="{wide}" height="{high:.0f}" fill="#ffffff"/>',
        f'<text x="{LEFT}" y="22" font-size="15" font-weight="bold">Each line is one call, each tick a click. <tspan fill="#d9480f">Orange: the longest gap comes last</tspan></text>',
    ]
    for n, (name, some) in enumerate(sets):
        x0 = LEFT + n * (WIDE + GAP)
        x = lambda t, x0=x0: x0 + WIDE * t / LONGEST
        s.append(
            f'<text x="{x0}" y="48" font-weight="bold">{name}</text><text x="{x0}" y="64" fill="#52606d">{100 * np.mean([calls.late(g) for g in some]):.0f}% of {len(some):,} calls</text>'
        )
        short = [g for g in some if g.sum() <= LONGEST]
        drawn = sorted((short[i] for i in rng.permutation(len(short))[:SHOW]), key=lambda g: g.sum())
        ticks, late, rest = [], [], []
        for k, g in enumerate(drawn):
            t, y = np.r_[0, np.cumsum(g)], TOP + k * STEP
            ticks += [f"M{x(v):.1f} {y:.1f}v3.6" for v in t]
            (late if calls.late(g) else rest).append(f"M{x(t[-2]):.1f} {y + 1.8:.1f}H{x(t[-1]):.1f}")
        s.append(f'<path d="{"".join(late)}" stroke="#d9480f" stroke-width="2.6"/><path d="{"".join(ticks)}" stroke="#1f2933" stroke-width="1.3"/>')
        base = TOP + SHOW * STEP + 6
        s.append(
            f'<path d="M{x(0):.1f} {base:.1f}H{x(2):.1f}" stroke="#9aa5b1"/>'
            + "".join(
                f'<path d="M{x(v):.1f} {base:.1f}v4" stroke="#9aa5b1"/><text x="{x(v):.1f}" y="{base + 18:.1f}" font-size="11" fill="#52606d" text-anchor="{"start" if not v else "middle"}">{v} s</text>'
                for v in (0, 1, 2)
            )
        )
    with open(out, "w") as f:
        f.write("\n".join(s) + "\n</svg>\n")


if __name__ == "__main__":
    main(*sys.argv[1:]) if len(sys.argv) == 4 else sys.exit(__doc__)
