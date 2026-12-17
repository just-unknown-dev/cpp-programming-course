#!/usr/bin/env bash
# CPP03's fast-I/O timings. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash speed/run_speed.sh
# Builds with -O2 (as online judges do), then times each program 5 times; the median is the one shown in the bars.
# output_speed.txt is one terminal session (the first run of each); output_speed_runs.txt has every run's time.
# Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp speed/*.cpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
for p in sum sum_fast lines_endl lines_newline; do
    g++ -std=c++23 -O2 -o "$p" "$p.cpp"
done
seq 1 5000000 > numbers.txt
{
    session 'seq 1 5000000 > numbers.txt' 'g++ -std=c++23 -O2 -o sum sum.cpp' 'time ./sum < numbers.txt' \
        'g++ -std=c++23 -O2 -o sum_fast sum_fast.cpp' 'time ./sum_fast < numbers.txt'
    session 'g++ -std=c++23 -O2 -o lines_endl lines_endl.cpp' 'time ./lines_endl > out.txt' \
        'g++ -std=c++23 -O2 -o lines_newline lines_newline.cpp' 'time ./lines_newline > out.txt'
} > "$here/output_speed.txt"
TIMEFORMAT='%R'
{
    for p in sum sum_fast; do
        for i in 1 2 3 4 5; do printf '%s %s\n' "$p" "$( { time ./$p < numbers.txt > /dev/null; } 2>&1 )"; done
    done
    for p in lines_endl lines_newline; do
        for i in 1 2 3 4 5; do printf '%s %s\n' "$p" "$( { time ./$p > out.txt; } 2>&1 )"; done
    done
} > "$here/output_speed_runs.txt"
wc -l < out.txt > "$here/output_speed_lines.txt"
rm -rf "$w"
