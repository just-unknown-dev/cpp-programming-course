#!/usr/bin/env bash
# CPP20's timings: what it costs to copy a shared_ptr. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds the three programs in speed/ with -O2. Each calls a small function a hundred million times: no_copies.cpp passes the
# int by const reference, copies.cpp passes the shared_ptr by value (one more owner, and one less, per call), and
# two_threads.cpp is copies.cpp in a program that has started a second thread. ([[gnu::noipa]] keeps the optimizer from
# looking into the function, so every call really happens.) Then it times each program 5 times, in turns, so a busy moment on
# the machine doesn't hit only one of them; the median is the one shown in the bars. output_speed.txt is one terminal session
# (one run of each), output_speed_runs.txt has every run's time. Timings depend on the machine (here: Docker on an Intel Core
# i7-13700HX laptop) and on the library: g++'s, on Linux, uses a cheaper counter while a program has only one thread.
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
session 'g++ -std=c++23 -O2 -Wall -Wextra -o no_copies no_copies.cpp' 'time ./no_copies' \
    'g++ -std=c++23 -O2 -Wall -Wextra -o copies copies.cpp' 'time ./copies' \
    'g++ -std=c++23 -O2 -Wall -Wextra -o two_threads two_threads.cpp' 'time ./two_threads' > "$here/output_speed.txt"
TIMEFORMAT='%R'
for i in 1 2 3 4 5; do
    for p in no_copies copies two_threads; do
        printf '%s %s\n' "$p" "$( { time ./$p > /dev/null; } 2>&1 )"
    done
done > "$here/output_speed_runs.txt"
rm -rf "$w"
