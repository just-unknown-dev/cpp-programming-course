#!/usr/bin/env bash
# CPP16's timings: making room for sixteen ints, on the stack and on the heap. From the code folder:
#   docker run --rm -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run_speed.sh
# Builds speed/box_stack.cpp and speed/box_heap.cpp with -O2; each makes, clears, uses and gives back a box of
# sixteen ints, a hundred million times. Then it times each program 5 times, in turns, so a busy moment on the
# machine doesn't hit only one of them; the median is the one shown in the bars. output_speed.txt is one terminal
# session (one run of each) with the machine code of both; output_speed_runs.txt has every run's time. Timings
# depend on the machine (here: Docker on an Intel Core i7-13700HX laptop), and this is the heap's easy case: one
# small block at a time, given back at once.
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
session 'g++ -std=c++23 -O2 -o box_stack box_stack.cpp' 'time ./box_stack' \
    'g++ -std=c++23 -O2 -o box_heap box_heap.cpp' 'time ./box_heap' > "$here/output_speed.txt"
dis() { # program, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s>:/,/^\$/p"' "$1" "$2"
}
session "$(dis box_stack 'work()')" > "$here/output_box_stack_asm.txt"
session "$(dis box_heap 'work()')" > "$here/output_box_heap_asm.txt"
TIMEFORMAT='%R'
for i in 1 2 3 4 5; do
    for p in box_stack box_heap; do
        printf '%s %s\n' "$p" "$( { time ./$p; } 2>&1 )"
    done
done > "$here/output_speed_runs.txt"
rm -rf "$w"
