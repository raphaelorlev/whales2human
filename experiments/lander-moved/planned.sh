#!/bin/sh
# The planned tests on the two later seasons, 2019-2020 and 2017-2018, on another set of tracks. Used for other depths of water.
#    sh planned.sh PLAIN OUT
# PLAIN holds the tracks of the landers, NAME.pkl, before echo_check.py. OUT gets the text of each result. The weights of forecast.txt come from tables/development-whales.csv.
set -e
P=$(cd "$1" && pwd); mkdir -p "$2"; O=$(cd "$2" && pwd); H=$(cd "$(dirname "$0")" && pwd); X=$(cd "$H/.." && pwd)
mkdir "$O/work"    # stops here if OUT has a folder of this name already, and deletes nothing
cp -r "$X/adeon" "$X/moves-together" "$O/work/"
A="$P/ble705.pkl $P/sav679.pkl $P/wil532.pkl $P/chb706.pkl"; B="$P/ble501.pkl $P/ble508.pkl $P/sav505.pkl $P/sav510.pkl $P/wil379.pkl $P/wil511.pkl"
cd "$O/work/adeon"
python3 heading.py $A > "$O/planned-course.txt"
python3 vertical.py $A > "$O/planned-depth-same-minute.txt"
python3 formation.py $A > "$O/planned-side-by-side.txt"
cd ../moves-together
python3 moves.py $A $B > "$O/planned-up-and-down.txt"
python3 hour.py make test-whales.csv $A $B > /dev/null
python3 hour.py score test-whales.csv > "$O/planned-hour.txt"
python3 company.py test-whales.csv > "$O/planned-opposite-ways.txt"
cp "$H/tables/development-whales.csv" .
python3 review.py > "$O/planned-forecast.txt"
rm -r "$O/work"
