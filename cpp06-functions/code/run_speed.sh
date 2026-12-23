#!/usr/bin/env bash
# CPP06's copy-or-reference timings. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds with -O2, then times each program 5 times: a thousand calls to fits() with a text of ten million characters,
# passed by value (copied every time), then by const reference (never copied). The median is the one shown in the bars.
# output_fits_speed.txt is one terminal session (the first run of each); output_fits_runs.txt has every run's time.
# Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp fits_copy.cpp fits_ref.cpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
for p in fits_copy fits_ref; do
    g++ -std=c++23 -O2 -o "$p" "$p.cpp"
    ./$p > /dev/null # once untimed, so both start warm
done
session 'g++ -std=c++23 -O2 -o fits_copy fits_copy.cpp' 'time ./fits_copy' \
    'g++ -std=c++23 -O2 -o fits_ref fits_ref.cpp' 'time ./fits_ref' > "$here/output_fits_speed.txt"
TIMEFORMAT='%R'
{
    for p in fits_copy fits_ref; do
        for i in 1 2 3 4 5; do printf '%s %s\n' "$p" "$( { time ./$p > /dev/null; } 2>&1 )"; done
    done
} > "$here/output_fits_runs.txt"
rm -rf "$w"
