#!/usr/bin/env bash
# CPP13's speed comparison: is_anagram by sorting (anagram/2_sorted) and by counting (anagram/5_fixed), on two texts of
# ten million letters. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# speed.cpp times only the call to is_anagram. Built with -O2, five runs each; the median is the one shown in the bars.
# output_speed_runs.txt has every run. Timings depend on the machine (here: Docker on an Intel Core i7-13700HX laptop).
set -u
here=$(pwd)
w=$(mktemp -d)
cp speed.cpp anagram/anagram.hpp "$w"/
cp anagram/2_sorted/anagram.cpp "$w/sorted.cpp"
cp anagram/5_fixed/anagram.cpp "$w/count.cpp"
cd "$w"
for v in sorted count; do
    g++ -std=c++23 -O2 -o "$v" speed.cpp "$v.cpp"
done
{
    for v in sorted count; do
        for i in 1 2 3 4 5; do printf '%s %s\n' "$v" "$(./$v)"; done
    done
} > "$here/output_speed_runs.txt"
rm -rf "$w"
