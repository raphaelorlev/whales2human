"""Four planned scores of shared depth, with strangers from the whale's own recorder and with those of any recorder at the site, as first scored

    python3 own_depth.py        from the folder own-recorder, half a minute, numpy

The programs called one recorder what is one site, the first three letters. But each recorder has its own zero for bearings, so "within 700 m of the place" meant
nothing between two of them. Here only that is changed: every deployment is its own station, for the fit of depth on range and bearing and for the strangers."""
import contextlib
import importlib.util
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def module(path, name):
    sys.path.insert(0, str(path.parent))
    sys.modules.pop("whales", None)
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    sys.path.pop(0)
    return m


def lines(run, *keep):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        run()
    return [x.strip() for x in f.getvalue().splitlines() if re.search("|".join(keep), x)]


E = module(HERE / "depth-elsewhere/elsewhere.py", "elsewhere")
A = module(HERE / "depth-ahead/ahead.py", "ahead")
D = module(HERE / "depth-by-distance/distance.py", "distance")
runs = {"T-2559, shared depth at two more places": (E, lambda: E.score(E.load(HERE / "depth-elsewhere/elsewhere.csv")), ("one recording", "less strangers", "->")),
        "T-2559, the escarpment beside it": (E, lambda: E.score(E.load(HERE / "depth-elsewhere/escarpment.csv")), ("one recording", "less strangers", "->")),
        "depth of a later whale, test": (A.E, lambda: A.score("test"), ("earlier and later", "without 10", "less the usual", "HELD|NOT CONF", "forecast")),
        "shared depth by distance, test": (D.E, lambda: D.score("test"), ("nearer than", "the same less", "HELD|NOT CONF"))}
for title, (m, run, keep) in runs.items():
    print(title)
    first = m.Whales.__init__
    for own in (False, True):
        if own:
            def init(self, *a, _f=first):
                _f(self, *a)
                self.station = self.dep.copy()
            m.Whales.__init__ = init
        print("  own recorder" if own else "  as first scored")
        for x in lines(run, *keep):
            print("   ", x)
    m.Whales.__init__ = first
