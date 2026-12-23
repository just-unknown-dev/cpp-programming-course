#!/usr/bin/env bash
# CPP11's timings. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# 1. two_sum, built four times from the same source and the same CMakeLists.txt (steps/2_cxx23): no build type, Debug,
#    a misspelled one (Relase), and Release. Each program is timed 5 times (elapsed seconds), taking turns.
# 2. The eleven programs in problems/: compiled one after another with g++, then with one `cmake --build` (Ninja, which
#    uses every processor core). Each 5 times, always from scratch.
# output_two_sum_runs.txt and output_problems_runs.txt have every run's time; the medians are the ones shown. Timings depend
# on the machine (here: Docker on an Intel Core i7-13700HX laptop, 24 logical processors).
set -u
here=$(pwd)
rm -rf /toolbox /problems
cp -r "$here/toolbox" /toolbox
cp -r "$here/problems" /problems
TIMEFORMAT='%R'

cd /toolbox
cp "$here/steps/2_cxx23/CMakeLists.txt" .
cmake -B none -G Ninja > /dev/null && cmake --build none > /dev/null
for t in Debug Relase Release; do
    cmake -B $t -G Ninja -DCMAKE_BUILD_TYPE=$t > /dev/null && cmake --build $t > /dev/null
done
{
    for i in 1 2 3 4 5; do
        for t in none Debug Relase Release; do printf '%s %s\n' "$t" "$( { time ./$t/two_sum > /dev/null; } 2>&1 )"; done
    done
} > "$here/output_two_sum_runs.txt"

cd /problems
cmake -B build -G Ninja > /dev/null
{
    for i in 1 2 3 4 5; do
        mkdir -p one
        printf 'one_by_one %s\n' "$( { time for f in *.cpp; do g++ -std=c++23 -Wall -Wextra -o "one/${f%.cpp}" "$f"; done; } 2>&1 )"
        rm -rf one
        cmake --build build --target clean > /dev/null
        printf 'ninja %s\n' "$( { time cmake --build build > /dev/null; } 2>&1 )"
    done
} > "$here/output_problems_runs.txt"
nproc > "$here/output_cores.txt"
cd /
rm -rf /toolbox /problems
