"""Draws result.svg from score.txt: whale minutes heard against expected, hour by hour around the call. python3 figure.py score.txt result.svg"""

import pathlib
import re
import sys

W, H, LEFT, RIGHT, TOP, FLOOR = 760, 330, 62, 88, 46, 58  # px
BLUE, ORANGE = "#0072b2", "#d55e00"

text = pathlib.Path(sys.argv[1]).read_text()
part = text[text.index("The hour that begins so many hours after") : text.index("The first question in other ways")]
rows = [(int(h), int(n), *map(float, v)) for h, n, *v in re.findall(r"^ +([+-]\d+): (\d+) encounters, .*?ratio (\S+) \((\S+) to ([^)]+)\)", part, re.MULTILINE)]
most = min(3.0, max(1.6, *(r[4] for r in rows)))
x = lambda h: LEFT + (W - LEFT - RIGHT) * (h + 6.5) / 13
y = lambda v: TOP + (H - TOP - FLOOR) * (1 - min(max(v, 0), most) / most)
out = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="13" fill="#222">',
    f'<rect width="{W}" height="{H}" fill="#fff"/>',
    f'<rect x="{x(-1.5):.1f}" y="{TOP}" width="{x(0.5) - x(-1.5):.1f}" height="{H - TOP - FLOOR}" fill="#f3efe6"/>',
    f'<text x="{x(-0.5):.1f}" y="{TOP - 10}" text-anchor="middle" fill="#555">around the call</text>',
]
for v in (0, 0.5, 1, 1.5, 2, 2.5, 3):
    if v <= most:
        dark = "#777" if v == 1 else "#ddd"
        out.append(
            f'<path d="M{LEFT} {y(v):.1f}H{W - RIGHT}" stroke="{dark}"/><text x="{LEFT - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="#555">{v:g}</text>'
        )
out.append(f'<text x="{W - RIGHT + 8}" y="{y(1) + 4:.1f}" fill="#555">as expected</text>')
for h, n, ratio, low, high in rows:
    color = ORANGE if h == 0 else BLUE
    out.append(
        f'<path d="M{x(h):.1f} {y(low):.1f}V{y(high):.1f}" stroke="{color}" stroke-width="2.5"/><circle cx="{x(h):.1f}" cy="{y(ratio):.1f}" r="5" fill="{color}"/>'
    )
for h in range(-6, 7):
    out.append(f'<text x="{x(h):.1f}" y="{H - FLOOR + 18}" text-anchor="middle" fill="#555">{h:+d}</text>'.replace("+0", "0"))
out.append(f'<text x="{(LEFT + W - RIGHT) / 2:.0f}" y="{H - 14}" text-anchor="middle">the hour that begins so many hours after the call</text>')
out.append(
    f'<text x="16" y="{(TOP + H - FLOOR) / 2:.0f}" text-anchor="middle" transform="rotate(-90 16 {(TOP + H - FLOOR) / 2:.0f})">heard, over expected</text></svg>'
)
pathlib.Path(sys.argv[2]).write_text("\n".join(out) + "\n")
print(len(rows), "hours,", " ".join(f"{h:+d}: {r:.2f} ({n})" for h, n, r, _, _ in rows))
