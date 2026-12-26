#!/bin/sh
# Every published result with a depth or course from AMAR384, with the programs of the repository.
#    sh rescore.sh PLAIN CHECKED OUT
# PLAIN and CHECKED hold the tracks of the landers, NAME.pkl, before and after echo_check.py. OUT gets a copy of the programs and the text of each result.
# Needs experiments/ with adeon, moves-together, depth-ahead, depth-by-distance, depth-elsewhere, newcomer-depth and dive-step.
set -e
P=$(cd "$1" && pwd); C=$(cd "$2" && pwd); mkdir -p "$3"; O=$(cd "$3" && pwd); X=$(cd "$(dirname "$0")/.." && pwd)
mkdir "$O/work"    # stops here if OUT has a folder of this name already, and deletes nothing
for d in adeon moves-together depth-ahead depth-by-distance depth-elsewhere newcomer-depth dive-step; do cp -r "$X/$d" "$O/work/"; done
cd "$O/work/adeon"
python3 heading.py "$P/ble384.pkl" > "$O/course.txt"
python3 vertical.py "$P/ble384.pkl" > "$O/depth-same-minute.txt"
python3 formation.py "$P/ble384.pkl" > "$O/side-by-side.txt"
python3 ../moves-together/moves.py "$P/ble384.pkl" > "$O/up-and-down.txt"
python3 tide_depth.py table tide.csv ble384="$P/ble384.pkl" > /dev/null
python3 tide_depth.py development tide.csv > "$O/tide.txt"
python3 same_range.py write-first "$P/ble384.pkl" "$P/sav509.pkl" "$P/wil504.pkl"
python3 same_range.py first > "$O/depth-less-strangers.txt"
mkdir -p "$O/tables"; cp first-minutes.csv first-pairs.csv "$O/tables/"; cp tide.csv "$O/tables/tide-depth-development.csv"
cd ../moves-together
python3 hour.py make whales.csv "$P/ble384.pkl" "$P/sav509.pkl" "$P/wil504.pkl" > /dev/null
python3 hour.py score whales.csv > "$O/hour.txt"
cp whales.csv "$O/tables/development-whales.csv"
cp whales.csv development-whales.csv; cp range-fix/test-whales.csv .                       # these four mix the seasons, or learn from 2018-2019
python3 review.py > "$O/forecast.txt"
python3 scene.py > "$O/forecast-one-for-all.txt"
python3 reach_after.py > "$O/reach-three-seasons.txt"
python3 company_after.py > "$O/opposite-ways-three-seasons.txt"
A=""; for n in ble384 ble705 ble508 ble501 sav505 sav509 sav510 sav679 wil379 wil504 wil511 wil532; do A="$A $n=$C/$n.pkl"; done
cd ../depth-ahead
python3 whales.py whales.csv $A > /dev/null
python3 ahead.py score development > "$O/ahead-development.txt"
python3 ahead.py score test > "$O/ahead-test.txt"
python3 waits.py > "$O/ahead-waits.txt"
python3 own_past.py table own_past.csv ble384="$C/ble384.pkl" ble705="$C/ble705.pkl" ble508="$C/ble508.pkl" > /dev/null
python3 own_past.py score own_past.csv > "$O/own-past.txt"
cp whales.csv ../depth-by-distance/; cp whales.csv "$O/tables/"
cd ../depth-by-distance
python3 distance.py score development > "$O/distance-development.txt"
python3 distance.py score test > "$O/distance-test.txt"
cd ../depth-elsewhere
python3 elsewhere.py table escarpment.csv ble384="$C/ble384.pkl" ble705="$C/ble705.pkl" ble508="$C/ble508.pkl" ble501="$C/ble501.pkl" > /dev/null
python3 elsewhere.py score escarpment.csv > "$O/escarpment.txt"
cd ../newcomer-depth
python3 newcomer.py table development.csv ble384="$C/ble384.pkl" ble705="$C/ble705.pkl" > /dev/null
python3 newcomer.py score development.csv > "$O/newcomers.txt"
cd ../dive-step
python3 step.py table development.csv.gz ble384="$P/ble384.pkl" > /dev/null
python3 step.py score development.csv.gz > "$O/dive-step.txt"
cd ../adeon
python3 season_tables.py later "$P/ble384.pkl" "$P/sav509.pkl" "$P/wil504.pkl" "$P/ble705.pkl" "$P/sav679.pkl" "$P/wil532.pkl" > "$O/group-course.txt"
cp later-forecasts.csv "$O/tables/"
rm -r "$O/work"
