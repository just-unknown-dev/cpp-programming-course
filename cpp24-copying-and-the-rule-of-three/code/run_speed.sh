#!/usr/bin/env bash
# CPP24's timings: what a copy of ten million scores costs. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds the two programs in speed/ with -O2. Each calls a function a hundred times that only reads the first score:
# by_value.cpp takes the Scores by value, by_reference.cpp by const reference. Each measures its own loop with a steady
# clock. They run 5 times each, in turns, so a busy moment on the machine doesn't hit only one of them; the median is the
# one shown in the bars. output_speed.txt is one terminal session (one run of each), output_speed_runs.txt has every run.
# Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp speed/*.cpp scores.hpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
session 'g++ -std=c++23 -O2 -Wall -Wextra -o by_value by_value.cpp' './by_value' \
    'g++ -std=c++23 -O2 -Wall -Wextra -o by_reference by_reference.cpp' './by_reference' > "$here/output_speed.txt"
for i in 1 2 3 4 5; do
    for p in by_value by_reference; do
        printf '%s %s\n' "$p" "$(./$p | sed -n 's/.*, \([0-9.]*\) ms$/\1/p')"
    done
done > "$here/output_speed_runs.txt"
rm -rf "$w"
