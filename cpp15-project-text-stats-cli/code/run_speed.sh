#!/usr/bin/env bash
# CPP15's timings. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# The big text is made here by make_big.cpp, from the three stories (a fixed seed: the same file every time).
# 1. One shelf of jars, two ways (built with -O2): jars_walk.cpp reads label after label, jars_map.cpp uses std::map.
#    jars_looks.cpp counts how many labels each one reads.
# 2. The finished tool on the same text: the Debug build and the Release build.
# Five runs each; the median is the one shown in the bars (output_speed_runs.txt has every run). Timings depend on the
# machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
rm -rf /textstats
cp -r "$here/textstats" /textstats
cp "$here"/{make_big,jars_walk,jars_map,jars_looks}.cpp /textstats/
cd /textstats
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
for p in make_big jars_walk jars_map jars_looks; do g++ -std=c++23 -O2 -Wall -o $p $p.cpp; done
session './make_big stories/*.txt > big.txt' 'wc big.txt' 'head -n 3 big.txt' > "$here/output_big.txt"
session './jars_looks big.txt' > "$here/output_looks.txt"
for p in debug release; do cmake --preset $p > /dev/null; cmake --build build/$p > /dev/null; done
session 'build/release/textstats big.txt' > "$here/output_big_stats.txt"
session 'time ./jars_walk big.txt' 'time ./jars_map big.txt' > "$here/output_jars.txt"
TIMEFORMAT='%R'
for i in 1 2 3 4 5; do
    for p in ./jars_walk ./jars_map build/debug/textstats build/release/textstats; do
        printf '%s %s\n' "$p" "$( { time $p big.txt > /dev/null; } 2>&1 )"
    done
done | sort -s -k1,1 > "$here/output_speed_runs.txt"
cd /
rm -rf /textstats
