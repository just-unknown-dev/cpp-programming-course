#!/usr/bin/env bash
# CPP14's saved runs. Every command and output on screen in CPP14 comes from the files this writes.
# From this folder (Git Bash on Windows: prefix MSYS_NO_PATHCONV=1 and use "$(pwd -W)"):
#   docker run --rm --cap-add=SYS_PTRACE --security-opt seccomp=unconfined \
#     -v "$PWD:/work" -w /work justknown/cpp-course:1 bash run.sh
# (The two extra options are for the sanitizers.) Each program is copied to a scratch folder, /cpp14, and built there,
# so the commands read exactly as on screen. Programs that print a sanitizer report or crash run in a real terminal
# (a pseudo-terminal, through `script`), so their messages land between the program's own lines, as they do for you.
# Nearly everything here is undefined behavior: another compiler, version, machine or day can print something else.
# Addresses and process numbers in the reports change from run to run. The timings are in run_speed.sh.
set -u
here=$(pwd)
w=/cpp14
rm -rf "$w"; mkdir -p "$w"
cp ./*.cpp quiz/*.cpp "$w"/
cp -r party "$w"/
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

# Run a program in a pseudo-terminal, and keep its exit status in $status. A real terminal shows the reports in color;
# here the colors are off, so the saved text has no color codes in it.
export UBSAN_OPTIONS=color=never ASAN_OPTIONS=color=never MSAN_OPTIONS=color=never TSAN_OPTIONS=color=never
status=0
tty_run() {
    printf '$ %s\n' "$1"
    script -qfec "$1" /dev/null < /dev/null | tr -d '\r'
    status=${PIPESTATUS[0]}
}

{
    g++ --version | head -1
    clang++ --version | head -1
    dpkg-query -W -f='${Package} ${Version}\n' clang-23 libc++-23-dev cmake ninja-build libgtest-dev
    script --version
} > "$here/TOOLCHAIN.txt"

CLANG='clang++ -std=c++23 -stdlib=libc++'
dis() { # object file, function -> an objdump command that shows only that function
    printf 'objdump -d -C -M intel --no-addresses --no-show-raw-insn %s | sed -n "/^<%s>:/,/^\$/p"' "$1" "$2"
}

# x + 1 > x with the biggest int: clang++ without optimization, then with -O2; and why, in machine code.
session "$CLANG -o grows grows.cpp" './grows' > "$here/output_grows_O0.txt"
session "$CLANG -O2 -o grows grows.cpp" './grows' > "$here/output_grows_O2.txt"
session "$CLANG -c grows.cpp" "$(dis grows.o 'grows(int)')" > "$here/output_grows_asm_O0.txt"
session "$CLANG -O2 -c grows.cpp" "$(dis grows.o 'grows(int)')" > "$here/output_grows_asm_O2.txt"

# The guest list: a loop that reads a fifth number of four. g++ says nothing with -Wall -Wextra. 99 isn't on the list.
session 'g++ -std=c++23 -Wall -Wextra -o guests guests.cpp' './guests' > "$here/output_guests_O0.txt"
session 'g++ -std=c++23 -Wall -Wextra -O2 -o guests guests.cpp' './guests' > "$here/output_guests_O2.txt"
session 'g++ -std=c++23 -c guests.cpp' "$(dis guests.o 'on_list(int)')" > "$here/output_guests_asm_O0.txt"
session 'g++ -std=c++23 -O2 -c guests.cpp' "$(dis guests.o 'on_list(int)')" > "$here/output_guests_asm_O2.txt"

# Doubling while n is above zero: without optimization the overflow happens to end the loop; with -O2 it never ends
# (head cuts it off). The same loop with printf, in machine code: a compare and a jump, then only a jump.
session 'g++ -std=c++23 -Wall -Wextra -o doubling doubling.cpp' './doubling | wc -l' './doubling | tail -n 2' \
    > "$here/output_doubling_O0.txt"
session 'g++ -std=c++23 -Wall -Wextra -O2 -o doubling doubling.cpp' './doubling | head -n 35 | tail -n 5' \
    > "$here/output_doubling_O2.txt"
session 'g++ -std=c++23 -o doubling_printf doubling_printf.cpp' "$(dis doubling_printf main)" > "$here/output_doubling_asm_O0.txt"
session 'g++ -std=c++23 -O2 -o doubling_printf doubling_printf.cpp' "$(dis doubling_printf main)" > "$here/output_doubling_asm_O2.txt"

# A bool nobody set: g++, clang++, and clang++ -O2, which prints nothing at all, because main is empty.
session 'g++ -std=c++23 -o ready ready.cpp' './ready' > "$here/output_ready_gcc.txt"
session "$CLANG -o ready ready.cpp" './ready' > "$here/output_ready_clang_O0.txt"
session "$CLANG -O2 -o ready ready.cpp" './ready' 'echo $?' > "$here/output_ready_clang_O2.txt"
session "$CLANG -O2 -S -o - ready.cpp | sed -n '/^main:/,/^.Lfunc_end/p'" > "$here/output_ready_asm_O2.txt"

# C++26 preview: an int nobody set. C++23: whatever was there. C++26 (g++ 16): the same value every time.
session 'g++ -std=c++23 -o score score.cpp' './score' './score' './score' \
    'g++ -std=c++26 -o score score.cpp' './score' './score' './score' > "$here/output_score.txt"

# The four programs in four builds. doubling: how many lines it has printed after 1,000 at most.
{
    for build in 'g++' 'g++ -O2' 'clang++' 'clang++ -O2'; do
        case $build in clang*) lib='-stdlib=libc++' ;; *) lib='' ;; esac
        for p in grows guests doubling ready; do $build -std=c++23 $lib -o "$p" "$p.cpp"; done 2> /dev/null
        printf '%s | grows | %s\n' "$build" "$(./grows)"
        printf '%s | guests | %s\n' "$build" "$(./guests | tail -n 1)"
        printf '%s | doubling | %s lines\n' "$build" "$(./doubling 2> /dev/null | head -n 1000 | wc -l)"
        printf '%s | ready | %s\n' "$build" "$(./ready | tr '\n' ' ')"
    done
} > "$here/output_grid.txt"

# Implementation-defined: sizeof(long) for two systems (clang++ knows both). Unspecified: which argument runs first.
session 'clang++ -dM -E -x c++ /dev/null | grep __SIZEOF_LONG__' \
    'clang++ --target=x86_64-pc-windows-msvc -dM -E -x c++ /dev/null | grep __SIZEOF_LONG__' > "$here/output_long.txt"
session 'g++ -std=c++23 -Wall -Wextra -o order order.cpp' './order' \
    "$CLANG -Wall -Wextra -o order order.cpp" './order' > "$here/output_order.txt"

# What the warnings catch: only the bool nobody set.
{
    for p in grows guests doubling ready; do session "g++ -std=c++23 -Wall -Wextra -O2 -o $p $p.cpp"; done
    for p in grows guests doubling ready; do session "$CLANG -Wall -Wextra -O2 -o $p $p.cpp"; done
} > "$here/output_warnings.txt"

# UBSan: it reports and goes on (g++; then clang++, and the other two programs it catches).
{ session 'g++ -std=c++23 -g -fsanitize=undefined -o guests guests.cpp'; tty_run ./guests
  printf '$ echo $?\n%s\n' "$status"; } \
    > "$here/output_ubsan_guests.txt"
{ session "$CLANG -g -fsanitize=undefined -o guests guests.cpp"; tty_run ./guests; } > "$here/output_ubsan_guests_clang.txt"
{ session 'g++ -std=c++23 -g -fsanitize=undefined -fno-sanitize-recover=all -o guests guests.cpp'; tty_run ./guests
  printf '$ echo $?\n%s\n' "$status"; } \
    > "$here/output_ubsan_stop.txt"
session 'g++ -std=c++23 -g -fsanitize=undefined -o doubling doubling.cpp' './doubling > /dev/null' > "$here/output_ubsan_doubling.txt"
{ session "$CLANG -g -fsanitize=undefined -o grows grows.cpp"; tty_run ./grows; } > "$here/output_ubsan_grows.txt"
{ session 'g++ -std=c++23 -g -fsanitize=undefined -o grows grows.cpp'; tty_run ./grows; } > "$here/output_ubsan_grows_gcc.txt"

# ASan: it stops at the first bad read. -O2 doesn't change that.
{ session 'g++ -std=c++23 -g -fsanitize=address -o guests guests.cpp'; tty_run ./guests; } > "$here/output_asan_guests.txt"
{ session 'g++ -std=c++23 -O2 -g -fsanitize=address -o guests guests.cpp'; tty_run ./guests; } > "$here/output_asan_guests_O2.txt"

# The fix, in every build, and with both sanitizers.
{
    session 'g++ -std=c++23 -g -fsanitize=address,undefined -o guests guests_fixed.cpp'; tty_run ./guests
    session 'g++ -std=c++23 -O2 -o guests guests_fixed.cpp' './guests' "$CLANG -O2 -o guests guests_fixed.cpp" './guests'
} > "$here/output_guests_fixed.txt"

# What they miss: a run that never reaches the bug; a value nobody set (clang++'s MemorySanitizer catches that one).
{ session 'g++ -std=c++23 -g -fsanitize=address,undefined -o only_guests only_guests.cpp'; tty_run ./only_guests; } \
    > "$here/output_only_guests.txt"
{ session 'g++ -std=c++23 -g -fsanitize=address,undefined -o ready ready.cpp'; tty_run ./ready; } > "$here/output_ready_san.txt"
{ session "$CLANG -g -fsanitize=memory -o ready ready.cpp"; tty_run ./ready; } > "$here/output_msan_ready.txt"

# Which compiler has which sanitizer.
session 'g++ -std=c++23 -g -fsanitize=thread -o race race.cpp' './race 2>&1 | grep SUMMARY' \
    "$CLANG -g -fsanitize=thread -o race race.cpp" './race 2>&1 | grep SUMMARY' \
    "$CLANG -g -fsanitize=address -o guests guests.cpp" './guests 2>&1 | grep SUMMARY' \
    'g++ -std=c++23 -g -fsanitize=memory -o ready ready.cpp' \
    'g++ -std=c++23 -g -fsanitize=address,thread -o ready ready.cpp' > "$here/output_sanitizers.txt"

# In the tests: the same tests, in a plain build (they pass) and in a sanitizer build (one fails).
cd party
session 'cmake -B build -G Ninja' 'cmake --build build' 'ctest --test-dir build' > "$here/output_tests.txt"
session 'cmake -B build-san -G Ninja -DCMAKE_CXX_FLAGS="-g -fsanitize=address,undefined"' \
    'cmake --build build-san' 'ctest --test-dir build-san --output-on-failure' > "$here/output_tests_san.txt"
cd ..

# A light check for the fast build: the library's own index checks, on with one define.
{ session 'g++ -std=c++23 -O2 -o guests guests_array.cpp' './guests'
  session 'g++ -std=c++23 -O2 -D_GLIBCXX_ASSERTIONS -o guests guests_array.cpp'; tty_run ./guests; } > "$here/output_hardened.txt"

# In older code: an overflow check that comes too late. clang++ keeps it without optimization and removes it with -O2.
session "$CLANG -o bonus bonus.cpp" './bonus' "$CLANG -O2 -o bonus bonus.cpp" './bonus' > "$here/output_bonus.txt"
session 'g++ -std=c++23 -o bonus bonus.cpp' './bonus' 'g++ -std=c++23 -O2 -o bonus bonus.cpp' './bonus' > "$here/output_bonus_gcc.txt"
session "$CLANG -O2 -c bonus.cpp" "$(dis bonus.o 'add_bonus(int)')" > "$here/output_bonus_asm.txt"
session "$CLANG -O2 -o bonus bonus_fixed.cpp" './bonus' 'g++ -std=c++23 -O2 -o bonus bonus_fixed.cpp' './bonus' \
    > "$here/output_bonus_fixed.txt"

# Problem time: five snippets, each with the sanitizers on.
SAN='g++ -std=c++23 -g -fsanitize=address,undefined'
{ session "$SAN -o lives lives.cpp"; tty_run ./lives; } > "$here/output_quiz_lives.txt"
{ session "$SAN -o total total.cpp"; tty_run ./total; } > "$here/output_quiz_total.txt"
{ session "$SAN -o ninth ninth.cpp"; tty_run ./ninth; } > "$here/output_quiz_ninth.txt"
{ session 'g++ -std=c++23 -O2 -o room room.cpp' './room'
  session "$SAN -O2 -o room room.cpp"; tty_run ./room
  session 'g++ -std=c++23 -O2 -D_GLIBCXX_ASSERTIONS -o room room.cpp'; tty_run ./room; } > "$here/output_quiz_room.txt"
{ session "$CLANG -g -fsanitize=address -o room room.cpp"; tty_run ./room; } > "$here/output_quiz_room_clang.txt"
session 'g++ -std=c++23 -O2 -o first first.cpp' './first' > "$here/output_quiz_first.txt"
{ session "$SAN -o first first.cpp"; tty_run ./first; } > "$here/output_quiz_first_san.txt"

# The Short: the guest list again, with commands short enough for its 36 px terminal.
session 'g++ -std=c++23 -o list list.cpp' './list' > "$here/output_short_O0.txt"
session 'g++ -std=c++23 -O2 -o list list.cpp' './list' > "$here/output_short_O2.txt"
session 'g++ -std=c++23 -Wall -Wextra -O2 -c list.cpp' > "$here/output_short_warn.txt"
session 'g++ -std=c++23 -O2 -c list.cpp' "$(dis list.o 'on_list(int)')" > "$here/output_short_asm.txt"
{ session 'g++ -std=c++23 -fsanitize=undefined \
  -o list list.cpp'; tty_run ./list; } > "$here/output_short_ubsan.txt"
session 'g++ -std=c++23 -O2 -o list list_fixed.cpp' './list' > "$here/output_short_fixed.txt"

cd /
rm -rf "$w"
