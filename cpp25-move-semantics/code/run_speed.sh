#!/usr/bin/env bash
# CPP25's timings: what a copy costs next to a move, and what one word does for a vector. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds the four programs in speed/ with -O2.
#   copy.cpp, move.cpp            hand over ten million scores, once: `archive = scores` or `archive = std::move(scores)`
#   million_maybe.cpp, million.cpp  one push_back into a full vector of a million players, whose move constructor is without
#                                 or with noexcept. They also count the copies: that number doesn't depend on the machine.
# Each measures its own line with a steady clock. They run 5 times each, in turns, so a busy moment on the machine doesn't hit
# only one of them; the median is the one shown in the bars. output_speed.txt is one terminal session (one run of each),
# output_speed_runs.txt has every run.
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
PROGRAMS='copy move million_maybe million'
commands=()
for p in $PROGRAMS; do commands+=("g++ -std=c++23 -O2 -Wall -Wextra -o $p $p.cpp" "./$p"); done
session "${commands[@]}" > "$here/output_speed.txt"
for i in 1 2 3 4 5; do
    for p in $PROGRAMS; do
        printf '%s %s\n' "$p" "$(./$p | sed -n 's/^\([0-9.]*\) ms$/\1/p')"
    done
done > "$here/output_speed_runs.txt"
rm -rf "$w"
