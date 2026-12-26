#!/usr/bin/env python3
"""The four rules counted a second time, from the words of plan.md and not from judge.py. Plain Python, no libraries.

    python3 recount.py read.csv pairs.csv > recount.txt
"""
import csv, random, sys
from bisect import bisect_left, bisect_right
from collections import defaultdict

calls, order = {}, defaultdict(int)
for line in csv.DictReader(open(sys.argv[1])): calls[line["deployment"], order[line["deployment"]]] = line; order[line["deployment"]] += 1
pairs = []
for line in csv.DictReader(open(sys.argv[2])):
    first, second = calls[line["deployment"], int(line["first"])], calls[line["deployment"], int(line["second"])]
    clear = all(float(c["hump"]) >= 3.5 and abs(float(c["spacing_odd"]) - float(c["spacing_even"])) < .0601 for c in (first, second)); off = round(abs(float(first["spacing"]) - float(second["spacing"])), 4)
    even = lambda k: max(.1, (min(1, max(.01, float(first[k]))) * min(1, max(.01, float(second[k])))) ** .5)
    pairs.append(dict(meeting=(line["deployment"], line["encounter"]), stretch=(line["deployment"], line["encounter"], int(float(line["clock"]) // 300)), apart=float(line["apart"]), pause=float(line["pause"]), next=line["next"] == "1", like=float(line["alike"]), row=float(line["row"]), like_even=float(line["alike"]) / even("steady"), row_even=float(line["row"]) / even("row_steady"), steady=float(first["steady"]) >= .3 and float(second["steady"]) >= .3,
                      spacing=None if not clear else "one" if off <= .1 else "two" if off >= .15 else "between", repeats=float(first["hump_at_twice"]) >= 2 and float(second["hump_at_twice"]) >= 2))


def wins(high, low):
    """How often does a number of the first list beat one of the second? A draw counts half."""
    low = sorted(low); return sum(bisect_left(low, h) + .5 * (bisect_right(low, h) - bisect_left(low, h)) for h in high) / (len(high) * len(low))


def equal_age(some, kind, value):
    top = bottom = 0
    for lo, hi in ((.5, 5), (5, 10), (10, 20)):
        here = [p for p in some if lo < p["apart"] <= hi]; a = [p[value] for p in here if kind(p) == 1]; b = [p[value] for p in here if kind(p) == 2]
        if a and b: w = len(a) * len(b) / (len(a) + len(b)); top += w * wins(a, b); bottom += w
    return top / bottom if bottom else None


def ranges(some, value, draws=600):
    out = []
    for by in ("meeting", "stretch"):
        groups = defaultdict(list)
        for p in some: groups[p[by]].append(p)
        groups = list(groups.values()); got = sorted(v for v in (value([p for g in random.choices(groups, k=len(groups)) for p in g]) for _ in range(draws)) if v is not None); out += [got[int(.025 * len(got))], got[int(.975 * len(got)) - 1]]
    return out


random.seed(5); say = lambda v, r, n=2: f"{v:.{n}f} ({r[0]:.{n}f} to {r[1]:.{n}f}; {r[2]:.{n}f} to {r[3]:.{n}f})"
counted = [c for c in calls.values() if c["twin"] == "0" and c["steady"]]; strangers = [float(c["stranger"]) for c in counted if c["stranger"]]
print(f"{len(calls)} calls, {len(counted)} counted, {len(pairs)} pairs\n1. Steady: {100 * sum(float(c['steady']) >= .3 for c in counted) / len(counted):.1f} of 100. Alike with a call an hour or more away: {100 * sum(s >= .25 for s in strangers) / len(strangers):.1f} of 100")
by_spacing = lambda p: {"one": 1, "two": 2}.get(p["spacing"], 0); by_place = lambda p: 1 if p["like"] >= .25 else 2 if p["like"] < .15 else 0; near = [p for p in pairs if p["apart"] <= 20]; mean = lambda test: lambda some: 100 * sum(map(test, some)) / len(some) if some else None
judged = [p for p in near if by_spacing(p)]; body = [p for p in judged if p["repeats"]]; f = lambda some: equal_age(some, by_spacing, "like"); g = lambda some: equal_age(some, by_place, "row"); f2 = lambda some: equal_age(some, by_spacing, "like_even"); g2 = lambda some: equal_age(some, by_place, "row_even"); n = lambda some, k: sum(p["spacing"] == k for p in some)
print(f"2. {n(judged, 'one')} pairs with one spacing, {n(judged, 'two')} with two: {say(f(judged), ranges(judged, f))}, evened out {say(f2(judged), ranges(judged, f2))}. With a second hump {n(body, 'one')} and {n(body, 'two')}: " + (say(f(body), ranges(body, f)) if f(body) is not None else "-"))
held = [p for p in near if p["steady"] and p["apart"] > .5]; print(f"3. {sum(by_place(p) == 1 for p in held)} pairs alike, {sum(by_place(p) == 2 for p in held)} not alike: {say(g(held), ranges(held, g))}, evened out {say(g2(held), ranges(held, g2))}")
soon = [p for p in pairs if p["next"] and .6 <= p["pause"] <= 2.5]; a = [p for p in soon if p["steady"]]; b = [p for p in soon if p["spacing"]]; same = mean(lambda p: p["like"] >= .25); one = mean(lambda p: p["spacing"] == "one")
print(f"4. Same place in {same(a):.0f} of 100 next calls ({len(a)}): {say(same(a), ranges(a, same), 0)}. One spacing in {one(b):.0f} of 100 next calls ({len(b)}): {say(one(b), ranges(b, one), 0)}")
