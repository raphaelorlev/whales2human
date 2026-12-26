"""The programs that read our tables of 2018 to 2019 and not the tracks, run again with the vertical of each period. Most are studies of others.

    python3 again.py OUT [TABLES]        numpy, no audio, three minutes. Writes one file for each program into OUT. TABLES: another folder than tables/

#2713, #2714, #2715, #2716 and #2718 of @cheack, the hour of #2725 of @solucas1, the first season of #1760, and two checks of ours. The programs are copied to a temporary folder and run there as they
are, but for two things: the checksums name the corrected tables, and the repair of the range (#2272) leaves 2018 to 2019 alone, since the corrected tables have the right
range already. For the forecasts 2017 to 2018 is taken from adeon/corrected, for the same reason."""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALL = HERE.parent
TIDE = ["tide-depth-development.csv", "tide-depth-test.csv"]
RUNS = [("depth-equal-days", "depth.py", ["--score"]), ("forecast-equal-days", "forecast.py", ["--score"]), ("depth-by-month", "month.py", ["--score"]),
        ("day-intervals", "cover.py", ["--score"]), ("days-in-a-row", "runs.py", ["--score"]), ("newcomer", "score.py", ["--first"]), ("moves-together", "place.py", []),
        ("adeon", "tide_depth_after.py", [*TIDE, "tide-depth-checked.csv"]), ("accepted-again/hour", "again.py", ["--score"]), ("accepted-again/hour", "half.py", [])]
MINE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE / "tables"
NEW = {"adeon/first-minutes.csv": MINE / "first-minutes.csv", "adeon/first-pairs.csv": MINE / "first-pairs.csv", "adeon/later-forecasts.csv": MINE / "later-forecasts.csv",
       "adeon/season-forecasts.csv": ALL / "adeon/corrected/season-forecasts.csv", "adeon/tide-depth-development.csv": MINE / "tide-depth-development.csv",
       "moves-together/development-whales.csv": MINE / "development-whales.csv", "moves-together/range-fix/development-whales.csv": MINE / "development-whales.csv"}
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    d = Path(d) / "experiments"
    for folder in dict.fromkeys(["adeon", *(r[0] for r in RUNS)]):
        shutil.copytree(ALL / folder, d / folder, ignore=shutil.ignore_patterns("*.png", "__pycache__"))
    swap = {sha(ALL / name): sha(new) for name, new in NEW.items()}
    for name, new in NEW.items():
        shutil.copy(new, d / name)
    for p in d.rglob("*.py"):
        s = t = p.read_text()
        for a, b in swap.items():
            t = t.replace(a, b)
        if p.name == "depth.py" and p.parent.name != "adeon":
            assert t.count("        if fixed:\n") == 1
            t = t.replace("        if fixed:\n", '        if fixed and name != "2018-2019":\n')
        if t != s:
            p.write_text(t)
    for folder, program, more in RUNS:
        r = subprocess.run([sys.executable, *(["-I"] if sys.flags.isolated else []), program, *more], capture_output=True, text=True, env=os.environ, cwd=d / folder)
        if r.returncode:
            sys.exit(folder + "\n" + r.stderr)
        name = folder if folder not in ("adeon", "moves-together") else program[:-3].replace("_", "-")
        name = name.replace("/", "-") + ("-half" if program == "half.py" else "")
        (out / f"{name}.txt").write_text(r.stdout)
        print(name, "done", flush=True)
