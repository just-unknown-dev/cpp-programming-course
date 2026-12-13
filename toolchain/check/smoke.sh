#!/usr/bin/env bash
# Smoke test for the course image: both compilers and standard libraries, the sanitizers, gdb, CMake + GoogleTest,
# and two small sample programs (scores.cpp, bytes.cpp). From the repo root:
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined -v "$PWD:/work" -w /work \
#     justknown/cpp-course:1 bash toolchain/check/smoke.sh
set -u
cd "$(dirname "$0")"
out=$(mktemp -d)
step() { printf '\n== %s\n' "$*"; }

step versions
g++ --version | head -1
clang++ --version | head -1
cmake --version | head -1
echo "ninja $(ninja --version)"
gdb --version | head -1
lldb --version | head -1
dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev cmake ninja-build gdb libgtest-dev

for c in "g++" "clang++ -stdlib=libc++"; do
    step "scores.cpp and bytes.cpp with $c"
    $c -std=c++23 -Wall -Wextra -o "$out/scores" scores.cpp && "$out/scores"
    $c -std=c++23 -Wall -Wextra -o "$out/bytes" bytes.cpp && "$out/bytes"
done

step "gdb: watch total in sum() (every change: total, x), then sizeof(scores) in main"
g++ -std=c++23 -g -O0 -o "$out/scores-g" scores.cpp
gdb -q -batch -x watch.gdb "$out/scores-g" 2>&1 | grep -E '^total changed'
gdb -q -batch -ex 'break scores.cpp:12' -ex 'run' -ex 'p sizeof(scores)' "$out/scores-g" 2>&1 | grep '^\$'

step "AddressSanitizer (g++): reading one past the end"
g++ -std=c++23 -g -fsanitize=address -o "$out/oob" oob.cpp && "$out/oob" 2>&1 | grep -m1 -E 'ERROR: AddressSanitizer'
step "LeakSanitizer (clang++): a new[] never deleted"
clang++ -std=c++23 -g -fsanitize=address -o "$out/leak" leak.cpp && "$out/leak" 2>&1 | grep -m2 -E 'ERROR: LeakSanitizer|Direct leak'
step "UBSan (clang++): signed overflow"
clang++ -std=c++23 -stdlib=libc++ -fsanitize=undefined -o "$out/overflow" overflow.cpp && "$out/overflow" 2>&1 | grep -m1 'runtime error'
step "ThreadSanitizer (g++): two threads, one counter"
g++ -std=c++23 -g -fsanitize=thread -o "$out/race" race.cpp && "$out/race" 2>&1 | grep -m1 -E 'WARNING: ThreadSanitizer'
step "CMake + Ninja + GoogleTest (g++)"
cmake -S gtest -B "$out/gt" -G Ninja -DCMAKE_CXX_COMPILER=g++ > /dev/null && cmake --build "$out/gt" > /dev/null && "$out/gt/sum_test" | tail -1
rm -rf "$out"
