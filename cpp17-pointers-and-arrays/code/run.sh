#!/usr/bin/env bash
# CPP17's saved runs. Every command and output on screen in CPP17 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizers.) Each program is copied to a scratch folder, /cpp17, and built there,
# so the commands read exactly as on screen. Programs that crash or print a sanitizer report run in a real terminal
# (a pseudo-terminal, through `script`), so their messages land after the program's own lines, as they do for you.
# Addresses change from run to run. empty.cpp, average_count.cpp (its second call), wild.cpp and too_far.cpp have
# undefined behavior on purpose: another compiler, version or machine can do something else. No timings in this episode.
set -u
here=$(pwd)
w=/cpp17
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp problems/*.cpp "$w"/
cd "$w"

# A terminal session: print each command after a "$ " prompt, then run it in this same shell (stdout and stderr
# together, as a terminal shows them). The last exit status is carried over, so `echo $?` shows the real one.
session() {
    local last=0 cmd
    for cmd in "$@"; do
        printf '$ %s\n' "$cmd"
        (exit "$last"); eval "$cmd" 2>&1; last=$?
    done
}

# Run a program in a pseudo-terminal. A real terminal shows the sanitizer reports in color; here the colors are off,
# so the saved text has no color codes in it.
export ASAN_OPTIONS=color=never UBSAN_OPTIONS=color=never
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev
    script --version
} > "$here/TOOLCHAIN.txt"

CLANG='clang++ -std=c++23 -stdlib=libc++'
dis() { # object file, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s/,/^\$/p"' "$1" "$2"
}

# The cold open: twenty bytes in main, eight in the function, and the average of two scores instead of five.
session 'g++ -std=c++23 -o average average.cpp' './average' > "$here/output_average.txt"
session "$CLANG -o average average.cpp" './average' > "$here/output_average_clang.txt"

# A pointer: the address of an int, twice, because the address changes from run to run. How big the pointer is.
session 'g++ -std=c++23 -Wall -Wextra -o note note.cpp' './note' './note' > "$here/output_note.txt"
session 'g++ -std=c++23 -Wall -Wextra -o sizes sizes.cpp' './sizes' > "$here/output_sizes.txt"

# Following it, changing what it leads to, changing the pointer itself. The four meanings of * and &.
session 'g++ -std=c++23 -Wall -Wextra -o follow follow.cpp' './follow' > "$here/output_follow.txt"
session 'g++ -std=c++23 -Wall -Wextra -o symbols symbols.cpp' './symbols' > "$here/output_symbols.txt"
session 'g++ -std=c++23 -Wall -Wextra -o pair pair.cpp' './pair' > "$here/output_pair.txt"

# nullptr: g++ crashes, clang++ -O2 carries on with a score of 0, ASan names the line, a check avoids it.
{ session 'g++ -std=c++23 -Wall -Wextra -o empty empty.cpp'; tty_run ./empty; } > "$here/output_empty.txt"
{ session "$CLANG -Wall -Wextra -O2 -o empty empty.cpp"; tty_run ./empty; } > "$here/output_empty_clang_O2.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o empty empty.cpp'; tty_run ./empty; } > "$here/output_empty_asan.txt"
session 'g++ -std=c++23 -Wall -Wextra -o empty_checked empty_checked.cpp' './empty_checked' > "$here/output_empty_checked.txt"

# A pointer to a struct: ->, and a function that returns a pointer, or nullptr.
session 'g++ -std=c++23 -Wall -Wextra -o find find.cpp' './find' > "$here/output_find.txt"

# Pointer arithmetic: plus one is the next int (4 bytes on) or the next double (8 bytes on). Square brackets.
session 'g++ -std=c++23 -Wall -Wextra -o steps steps.cpp' './steps' > "$here/output_steps.txt"
session 'g++ -std=c++23 -Wall -Wextra -o brackets brackets.cpp' './brackets' > "$here/output_brackets.txt"

# The fixes: pass the count too (nobody checks it: the second call reads past the end), or a std::span.
session 'g++ -std=c++23 -Wall -Wextra -o average_count average_count.cpp' './average_count' > "$here/output_average_count.txt"
session 'g++ -std=c++23 -Wall -Wextra -o average_span average_span.cpp' './average_span' > "$here/output_average_span.txt"
session "$CLANG -Wall -Wextra -o average_span average_span.cpp" './average_span' > "$here/output_average_span_clang.txt"

# Walking with two pointers. The same loop with an index, a pointer and a range-for, in machine code.
session 'g++ -std=c++23 -Wall -Wextra -o walk walk.cpp' './walk' > "$here/output_walk.txt"
session 'g++ -std=c++23 -O2 -c loops.cpp' "$(dis loops.o by_index)" "$(dis loops.o by_pointer)" \
    "$(dis loops.o by_range)" > "$here/output_loops_asm.txt"

# Traps: a pointer nobody set, and one step too far (g++: the right total, by luck; clang++ -O2: zero in
# some runs and two in others, so count a hundred of them; ASan: the line).
{ session 'g++ -std=c++23 -Wall -Wextra -o wild wild.cpp'; tty_run ./wild; } > "$here/output_wild.txt"
session 'g++ -std=c++23 -Wall -Wextra -o too_far too_far.cpp' './too_far' > "$here/output_too_far.txt"
session "$CLANG -Wall -Wextra -O2 -o too_far too_far.cpp" 'for i in {1..100}; do ./too_far; done | sort | uniq -c' > "$here/output_too_far_clang_O2.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address -o too_far too_far.cpp'; tty_run ./too_far; } > "$here/output_too_far_asan.txt"

# In older code: C strings, and argv, a pointer to pointers.
session 'g++ -std=c++23 -Wall -Wextra -o words words.cpp' './words Ada Grace' > "$here/output_words.txt"

# Problem time: reverse in place; two sum in a sorted array, and how many looks each way takes for 1,000 numbers.
session 'g++ -std=c++23 -Wall -Wextra -o reverse reverse.cpp' './reverse' > "$here/output_reverse.txt"
session 'g++ -std=c++23 -Wall -Wextra -o two_sum two_sum.cpp' './two_sum' > "$here/output_two_sum.txt"
session 'g++ -std=c++23 -Wall -Wextra -O2 -o two_sum_steps two_sum_steps.cpp' './two_sum_steps' > "$here/output_two_sum_steps.txt"

# Interview corner: what does this print?
session 'g++ -std=c++23 -Wall -Wextra -o interview interview.cpp' './interview' > "$here/output_interview.txt"

# The Short: the array that forgot how long it is, and std::span.
session 'g++ -std=c++23 -o forgot forgot.cpp' './forgot' > "$here/output_short_forgot.txt"
session 'g++ -std=c++23 -o span forgot_span.cpp' './span' > "$here/output_short_span.txt"

cd /
rm -rf "$w"
