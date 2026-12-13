#!/usr/bin/env bash
# CPP01's speed race: the same prime count (trial division below 2,000,000) as C++ (g++ -O2) and as Python (CPython),
# timed with bash's `time`. Writes ../output_speed.txt. Times change from run to run and machine to machine: the
# episode shows one saved run. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash speed/run_speed.sh
set -u
here=$(pwd)
w=$(mktemp -d)
mkdir "$w/speed" && cp speed/primes.cpp speed/primes.py "$w/speed/"
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
session 'g++ -std=c++23 -O2 -o primes speed/primes.cpp' 'time ./primes' 'time python3 speed/primes.py' \
    > "$here/output_speed.txt"
rm -rf "$w"
