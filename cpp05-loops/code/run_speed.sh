#!/usr/bin/env bash
# CPP05's prime timings. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds with -O2 (as online judges do), then times each program 5 times on 1,000,000,007 (a prime, so neither loop
# stops early); the median is the one shown in the bars. output_prime_speed.txt is one terminal session (the first
# run of each); output_prime_runs.txt has every run's time. Timings depend on the machine (here: Docker on an Intel
# Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp prime_slow.cpp prime.cpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
for p in prime_slow prime; do
    g++ -std=c++23 -O2 -o "$p" "$p.cpp"
done
session 'g++ -std=c++23 -O2 -o prime_slow prime_slow.cpp' 'time ./prime_slow <<< 1000000007' \
    'g++ -std=c++23 -O2 -o prime prime.cpp' 'time ./prime <<< 1000000007' > "$here/output_prime_speed.txt"
TIMEFORMAT='%R'
{
    for p in prime_slow prime; do
        for i in 1 2 3 4 5; do printf '%s %s\n' "$p" "$( { time ./$p <<< 1000000007 > /dev/null; } 2>&1 )"; done
    done
} > "$here/output_prime_runs.txt"
rm -rf "$w"
