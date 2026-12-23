#!/usr/bin/env bash
# CPP14's timings: what the sanitizers cost. From the code folder:
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds speed/primes.cpp (it counts the primes up to 1 million by crossing out multiples, 200 times over,
# so the numbers stay in the processor's cache and the memory's other users matter less) with -O2 and different
# sanitizers, then times each build 5 times, in turns, so a busy moment on the machine doesn't hit only one of them.
# The median is the one for the bars, if the runs are steady (make_cpp14_data.py checks). output_speed.txt is one terminal session (one run of the first and the last
# build); output_speed_runs.txt has every run's time. Timings depend on the machine (here: Docker on an Intel Core
# i7-13700HX laptop) and on the program: another program can lose much more, or much less.
set -u
here=$(pwd)
w=$(mktemp -d)
cp speed/primes.cpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
session 'g++ -std=c++23 -O2 -o primes primes.cpp' 'time ./primes' \
    'g++ -std=c++23 -O2 -fsanitize=address,undefined -o primes_san primes.cpp' 'time ./primes_san' > "$here/output_speed.txt"
g++ -std=c++23 -O2 -o plain primes.cpp
g++ -std=c++23 -O2 -fsanitize=undefined -o undefined primes.cpp
g++ -std=c++23 -O2 -fsanitize=address -o address primes.cpp
g++ -std=c++23 -O2 -fsanitize=address,undefined -o both primes.cpp
TIMEFORMAT='%R'
for i in 1 2 3 4 5; do
    for p in plain undefined address both; do
        printf '%s %s\n' "$p" "$( { time ./$p > /dev/null; } 2>&1 )"
    done
done > "$here/output_speed_runs.txt"
rm -rf "$w"
