#!/usr/bin/env bash
# CPP21's timings: adding up ten million ints in a vector and in a linked list. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds the two programs in speed/ with -O2. vector.cpp adds up a std::vector. list.cpp adds up a list whose nodes were
# made one after another and linked in that order, so they're neighbors in memory; with any argument, it links the same
# nodes in a random order. Each program times only the adding up, not the building, and prints it in milliseconds. Every
# version runs 5 times, in turns, so a busy moment on the machine doesn't hit only one of them; the median is the one
# shown in the bars. output_speed.txt is one terminal session (one run of each), output_speed_runs.txt has every run.
# Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop). It needs about 500 MB of memory.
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
session 'g++ -std=c++23 -O2 -Wall -Wextra -o vector vector.cpp' './vector' \
    'g++ -std=c++23 -O2 -Wall -Wextra -o list list.cpp' './list' './list scattered' > "$here/output_speed.txt"
for i in 1 2 3 4 5; do
    ./vector
    ./list
    ./list scattered
done > "$here/output_speed_runs.txt"
rm -rf "$w"
