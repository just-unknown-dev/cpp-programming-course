#!/usr/bin/env bash
# CPP10's compile times. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# The same three-line main three ways: #include <print>, #include <bits/stdc++.h> (the whole library, a GCC-only
# header) and `import std;`. Each is compiled to an object file (-c, no linking) five times, in turns, and the median is
# the one shown in the bars. The std module itself is built first; that is timed five times too (it is needed once).
# output_compile_speed.txt is one terminal session (the first run of each); output_compile_runs.txt has every run's
# time. Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp speed/include_print.cpp speed/include_all.cpp speed/import_std.cpp "$w"/
cd "$w"
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}
std='g++ -std=c++23 -fmodules -c -fsearch-include-path bits/std.cc'
print='g++ -std=c++23 -c include_print.cpp'
all='g++ -std=c++23 -c include_all.cpp'
import='g++ -std=c++23 -fmodules -c import_std.cpp'
# One untimed round first, so every file is already in the disk cache.
for c in "$std" "$print" "$all" "$import"; do eval "$c"; done
session "time $print" "time $all" "time $std" "time $import" > "$here/output_compile_speed.txt"
TIMEFORMAT='%R'
{
    for i in 1 2 3 4 5; do
        printf 'std_module %s\n' "$( { time eval "$std"; } 2>&1 )"
        printf 'include_print %s\n' "$( { time eval "$print"; } 2>&1 )"
        printf 'include_all %s\n' "$( { time eval "$all"; } 2>&1 )"
        printf 'import_std %s\n' "$( { time eval "$import"; } 2>&1 )"
    done
} > "$here/output_compile_runs.txt"
cd "$here"
rm -rf "${w:?}"
