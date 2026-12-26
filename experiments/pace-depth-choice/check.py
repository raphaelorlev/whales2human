"""Rebuild choices and errors by SQL joins, independent of score.py."""
import csv
import gzip
import hashlib
import sqlite3
from pathlib import Path

here = Path(__file__).resolve().parent
db = sqlite3.connect(":memory:")
for line in (here / "inputs.sha256").read_text().splitlines():
    digest, name = line.split()
    path = here.parent / "whale-minutes" / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    table = name.split("/")[0] if "/" in name else "days"
    with (gzip.open if name.endswith(".gz") else open)(path, "rt") as source:
        reader = csv.reader(source)
        header = next(reader)
        prefix = [] if table == "days" else [path.name.split(".")[0]]
        fields = (["recorder"] if prefix else []) + header
        schema = [f'"{k}" ' + ("TEXT" if k in {"recording","recorder","kind","day"}
                               else "REAL") for k in fields]
        db.execute(f"CREATE TABLE IF NOT EXISTS {table} ({','.join(schema)})")
        db.executemany(f"INSERT INTO {table} VALUES ({','.join('?' for _ in fields)})",
                       (prefix + [x or None for x in row] for row in reader))

db.executescript("""
CREATE INDEX lookup ON minutes(recorder, recording, whale, minute);
CREATE TEMP TABLE eligible AS
WITH dates AS (
  SELECT DISTINCT day FROM days WHERE recorder LIKE 'BLE%'
), runs AS (
  SELECT day, julianday(substr(day,1,4)||'-'||substr(day,5,2)||'-'||substr(day,7,2))
         - row_number() OVER (ORDER BY day) AS block FROM dates
)
SELECT m.*, r.seconds, block, cast(round(10*m.bearing) AS INT) AS angle
FROM minutes m JOIN whales w USING(recorder, recording, whale)
JOIN recordings r USING(recorder, recording)
JOIN days d ON d.recorder=m.recorder AND d.day=substr(m.recording,1,8)
JOIN runs USING(day)
WHERE r.fit>=70 AND coalesce(d.kind,'')!='other' AND w.steady>=60
  AND w.uneven>=0.5 AND w.uneven<10 AND m.depth IS NOT NULL
  AND m.bearing IS NOT NULL AND m.interval IS NOT NULL AND r.seconds>=60*(m.minute+1);

CREATE TEMP TABLE choices AS
WITH triples AS (
  SELECT b.recorder, b.recording, b.minute, b.whale, b.block, b.seconds,
         a.whale AS i, c.whale AS j, a.interval AS ai, c.interval AS ci,
         a.depth AS x, c.depth AS z, 2*b.depth-prev.depth AS h,
         abs(a.angle-b.angle) AS ab, abs(a.angle-c.angle) AS ac,
         abs(b.angle-c.angle) AS bc
  FROM eligible b JOIN eligible a USING(recorder,recording,minute)
  JOIN eligible c USING(recorder,recording,minute)
  JOIN minutes prev ON prev.recorder=b.recorder AND prev.recording=b.recording
    AND prev.whale=b.whale AND prev.minute=b.minute-1
  WHERE a.whale<c.whale AND b.whale NOT IN (a.whale,c.whale) AND prev.depth IS NOT NULL
), angles AS (
  SELECT *, min(ab,3600-ab,ac,3600-ac,bc,3600-bc) AS gap FROM triples
), ranked AS (
  SELECT *, row_number() OVER (
    PARTITION BY recorder,recording,whale,minute ORDER BY gap DESC,i,j) AS choice
  FROM angles
)
SELECT r.*, max(h-10,min(h+10,CASE WHEN ai<ci THEN x ELSE z END)) AS fast,
       max(h-10,min(h+10,CASE WHEN ai<ci THEN z ELSE x END)) AS slow,
       CASE WHEN r.seconds>=60*(r.minute+3) THEN f.depth END AS y
FROM ranked r LEFT JOIN minutes f ON f.recorder=r.recorder AND f.recording=r.recording
  AND f.whale=r.whale AND f.minute=r.minute+2
WHERE choice=1 AND gap>=200 AND ai!=ci;
""")
print("issued, scored, differing, differing runs", db.execute("""
SELECT count(*), count(y), sum(y IS NOT NULL AND fast!=slow),
       count(DISTINCT CASE WHEN y IS NOT NULL AND fast!=slow THEN block END) FROM choices
""").fetchone())
print("runs, fast, equal, ceiling, deeper, slower, history", db.execute("""
WITH files AS (
 SELECT block, avg(abs(y-fast)) a, avg(abs(y-(fast+slow)/2.0)) b, avg(abs(fast-slow)/2.0) c,
        avg(abs(y-max(h-10,min(h+10,max(x,z))))) d, avg(abs(y-slow)) e, avg(abs(y-h)) f
 FROM choices WHERE y IS NOT NULL GROUP BY block, recorder, recording
), blocks AS (
 SELECT avg(a) x, avg(b) y, avg(c) z, avg(d) u, avg(e) v, avg(f) w FROM files GROUP BY block
)
SELECT count(*), avg(x), avg(y), avg(z), avg(u), avg(v), avg(w) FROM blocks
""").fetchone())
